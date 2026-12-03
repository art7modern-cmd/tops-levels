package com.secret.room;

import android.annotation.SuppressLint;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.WindowManager;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import androidx.activity.ComponentActivity;
import androidx.activity.OnBackPressedCallback;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;

/** غلاف بسيط: «غرفة أسراري» صفحة HTML داخل assets، مع اختيار صور وزر رجوع. */
public class MainActivity extends ComponentActivity {
    private WebView web;
    private ValueCallback<Uri[]> pending;
    private ActivityResultLauncher<Intent> picker;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        // الأسرار ما بتطلع بلقطة الشاشة ولا بقائمة التطبيقات الأخيرة
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_SECURE, WindowManager.LayoutParams.FLAG_SECURE);
        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor("#141830"));
        setContentView(web);

        picker = registerForActivityResult(new ActivityResultContracts.StartActivityForResult(), r -> {
            if (pending == null) return;
            Uri[] res = null;
            if (r.getResultCode() == RESULT_OK && r.getData() != null && r.getData().getData() != null)
                res = new Uri[]{r.getData().getData()};
            pending.onReceiveValue(res);
            pending = null;
        });

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setTextZoom(100);
        s.setSupportZoom(false);

        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (pending != null) pending.onReceiveValue(null);
                pending = cb;
                Intent i = new Intent(Intent.ACTION_GET_CONTENT);
                i.addCategory(Intent.CATEGORY_OPENABLE);
                i.setType("image/*");
                try { picker.launch(Intent.createChooser(i, "اختار صورة")); }
                catch (Exception e) { pending.onReceiveValue(null); pending = null; return false; }
                return true;
            }
        });
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest req) {
                return !"file".equals(req.getUrl().getScheme());
            }
        });
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                web.evaluateJavascript("(function(){var o=document.querySelector('.sheet.on');if(o){closeAll();return 1}return 0})()",
                        v -> { if (!"1".equals(v)) finish(); });
            }
        });
        web.loadUrl("file:///android_asset/index.html");
    }

    @Override
    protected void onPause() { if (web != null) web.onPause(); super.onPause(); }

    @Override
    protected void onResume() { super.onResume(); if (web != null) web.onResume(); }

    @Override
    protected void onDestroy() { if (web != null) { web.destroy(); web = null; } super.onDestroy(); }
}
