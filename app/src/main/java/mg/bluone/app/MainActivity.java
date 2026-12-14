package mg.bluone.app;

import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import androidx.appcompat.app.AppCompatActivity;

import com.chaquo.python.PyObject;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;

public class MainActivity extends AppCompatActivity {

    private WebView webView;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        webView = new WebView(this);
        webView.getSettings().setJavaScriptEnabled(true);
        webView.getSettings().setDomStorageEnabled(true);
        webView.setWebViewClient(new WebViewClient());
        setContentView(webView);

        new Thread(() -> {
            if (!Python.isStarted()) {
                Python.start(new AndroidPlatform(this));
            }
            Python py = Python.getInstance();

            // Dossier inscriptible pour SQLite (sinon lecture seule dans l'APK)
            PyObject os = py.getModule("os");
            os.get("environ").callAttr("__setitem__",
                    "BLUONE_DATA_DIR", getFilesDir().getAbsolutePath());

            // Démarre Flask en arrière-plan (bind socket synchrone)
            py.getModule("app").callAttr("run_local_server");

            // Charge la WebView une fois le socket prêt
            new Handler(Looper.getMainLooper()).postDelayed(
                    () -> webView.loadUrl("http://127.0.0.1:5000/"), 300);
        }).start();
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        if (webView != null) webView.destroy();
    }
}