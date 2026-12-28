package com.tops.app;

import android.annotation.SuppressLint;
import android.app.Presentation;
import android.content.Context;
import android.content.Intent;
import android.hardware.display.DisplayManager;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.view.Display;
import android.view.View;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/**
 * «العب مع العائلة»: يعرض صفحة من موقعنا على التلفزيون في نافذة مستقلة (Presentation) والموبايل يبقى يدًا للّعب.
 * الصفحة نفسها أونلاين (topstobe.com/tv) فكل الجولات تتغيّر بلا تحديث للتطبيق.
 * أحداث للصفحة: tvEv('wait'|'on'|'off'|'none'|'fail'|'net') · رسائل: التلفزيون ← TopsTV.toPhone(نص) ← tvMsg(نص) · الموبايل ← tv:msg|نص ← phoneMsg(نص)
 */
class TvShow implements DisplayManager.DisplayListener {
    interface Out { void js(String code); }

    static final String HOST = "topstobe.com";
    private final android.app.Activity act;
    private final Out out;
    private final DisplayManager dm;
    private final Handler h = new Handler(Looper.getMainLooper());
    private Screen show;
    private String url;
    private boolean wait;

    TvShow(android.app.Activity a, Out o) {
        act = a;
        out = o;
        dm = (DisplayManager) a.getSystemService(Context.DISPLAY_SERVICE);
        dm.registerDisplayListener(this, h);
    }

    /* ---- القارئ الصوتي (مجاني، من الموبايل): صوته يخرج من التلفزيون مع باقي أصوات العرض ---- */
    private TextToSpeech tts;
    private volatile boolean ttsOk;

    private void voice() {
        if (tts != null) return;
        String g = "com.google.android.tts";
        try { act.getPackageManager().getPackageInfo(g, 0); } catch (Exception e) { g = null; }
        tts = new TextToSpeech(act.getApplicationContext(), s -> {
            ttsOk = s == TextToSpeech.SUCCESS;
            if (!ttsOk || tts == null) return;
            tts.setOnUtteranceProgressListener(new UtteranceProgressListener() {
                @Override public void onStart(String id) { }
                @Override public void onDone(String id) { said(id); }
                @Override public void onError(String id) { said(id); }
            });
            if (!speaks("ar")) ev("novoice");
        }, g);
    }

    private boolean speaks(String lang) {
        try { return ttsOk && tts != null && tts.isLanguageAvailable(new java.util.Locale(lang)) >= TextToSpeech.LANG_AVAILABLE; } catch (Exception e) { return false; }
    }

    private void said(String id) {
        h.post(() -> { if (show != null && show.web != null) show.web.evaluateJavascript("window.sayDone&&sayDone(" + Integer.parseInt(id) + ")", null); });
    }

    private void unvoice() {
        ttsOk = false;
        if (tts != null) { try { tts.stop(); tts.shutdown(); } catch (Exception ignored) { } tts = null; }
    }

    static boolean ours(Uri u) {
        return "https".equals(u.getScheme()) && HOST.equals(u.getHost());
    }

    private void ev(String e) { out.js("window.tvEv&&tvEv('" + e + "')"); }

    void start(String u) {
        if (!ours(Uri.parse(u))) return;
        url = u;
        if (show != null) { ev("on"); return; }
        wait = true;
        if (open()) return;
        ev("wait");
        pick();
    }

    /** قائمة الشاشات: Smart View بسامسونج، وإلا شاشة البث في إعدادات أندرويد */
    private void pick() {
        for (String a : new String[]{"com.samsung.wfd.LAUNCH_WFD_PICKER_DLG", "android.settings.CAST_SETTINGS", "android.settings.WIFI_DISPLAY_SETTINGS"}) {
            try { act.startActivity(new Intent(a)); return; } catch (Exception ignored) { }
        }
        wait = false;
        ev("none");
    }

    void msg(String s) {
        if (show != null && show.web != null) show.web.evaluateJavascript("window.phoneMsg&&phoneMsg(" + org.json.JSONObject.quote(s) + ")", null);
    }

    private boolean open() {
        if (show != null) return true;
        if (!wait || url == null || act.isFinishing() || act.isDestroyed()) return false;
        Display[] d = dm.getDisplays(DisplayManager.DISPLAY_CATEGORY_PRESENTATION);
        if (d.length == 0) return false;
        try {
            Screen s = new Screen(act, d[0]);
            s.show();
            show = s;
            wait = false;
            voice();
            act.getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            ev("on");
            return true;
        } catch (Exception e) {
            show = null;
            wait = false;
            ev("fail");
            return true;
        }
    }

    void stop() {
        wait = false;
        close("off");
    }

    private void close(String e) {
        Screen s = show;
        show = null;
        if (s == null) return;
        try { s.dismiss(); } catch (Exception ignored) { }
        if (s.web != null) { s.web.destroy(); s.web = null; }
        unvoice();
        act.getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        ev(e);
    }

    void onResume() {
        if (wait) h.postDelayed(this::open, 600);
    }

    void destroy() {
        dm.unregisterDisplayListener(this);
        h.removeCallbacksAndMessages(null);
        wait = false;
        unvoice();
        Screen s = show;
        show = null;
        if (s != null) {
            try { s.dismiss(); } catch (Exception ignored) { }
            if (s.web != null) { s.web.destroy(); s.web = null; }
        }
    }

    @Override public void onDisplayAdded(int id) { if (wait) h.postDelayed(this::open, 1200); }
    @Override public void onDisplayChanged(int id) { }
    @Override public void onDisplayRemoved(int id) {
        if (show != null && show.getDisplay().getDisplayId() == id) close("off");
    }

    private class Screen extends Presentation {
        WebView web;

        Screen(Context c, Display d) { super(c, d); }

        @SuppressLint({"SetJavaScriptEnabled", "AddJavascriptInterface"})
        @Override
        protected void onCreate(Bundle b) {
            super.onCreate(b);
            getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON | WindowManager.LayoutParams.FLAG_FULLSCREEN);
            web = new WebView(getContext());
            web.setBackgroundColor(0xFF2B7BE0);
            web.setOverScrollMode(View.OVER_SCROLL_NEVER);
            web.setVerticalScrollBarEnabled(false);
            web.setHorizontalScrollBarEnabled(false);
            WebSettings s = web.getSettings();
            s.setJavaScriptEnabled(true);
            s.setDomStorageEnabled(true);
            s.setMediaPlaybackRequiresUserGesture(false);
            s.setAllowFileAccess(false);
            s.setAllowContentAccess(false);
            s.setTextZoom(100);
            s.setUseWideViewPort(true);
            web.setWebChromeClient(new WebChromeClient());
            web.setWebViewClient(new WebViewClient() {
                @Override
                public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return !ours(r.getUrl()); }

                @Override
                public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
                    if (r.isForMainFrame()) { v.loadUrl("about:blank"); h.post(() -> close("net")); }
                }

                @android.annotation.TargetApi(26)
                @Override
                public boolean onRenderProcessGone(WebView v, android.webkit.RenderProcessGoneDetail d) {
                    h.post(() -> close("fail"));
                    return true;
                }
            });
            web.addJavascriptInterface(new Object() {
                @JavascriptInterface
                public void toPhone(String m) {
                    if (m != null && m.length() < 4000) h.post(() -> out.js("window.tvMsg&&tvMsg(" + org.json.JSONObject.quote(m) + ")"));
                }

                @JavascriptInterface
                public boolean canSay(String lang) { return lang != null && speaks(lang); }

                @JavascriptInterface
                public void say(String text, String lang, int id) {
                    if (text == null || text.length() > 400) return;
                    h.post(() -> {
                        if (!speaks(lang)) { said(String.valueOf(id)); return; }
                        tts.setLanguage(new java.util.Locale(lang));
                        tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, String.valueOf(id));
                    });
                }

                @JavascriptInterface
                public void hush() { h.post(() -> { if (tts != null) tts.stop(); }); }
            }, "TopsTV");
            setContentView(web);
            web.loadUrl(url);
        }
    }
}
