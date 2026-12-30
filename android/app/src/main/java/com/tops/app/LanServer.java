package com.tops.app;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.NetworkInterface;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Collections;
import java.util.Enumeration;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * «العب مع العائلة»: موبايل المضيف هو السيرفر، على شبكة البيت فقط.
 * HTTP: يعطي ملفات صفحة اللاعب (المسموحة في TvFiles فقط، قراءة فقط) · WebSocket على ws?c=رمز الغرفة: يوصل رسائل اللاعبين إلى التلفزيون وبالعكس.
 * جافا صافية بلا أندرويد حتى نفحصها على الكمبيوتر (source/tv/lan).
 */
class LanServer {
    interface Files { byte[] get(String path) throws IOException; }
    interface In { void msg(String s); }

    static final int MAX_PLAYERS = 12, MAX_CONN = 60, MAX_MSG = 200_000;
    private final Files files;
    private final In in;
    private volatile ServerSocket ss;
    private volatile String code = "";
    private final Set<Peer> peers = Collections.newSetFromMap(new ConcurrentHashMap<>());
    private final Set<Socket> open = Collections.newSetFromMap(new ConcurrentHashMap<>());
    private final AtomicInteger conns = new AtomicInteger();

    LanServer(Files f, In i) { files = f; in = i; }

    synchronized boolean start() {
        if (ss != null) return true;
        for (int p : new int[]{8080, 8081, 8090, 8765, 18080, 0}) {
            ServerSocket s = null;
            try {
                s = new ServerSocket();
                s.setReuseAddress(true);
                s.bind(new InetSocketAddress(p), 32);
                ss = s;
                final ServerSocket me = s;
                run("tv-lan", () -> loop(me));
                return true;
            } catch (Exception e) { shut(s); }
        }
        return false;
    }

    synchronized void stop() {
        ServerSocket s = ss;
        ss = null;
        code = "";
        shut(s);
        for (Socket c : open) shut(c);
        peers.clear();
    }

    int port() { ServerSocket s = ss; return s == null ? 0 : s.getLocalPort(); }

    /** غرفة جديدة: من كان في غرفة سابقة يخرج */
    void room(String c) {
        if (c == null || !c.matches("[a-z0-9]{13}") || c.equals(code)) return;
        code = c;
        for (Peer p : peers) shut(p.s);
    }

    void broadcast(String m) {
        byte[] f = frame(1, m.getBytes(StandardCharsets.UTF_8));
        for (Peer p : peers) p.put(f);
    }

    /** عنوان الموبايل على الواي فاي، أو على نقطة الاتصال إذا هو فاتحها. شبكة البث المباشر للشاشة (p2p) لا تنفع اللاعبين */
    static String ip() {
        String best = null;
        int bs = 0;
        try {
            Enumeration<NetworkInterface> e = NetworkInterface.getNetworkInterfaces();
            while (e != null && e.hasMoreElements()) {
                NetworkInterface n = e.nextElement();
                String nm = n.getName().toLowerCase(Locale.US);
                if (!n.isUp() || n.isLoopback() || n.isPointToPoint() || nm.matches("(p2p|tun|ppp|rmnet|ccmni|v4-|dummy|aware|nan).*")) continue;
                int sc = nm.equals("wlan0") ? 5 : nm.matches("(ap|swlan|softap|wlan|wifi).*") ? 4 : nm.startsWith("eth") ? 3 : nm.matches("(rndis|usb|bt-pan).*") ? 1 : 2;
                Enumeration<InetAddress> a = n.getInetAddresses();
                while (a.hasMoreElements()) {
                    InetAddress x = a.nextElement();
                    if (x instanceof Inet4Address && x.isSiteLocalAddress() && sc > bs) { best = x.getHostAddress(); bs = sc; }
                }
            }
        } catch (Exception ignored) { }
        return best;
    }

    private void loop(ServerSocket me) {
        while (ss == me) {
            try {
                Socket c = me.accept();
                if (conns.get() >= MAX_CONN) { shut(c); continue; }
                conns.incrementAndGet();
                open.add(c);
                if (ss != me) shut(c);
                run("tv-lan-c", () -> {
                    try { serve(c); } catch (Exception ignored) { } finally { open.remove(c); shut(c); conns.decrementAndGet(); }
                });
            } catch (IOException e) {
                if (ss != me || me.isClosed()) return;
                try { Thread.sleep(200); } catch (InterruptedException x) { return; }
            }
        }
    }

    private void serve(Socket c) throws Exception {
        c.setTcpNoDelay(true);
        c.setSoTimeout(15000);
        InputStream is = new java.io.BufferedInputStream(c.getInputStream(), 8192);
        OutputStream os = c.getOutputStream();
        for (int n = 0; n < 200; n++) {
            String l = line(is);
            if (l == null) return;
            String[] r = l.split(" ");
            Map<String, String> h = new HashMap<>();
            for (int i = 0; ; i++) {
                String x = line(is);
                if (x == null || i > 60) return;
                if (x.isEmpty()) break;
                int k = x.indexOf(':');
                if (k > 0) h.put(x.substring(0, k).trim().toLowerCase(Locale.US), x.substring(k + 1).trim());
            }
            if (r.length < 3) return;
            boolean head = r[0].equals("HEAD");
            if (!head && !r[0].equals("GET")) { say(os, "405 Method Not Allowed", "text/plain", new byte[0], false, null); return; }
            int q = r[1].indexOf('?');
            String p = q < 0 ? r[1] : r[1].substring(0, q), qs = q < 0 ? "" : r[1].substring(q + 1);
            if (p.equals("/ws")) { socket(c, is, os, h, qs); return; }
            if (p.equals("/")) { say(os, "302 Found", "text/plain", new byte[0], head, "Location: /tv/\r\n"); continue; }
            if (p.endsWith("/")) p += "index.html";
            byte[] b = p.matches("/[A-Za-z0-9_./-]+") && !p.contains("..") ? files.get(p) : null;
            if (b == null) { say(os, "404 Not Found", "text/plain", new byte[0], head, null); continue; }
            say(os, "200 OK", type(p), b, head, p.matches(".*\\.(html|txt|js)") ? "Cache-Control: no-cache\r\n" : "Cache-Control: max-age=3600\r\n");
            if ("close".equalsIgnoreCase(h.get("connection"))) return;
        }
    }

    static String type(String p) {
        String e = p.substring(p.lastIndexOf('.') + 1);
        switch (e) {
            case "html": return "text/html; charset=utf-8";
            case "js": return "application/javascript; charset=utf-8";
            case "txt": return "text/plain; charset=utf-8";
            case "webp": return "image/webp";
            case "png": return "image/png";
            case "ttf": return "font/ttf";
            case "mp3": return "audio/mpeg";
            case "mp4": return "video/mp4";
            default: return "application/octet-stream";
        }
    }

    private static void say(OutputStream o, String st, String t, byte[] b, boolean head, String more) throws IOException {
        o.write(("HTTP/1.1 " + st + "\r\nContent-Type: " + t + "\r\nContent-Length: " + b.length + "\r\nX-Content-Type-Options: nosniff\r\n" + (more == null ? "" : more) + "\r\n").getBytes(StandardCharsets.US_ASCII));
        if (!head) o.write(b);
        o.flush();
    }

    private static String line(InputStream i) throws IOException {
        StringBuilder s = new StringBuilder();
        for (int c; (c = i.read()) >= 0; ) {
            if (c == '\n') return s.toString();
            if (c != '\r') s.append((char) c);
            if (s.length() > 4096) return null;
        }
        return null;
    }

    /* ---- WebSocket ---- */
    private void socket(Socket c, InputStream is, OutputStream os, Map<String, String> h, String qs) throws Exception {
        String key = h.get("sec-websocket-key"), or = h.get("origin"), my = code;
        if (key == null || my.isEmpty() || !qs.equals("c=" + my) || or == null || !or.equals("http://" + h.get("host"))) { Thread.sleep(300); say(os, "403 Forbidden", "text/plain", new byte[0], false, null); return; }
        Peer p = new Peer(c, os);
        synchronized (peers) {
            if (peers.size() >= MAX_PLAYERS) p = null; else peers.add(p);
        }
        if (p == null) { say(os, "503 Full", "text/plain", new byte[0], false, null); return; }
        try {
            String a = b64(MessageDigest.getInstance("SHA-1").digest((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").getBytes(StandardCharsets.US_ASCII)));
            p.put(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: " + a + "\r\n\r\n").getBytes(StandardCharsets.US_ASCII), true);
            c.setSoTimeout(30000); // اللاعب يرسل نبضة كل 4 ثوانٍ
            p.go();
            ByteArrayOutputStream m = new ByteArrayOutputStream();
            double tk = 120;
            long t = System.nanoTime();
            while (my.equals(code)) {
                int b0 = is.read(), b1 = is.read();
                if (b1 < 0 || (b1 & 128) == 0) return;
                long n = b1 & 127;
                if (n > 125) { int k = n == 126 ? 2 : 8; n = 0; while (k-- > 0) n = n << 8 | rd(is); }
                if (n < 0 || n + m.size() > MAX_MSG) return;
                int[] mk = {rd(is), rd(is), rd(is), rd(is)};
                byte[] d = new byte[(int) n];
                for (int i = 0; i < d.length; ) { int g = is.read(d, i, d.length - i); if (g < 0) return; i += g; }
                for (int i = 0; i < d.length; i++) d[i] ^= (byte) mk[i & 3];
                int op = b0 & 15;
                if (op == 8) return;
                if (op == 9) { p.put(frame(10, d)); continue; }
                if (op == 10) continue;
                if (op > 1) return;
                m.write(d, 0, d.length);
                if ((b0 & 128) == 0) continue;
                String s = m.toString("UTF-8");
                m.reset();
                long now = System.nanoTime();
                tk = Math.min(120, tk + (now - t) / 1e9 * 60);
                t = now;
                if (tk < 1) continue; // يرسل أكثر من المعقول
                tk--;
                if (s.startsWith("{") && s.endsWith("}")) in.msg(s);
            }
        } finally { peers.remove(p); p.end(); }
    }

    private static int rd(InputStream i) throws IOException { int c = i.read(); if (c < 0) throw new IOException(); return c; }

    private static byte[] frame(int op, byte[] d) {
        int n = d.length, h = n < 126 ? 2 : n < 65536 ? 4 : 10;
        byte[] f = new byte[h + n];
        f[0] = (byte) (128 | op);
        f[1] = (byte) (h == 2 ? n : h == 4 ? 126 : 127);
        for (int i = h - 1, v = n; i > 1; i--, v >>>= 8) f[i] = (byte) v;
        System.arraycopy(d, 0, f, h, n);
        return f;
    }

    /** لكل لاعب طابور خاص، فالموبايل البطيء لا يؤخّر الباقين */
    private static class Peer {
        final Socket s;
        final OutputStream o;
        final BlockingQueue<byte[]> q = new ArrayBlockingQueue<>(150);
        Thread t;

        Peer(Socket s, OutputStream o) { this.s = s; this.o = o; }

        volatile boolean ready;

        void put(byte[] b) { if (ready) put(b, true); }

        void put(byte[] b, boolean first) { ready = true; if (!q.offer(b)) shut(s); }

        void go() {
            t = run("tv-lan-w", () -> {
                try { while (true) { o.write(q.take()); if (q.isEmpty()) o.flush(); } } catch (Exception e) { shut(s); }
            });
        }

        void end() { if (t != null) t.interrupt(); }
    }

    private static Thread run(String n, Runnable r) {
        Thread t = new Thread(r, n);
        t.setDaemon(true);
        t.start();
        return t;
    }

    private static void shut(java.io.Closeable c) { try { if (c != null) c.close(); } catch (Exception ignored) { } }

    /** java.util.Base64 يحتاج أندرويد 8، ونحن ندعم 7 */
    private static String b64(byte[] b) {
        String c = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
        StringBuilder s = new StringBuilder();
        for (int i = 0; i < b.length; i += 3) {
            int v = (b[i] & 255) << 16 | (i + 1 < b.length ? (b[i + 1] & 255) << 8 : 0) | (i + 2 < b.length ? b[i + 2] & 255 : 0);
            s.append(c.charAt(v >> 18)).append(c.charAt(v >> 12 & 63)).append(i + 1 < b.length ? c.charAt(v >> 6 & 63) : '=').append(i + 2 < b.length ? c.charAt(v & 63) : '=');
        }
        return s.toString();
    }
}
