package com.topstobe.tetajuice;

import android.Manifest;
import android.annotation.SuppressLint;
import android.content.pm.PackageManager;
import android.location.Location;
import android.location.LocationManager;
import android.os.Build;
import android.webkit.JavascriptInterface;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import org.json.JSONObject;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import androidx.webkit.WebViewAssetLoader;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import androidx.activity.ComponentActivity;
import androidx.activity.OnBackPressedCallback;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;

/** «عصاير تيتا»: the whole game is one HTML page inside assets. */
public class MainActivity extends ComponentActivity {
    private WebView web;
    private double fallbackLat = 999, fallbackLon = 999;

    // the answer (yes or no) to the location question leads to the same place
    private final ActivityResultLauncher<String> askPlace =
        registerForActivityResult(new ActivityResultContracts.RequestPermission(), ok -> locate());

    // Back button: close an open panel, else leave the level, else exit.
    private static final String BACK_JS =
        "(function(){var o=document.querySelector('.ov:not(.hide) [data-close]');if(o){o.click();return 'ok'}" +
        "var m=document.querySelector('#map:not(.hide) #mapHome,#farm:not(.hide) #farmHome');if(m){m.click();return 'ok'}" +
        "var g=document.getElementById('game');if(g&&!g.classList.contains('hide')&&g.offsetParent!==null){var h=document.getElementById('homeBtn');if(h){h.click();return 'ok'}}" +
        "return 'exit'})()";

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor("#141C46"));
        setContentView(web);
        hideBars();

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setTextZoom(100);
        s.setSupportZoom(false);

        // serve the game from a https address so sounds (fetch) and storage work like on the web
        final WebViewAssetLoader loader = new WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", new WebViewAssetLoader.AssetsPathHandler(this)).build();
        web.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest req) {
                return loader.shouldInterceptRequest(req.getUrl());
            }
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest req) {
                Uri u = req.getUrl();
                if ("appassets.androidplatform.net".equals(u.getHost())) return false;
                try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception ignored) {}
                return true;
            }
        });

        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                web.evaluateJavascript(BACK_JS, r -> { if (r != null && r.contains("exit")) finish(); });
            }
        });

        web.addJavascriptInterface(new Object() {
            @JavascriptInterface
            public void weather(double lat, double lon) { runOnUiThread(() -> startWeather(lat, lon)); }
            // true only in the test APK: lets the page show its trial tools
            @JavascriptInterface
            public boolean debug() { return (getApplicationInfo().flags & android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE) != 0; }
        }, "TetaNative");

        if (savedInstanceState != null) web.restoreState(savedInstanceState);
        else web.loadUrl("https://appassets.androidplatform.net/assets/index.html");
    }

    // Weather for the farm. Asks for the approximate location once; if refused, uses the time-zone city.
    private void startWeather(double lat, double lon) {
        fallbackLat = lat;
        fallbackLon = lon;
        boolean asked = getPreferences(MODE_PRIVATE).getBoolean("askedPlace", false);
        if (!hasPlace() && !asked) {
            getPreferences(MODE_PRIVATE).edit().putBoolean("askedPlace", true).apply();
            askPlace.launch(Manifest.permission.ACCESS_COARSE_LOCATION);
        } else locate();
    }

    private boolean hasPlace() {
        return checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED;
    }

    @SuppressLint("MissingPermission")
    private void locate() {
        if (hasPlace()) {
            try {
                LocationManager m = (LocationManager) getSystemService(LOCATION_SERVICE);
                Location best = null;
                for (String p : m.getProviders(true)) {
                    Location l = m.getLastKnownLocation(p);
                    if (l != null && (best == null || l.getTime() > best.getTime())) best = l;
                }
                if (best != null) { fetch(best.getLatitude(), best.getLongitude()); return; }
                if (Build.VERSION.SDK_INT >= 30 && m.isProviderEnabled(LocationManager.NETWORK_PROVIDER)) {
                    m.getCurrentLocation(LocationManager.NETWORK_PROVIDER, null, getMainExecutor(), l -> {
                        if (l != null) fetch(l.getLatitude(), l.getLongitude());
                        else fetch(fallbackLat, fallbackLon);
                    });
                    return;
                }
            } catch (Exception ignored) {}
        }
        fetch(fallbackLat, fallbackLon);
    }

    // MET Norway: free, also for commercial use (CC BY 4.0), wants an identifying User-Agent.
    private void fetch(double lat, double lon) {
        if (Math.abs(lat) > 90 || Math.abs(lon) > 180) return;
        new Thread(() -> {
            try {
                // one decimal (about 10 km) is enough for weather and keeps the player's place private
                URL url = new URL(String.format(java.util.Locale.US,
                    "https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=%.1f&lon=%.1f", lat, lon));
                HttpURLConnection c = (HttpURLConnection) url.openConnection();
                c.setRequestProperty("User-Agent", "TetaJuiceSort/1.0 https://github.com/art7modern-cmd/tops-levels");
                c.setConnectTimeout(8000);
                c.setReadTimeout(8000);
                StringBuilder b = new StringBuilder();
                try (BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream(), StandardCharsets.UTF_8))) {
                    for (String line; (line = r.readLine()) != null; ) b.append(line);
                }
                JSONObject d = new JSONObject(b.toString()).getJSONObject("properties")
                    .getJSONArray("timeseries").getJSONObject(0).getJSONObject("data");
                JSONObject now = d.getJSONObject("instant").getJSONObject("details");
                String sym = d.getJSONObject("next_1_hours").getJSONObject("summary").getString("symbol_code");
                String js = "window.onWeather&&onWeather(" + JSONObject.quote(sym) + ","
                    + now.getDouble("air_temperature") + "," + now.getDouble("wind_speed") + ")";
                runOnUiThread(() -> web.evaluateJavascript(js, null));
            } catch (Exception ignored) {}   // no internet: the farm keeps the last known weather
        }).start();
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

    @Override
    protected void onSaveInstanceState(Bundle out) { super.onSaveInstanceState(out); web.saveState(out); }

    @Override
    protected void onPause() { super.onPause(); web.onPause(); }

    @Override
    protected void onResume() { super.onResume(); web.onResume(); }
}
