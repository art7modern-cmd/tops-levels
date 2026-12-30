package com.tops.app;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;

/**
 * ملفات «العب مع العائلة»: نسخة داخل التطبيق (assets/tvb، ما عدا الصوت والفيديو)، وفوقها أحدث نسخة من topstobe.com تنزل وحدها.
 * القائمة files.txt (من source/tv/files.py): السطر الأول رقم النسخة، ثم «درجة حجم بصمة مسار». الدرجة: 0 صفحة اللاعب، 1 صفحة التلفزيون، 2 صوت وفيديو وصور كبيرة.
 * السهرة كلها تمشي على نسخة واحدة (lock)، والنسخة الجديدة لا تُعتمد إلا بعد اكتمال 0 و1. كل ملف يُفحص ببصمته.
 */
class TvFiles {
    interface Assets { InputStream open(String p) throws IOException; }

    private static class Ent { int k; long n; String h; }
    private static class List { int v; final Map<String, Ent> m = new LinkedHashMap<>(); String raw; }

    private final Assets as;
    private final File dir;
    private final String base;
    private List pack = new List(), cur, next;
    private boolean lock, busy, again, media;

    TvFiles(Assets a, File d, String b) {
        as = a;
        dir = d;
        base = b;
        dir.mkdirs();
        try { pack = parse(new String(all(as.open("files.txt"), 1 << 20), StandardCharsets.UTF_8)); } catch (Exception ignored) { }
        cur = pack;
        try {
            List l = parse(new String(all(new FileInputStream(new File(dir, "files.txt")), 1 << 20), StandardCharsets.UTF_8));
            if (l.v > pack.v && has(l)) cur = l;
        } catch (Exception ignored) { }
        next = cur;
    }

    private static List parse(String s) throws IOException {
        List l = new List();
        l.raw = s;
        String[] r = s.split("\n");
        l.v = Integer.parseInt(r[0].trim());
        for (int i = 1; i < r.length; i++) {
            String[] p = r[i].trim().split(" ");
            if (p.length != 4) continue;
            if (!p[2].matches("[0-9a-f]{24}") || !p[3].matches("/[A-Za-z0-9_./-]+") || p[3].contains("..")) throw new IOException("bad");
            Ent e = new Ent();
            e.k = Integer.parseInt(p[0]);
            e.n = Long.parseLong(p[1]);
            e.h = p[2];
            l.m.put(p[3], e);
        }
        if (!l.m.containsKey("/tv/index.html")) throw new IOException("bad");
        return l;
    }

    private boolean in(String p, Ent e) {
        Ent b = pack.m.get(p);
        return b != null && b.k < 2 && b.h.equals(e.h) || new File(dir, e.h).length() == e.n;
    }

    private boolean has(List l) {
        for (Map.Entry<String, Ent> x : l.m.entrySet()) if (x.getValue().k < 2 && !in(x.getKey(), x.getValue())) return false;
        return true;
    }

    /** السهرة بدأت أو انتهت */
    synchronized void lock(boolean b) { lock = b; if (!b) cur = next; }

    /** الملف من عندنا، أو null فيُطلب من الموقع كما كان */
    InputStream open(String p, int max) {
        List l;
        synchronized (this) { l = cur; }
        if (p.endsWith("/")) p += "index.html";
        Ent e = l.m.get(p);
        if (e == null || e.k > max) return null;
        try {
            File f = new File(dir, e.h);
            if (f.length() == e.n) return new FileInputStream(f);
            Ent b = pack.m.get(p);
            if (b != null && b.k < 2 && b.h.equals(e.h)) return as.open(p.substring(1));
        } catch (IOException ignored) { }
        return null;
    }

    byte[] pad(String p) throws IOException {
        InputStream i = open(p, 0);
        return i == null ? null : all(i, 4 << 20);
    }

    /** ينزّل الجديد في الخلفية. big: مع الصوت والفيديو (مرة واحدة) */
    void sync(boolean big) {
        synchronized (this) {
            media |= big;
            again = true;
            if (busy) return;
            busy = true;
        }
        Thread t = new Thread(() -> {
            while (true) {
                boolean b;
                synchronized (this) { if (!again) { busy = false; return; } again = false; b = media; }
                try { pull(b); } catch (Exception ignored) { }
            }
        }, "tv-files");
        t.setDaemon(true);
        t.setPriority(Thread.MIN_PRIORITY);
        t.start();
    }

    private void pull(boolean big) throws Exception {
        List l = next;
        try {
            List n = parse(new String(get("/tv/files.txt?" + System.currentTimeMillis(), 1 << 20), StandardCharsets.UTF_8));
            if (n.v > next.v) {
                for (Map.Entry<String, Ent> x : n.m.entrySet()) if (x.getValue().k < 2) take(x.getKey(), x.getValue());
                write(new File(dir, "files.txt"), n.raw.getBytes(StandardCharsets.UTF_8));
                synchronized (this) { next = n; if (!lock) cur = n; }
                l = n;
            }
        } catch (IOException e) { if (!big) return; }
        if (!big) return;
        int bad = 0;
        for (Map.Entry<String, Ent> x : l.m.entrySet()) {
            if (x.getValue().k != 2) continue;
            try { take(x.getKey(), x.getValue()); } catch (IOException e) { if (++bad > 5) return; }
        }
        if (bad > 0) return;
        synchronized (this) { // نحذف ما لم نعد نحتاجه
            Set<String> keep = new HashSet<>();
            keep.add("files.txt");
            for (Ent e : cur.m.values()) keep.add(e.h);
            for (Ent e : next.m.values()) keep.add(e.h);
            File[] a = dir.listFiles();
            if (a != null) for (File f : a) if (!keep.contains(f.getName())) f.delete();
        }
    }

    private void take(String p, Ent e) throws Exception {
        if (in(p, e)) return;
        byte[] b = get(p + "?" + e.h, 20 << 20);
        StringBuilder s = new StringBuilder();
        for (byte x : MessageDigest.getInstance("SHA-256").digest(b)) s.append(String.format("%02x", x & 255));
        if (b.length != e.n || !s.toString().startsWith(e.h)) throw new IOException("hash " + p);
        write(new File(dir, e.h), b);
    }

    private static void write(File f, byte[] b) throws IOException {
        File t = new File(f.getPath() + ".t");
        try (FileOutputStream o = new FileOutputStream(t)) { o.write(b); }
        if (!t.renameTo(f)) throw new IOException("rename");
    }

    private byte[] get(String p, int max) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL(base + p).openConnection();
        c.setConnectTimeout(6000);
        c.setReadTimeout(15000);
        try {
            if (c.getResponseCode() != 200) throw new IOException("" + c.getResponseCode());
            return all(c.getInputStream(), max);
        } finally { c.disconnect(); }
    }

    private static byte[] all(InputStream i, int max) throws IOException {
        try (InputStream s = i) {
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            byte[] b = new byte[16384];
            for (int n; (n = s.read(b)) > 0; ) { o.write(b, 0, n); if (o.size() > max) throw new IOException("big"); }
            return o.toByteArray();
        }
    }
}
