package app.laopass.offline;

import android.app.Activity;
import android.net.Uri;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.util.Locale;

/** 라오 패스: 앱 안에 든 학습 화면을 인터넷 없이 보여 줘요. */
public class MainActivity extends Activity implements TextToSpeech.OnInitListener {
    static final String HOST = "appassets.androidplatform.net";
    static final String HOME = "https://" + HOST + "/index.html";
    private WebView web;
    private TextToSpeech tts;
    private volatile int ttsState = 0; // 0 준비 중, 1 라오어 가능, 2 불가

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        web.setWebChromeClient(new WebChromeClient());
        web.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView v, String url) {
                Uri u = Uri.parse(url);
                if (HOST.equals(u.getHost())) {
                    String p = u.getPath();
                    if (p == null || p.equals("/")) p = "/index.html";
                    try {
                        InputStream in = getAssets().open(p.substring(1));
                        String type = p.endsWith(".html") ? "text/html" : "application/octet-stream";
                        return new WebResourceResponse(type, "utf-8", in);
                    } catch (Exception e) {
                        // 없는 파일
                    }
                }
                // 앱 밖으로 나가는 요청은 막아요.
                return new WebResourceResponse("text/plain", "utf-8", new ByteArrayInputStream(new byte[0]));
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView v, String url) {
                return !url.startsWith("https://" + HOST + "/");
            }
        });
        web.addJavascriptInterface(new Bridge(), "LaoTTS");
        web.addJavascriptInterface(new WidgetBridge(), "LaoWidget");
        setContentView(web);
        try {
            tts = new TextToSpeech(this, this);
        } catch (Exception e) {
            ttsState = 2;
        }
        if (saved != null) web.restoreState(saved);
        if (web.getUrl() == null) web.loadUrl(HOME);
    }

    @Override
    public void onInit(int status) {
        if (status != TextToSpeech.SUCCESS || tts == null) { ttsState = 2; return; }
        try {
            Locale lo = new Locale("lo", "LA");
            if (tts.isLanguageAvailable(lo) >= TextToSpeech.LANG_AVAILABLE) {
                tts.setLanguage(lo);
                ttsState = 1;
            } else {
                ttsState = 2;
            }
        } catch (Exception e) {
            ttsState = 2;
        }
    }

    class Bridge {
        @JavascriptInterface
        public int state() { return ttsState; }

        @JavascriptInterface
        public void speak(String text, float rate) {
            if (tts == null || ttsState != 1 || text == null) return;
            try {
                tts.setSpeechRate(rate > 0.1f && rate < 3f ? rate : 1f);
                tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, "laopass");
            } catch (Exception e) { /* 무시 */ }
        }

        @JavascriptInterface
        public void stop() {
            try { if (tts != null) tts.stop(); } catch (Exception e) { /* 무시 */ }
        }
    }

    class WidgetBridge {
        @JavascriptInterface
        public void update(String json) {
            if (json == null || json.length() > 60000) return;
            try { LaoWidget.save(getApplicationContext(), json); } catch (Exception e) { /* 무시 */ }
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        web.saveState(out);
    }

    @Override
    public void onBackPressed() {
        if (web.canGoBack()) web.goBack(); else super.onBackPressed();
    }

    @Override
    protected void onPause() {
        web.evaluateJavascript("window.LaoOff&&LaoOff.pushWidget&&LaoOff.pushWidget()", null);
        super.onPause();
        web.onPause();
    }

    @Override
    protected void onResume() { super.onResume(); web.onResume(); }

    @Override
    protected void onDestroy() {
        if (tts != null) { tts.stop(); tts.shutdown(); }
        web.destroy();
        super.onDestroy();
    }
}
