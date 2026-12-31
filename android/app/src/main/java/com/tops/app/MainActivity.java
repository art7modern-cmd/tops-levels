package com.tops.app;

import android.annotation.SuppressLint;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.util.Base64;
import android.view.View;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import androidx.activity.ComponentActivity;
import androidx.activity.OnBackPressedCallback;
import androidx.core.content.FileProvider;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;

import java.io.File;
import java.io.FileOutputStream;

/**
 * غلاف بسيط لتطبيق «ألغاز توبس»: كل التطبيق صفحة HTML داخل assets.
 * الجسر اسمه AppInventor ليبقى متوافقًا مع الصفحة نفسها التي كانت تعمل في Niotron.
 * الرسائل من الصفحة: url:<رابط> · exit · share:<نص> · shareimg:<id>|<نص>|<base64> · ad:reward
 */
public class MainActivity extends ComponentActivity {
    private WebView web;
    private static long lastGone = 0;
    private String lastMsg = "";
    private ValueCallback<Uri[]> pending;
    private ActivityResultLauncher<Intent> picker;
    private TvShow tv;

    @SuppressLint({"SetJavaScriptEnabled", "AddJavascriptInterface"})
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor("#2F8CF0"));
        setContentView(web);
        hideBars();

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setUseWideViewPort(true);
        s.setLoadWithOverviewMode(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setTextZoom(100);
        s.setSupportZoom(false);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);

        picker = registerForActivityResult(new ActivityResultContracts.StartActivityForResult(), r -> {
            if (pending == null) return;
            Uri[] res = null;
            if (r.getResultCode() == RESULT_OK && r.getData() != null && r.getData().getData() != null)
                res = new Uri[]{r.getData().getData()};
            pending.onReceiveValue(res);
            pending = null;
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (pending != null) pending.onReceiveValue(null);
                pending = cb;
                Intent i = new Intent(Intent.ACTION_GET_CONTENT);
                i.addCategory(Intent.CATEGORY_OPENABLE);
                i.setType("image/*");
                try { picker.launch(Intent.createChooser(i, Notif.tr(MainActivity.this, "اختار صورة", "Choose a picture", "Bild auswählen"))); }
                catch (Exception e) { pending.onReceiveValue(null); pending = null; return false; }
                return true;
            }
        });
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest req) {
                Uri u = req.getUrl();
                if ("file".equals(u.getScheme())) return false;
                if (!req.isForMainFrame() && TvShow.ours(u)) return false; // يد اللاعب داخل إطار (العب مع العائلة)
                openUrl(u.toString());
                return true;
            }

            /** ملفات لعبة التلفزيون من نسختنا المحفوظة (تعمل بلا إنترنت)، وإلا من الموقع */
            @Override
            public android.webkit.WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                TvShow t = tv;
                return t == null ? null : t.file(r);
            }

            /** النظام أوقف محرّك الصفحة (ذاكرة قليلة مثلًا): بلا هذا يتعطّل التطبيق كله (SIGTRAP). نفتح الصفحة من جديد. */
            @android.annotation.TargetApi(26)
            @Override
            public boolean onRenderProcessGone(WebView v, android.webkit.RenderProcessGoneDetail d) {
                if (v != web) { v.destroy(); return true; }
                web = null;
                if (v.getParent() instanceof android.view.ViewGroup) ((android.view.ViewGroup) v.getParent()).removeView(v);
                v.destroy();
                long now = android.os.SystemClock.elapsedRealtime();
                boolean again = lastGone > 0 && now - lastGone < 15000; // تكرّر بسرعة: نغلق بهدوء بدل حلقة لا تنتهي
                lastGone = now;
                if (isFinishing() || isDestroyed()) return true;
                if (again) finish(); else recreate();
                return true;
            }
        });
        web.addJavascriptInterface(new Bridge(), "AppInventor");
        tv = new TvShow(this, this::js);

        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                js("window.goBack&&goBack()");
            }
        });

        if (savedInstanceState == null || web.restoreState(savedInstanceState) == null)
            web.loadUrl("file:///android_asset/index.html");
    }

    private void hideBars() {
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        WindowInsetsControllerCompat c = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
        c.hide(WindowInsetsCompat.Type.systemBars());
        c.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) hideBars();
    }

    private void js(String code) {
        final WebView w = web;
        if (w != null) w.post(() -> { if (w == web) w.evaluateJavascript(code, null); });
    }

    private void openUrl(String u) {
        try {
            Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(u));
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            startActivity(i);
        } catch (ActivityNotFoundException e) {
            Toast.makeText(this, Notif.tr(this, "لا يوجد تطبيق لفتح الرابط", "No app found to open this link", "Keine App zum Öffnen des Links gefunden"), Toast.LENGTH_SHORT).show();
        }
    }

    private void shareText(String t) {
        Intent i = new Intent(Intent.ACTION_SEND);
        i.setType("text/plain");
        i.putExtra(Intent.EXTRA_TEXT, t);
        startActivity(Intent.createChooser(i, Notif.tr(this, "مشاركة", "Share", "Teilen")));
    }

    private void shareImage(String payload) {
        try {
            int a = payload.indexOf('|');
            int b = payload.indexOf('|', a + 1);
            String id = payload.substring(0, a).replaceAll("[^a-zA-Z0-9_]", "");
            String msg = payload.substring(a + 1, b);
            byte[] img = Base64.decode(payload.substring(b + 1), Base64.DEFAULT);
            File dir = new File(getCacheDir(), "share");
            dir.mkdirs();
            File f = new File(dir, "tops_" + (id.isEmpty() ? "card" : id) + ".jpg");
            try (FileOutputStream o = new FileOutputStream(f)) { o.write(img); }
            Uri uri = FileProvider.getUriForFile(this, getPackageName() + ".files", f);
            Intent i = new Intent(Intent.ACTION_SEND);
            i.setType("image/jpeg");
            i.putExtra(Intent.EXTRA_STREAM, uri);
            i.putExtra(Intent.EXTRA_TEXT, msg);
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            startActivity(Intent.createChooser(i, Notif.tr(this, "مشاركة الوصفة", "Share the recipe", "Rezept teilen")));
        } catch (Exception e) {
            Toast.makeText(this, Notif.tr(this, "تعذّرت مشاركة الصورة", "Couldn’t share the picture", "Bild konnte nicht geteilt werden"), Toast.LENGTH_SHORT).show();
        }
    }

    private void handle(String m) {
        if (m == null || m.isEmpty()) return;
        if (m.startsWith("url:")) openUrl(m.substring(4));
        else if (m.equals("exit")) finishAndRemoveTask();
        else if (m.startsWith("tv:start|")) tv.start(m.substring(9));
        else if (m.equals("tv:prep")) tv.prep();
        else if (m.startsWith("tv:net|")) tv.fromHost(m.substring(7));
        else if (m.startsWith("tv:msg|")) tv.msg(m.substring(7));
        else if (m.equals("tv:stop")) tv.stop();
        else if (m.startsWith("shareimg:")) shareImage(m.substring(9));
        else if (m.startsWith("share:")) shareText(m.substring(6));
        else if (m.startsWith("ad:")) js("window.adDone&&adDone(0)"); // لا إعلانات في هذه النسخة
        else if (m.startsWith("lang:")) Notif.prefs(this).edit().putString(Notif.KEY_LANG, m.substring(5)).apply();
        else if (m.startsWith("notifmsgs:")) Notif.prefs(this).edit().putString(Notif.KEY_MSGS, m.substring(10)).apply();
        else if (m.equals("notif:on")) notifOn();
        else if (m.equals("notif:test")) { notifOn(); Notif.test(this); }
        else if (m.equals("notif:off")) { Notif.prefs(this).edit().putBoolean(Notif.KEY_ON, false).apply(); Notif.cancel(this); }
    }

    private void notifOn() {
        Notif.prefs(this).edit().putBoolean(Notif.KEY_ON, true).apply();
        Notif.schedule(this);
        if (Build.VERSION.SDK_INT >= 33 && ContextCompat.checkSelfPermission(this, android.Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED)
            ActivityCompat.requestPermissions(this, new String[]{android.Manifest.permission.POST_NOTIFICATIONS}, 42);
    }

    private class Bridge {
        @JavascriptInterface
        public void setWebViewString(String m) {
            lastMsg = m == null ? "" : m;
            final String msg = lastMsg;
            runOnUiThread(() -> handle(msg));
        }

        @JavascriptInterface
        public String getWebViewString() { return lastMsg; }

        /** الصفحة تعرف من هنا أن النسخة تدعم التلفزيون */
        @JavascriptInterface
        public int canTv() { return 1; }

        /** وأن فيها سيرفر البيت (LanServer) */
        @JavascriptInterface
        public int tvLan() { return 1; }
    }

    @Override
    protected void onPause() {
        js("window.musicPause&&musicPause()");
        if (web != null) web.onPause();
        if (tv != null) tv.onPause();
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (web != null) { web.onResume(); js("window.musicResume&&musicResume()"); }
        Notif.prefs(this).edit().putInt(Notif.KEY_DAY, Notif.today()).apply();
        if (Notif.prefs(this).getBoolean(Notif.KEY_ON, false)) Notif.schedule(this);
        if (tv != null) tv.onResume();
        hideBars();
    }

    @Override
    protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        if (web != null) web.saveState(out);
    }

    @Override
    protected void onDestroy() {
        if (tv != null) { tv.destroy(); tv = null; }
        if (web != null) { web.destroy(); web = null; }
        super.onDestroy();
    }
}
