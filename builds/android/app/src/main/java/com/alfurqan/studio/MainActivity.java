package com.alfurqan.studio;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.DownloadManager;
import android.content.ActivityNotFoundException;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.ContentValues;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.os.Handler;
import android.os.Looper;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.CookieManager;
import android.webkit.DownloadListener;
import android.webkit.JavascriptInterface;
import android.webkit.PermissionRequest;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ValueCallback;
import android.webkit.WebBackForwardList;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.webkit.WebViewAssetLoader;

import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStream;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.util.ArrayList;
import java.util.List;

/**
 * Single native WebView shell used by both product flavors.
 *
 * bundled -> loads the offline copy from inside the APK through
 *            WebViewAssetLoader (real https:// origin, so service workers,
 *            camera/mic, clipboard and IndexedDB all behave like the web).
 * live    -> loads the GitHub Pages PWA; its service worker makes it offline
 *            capable after the very first online launch.
 *
 * Everything that can throw on quirky OEM firmware (Infinix XOS, Android 13+)
 * is wrapped in try/catch and the whole startup path is guarded by a
 * selectable "Startup Error" screen with a Copy Error button.
 */
public class MainActivity extends Activity {

    private static final String ASSET_HOST = "appassets.androidplatform.net";
    private static final String ASSET_ORIGIN = "https://" + ASSET_HOST;
    private static final int REQ_FILE_CHOOSER = 1001;
    private static final int REQ_WEB_PERMISSIONS = 1002;
    private static final int REQ_STORAGE = 1003;
    private static final String DOWNLOAD_DIR_NAME = "Nur Al-Quran Studio";

    private FrameLayout rootLayout;
    private WebView webView;
    private WebViewAssetLoader assetLoader;
    private ValueCallback<Uri[]> filePathCallback;
    private PermissionRequest pendingPermissionRequest;

    private boolean loadedAppOnce = false;
    private boolean errorPageVisible = false;
    private boolean rendererRecovered = false;
    private int coldStartRetries = 0;
    private final Handler uiHandler = new Handler(Looper.getMainLooper());
    private String lastErrorMessage = "";

    // ---------------------------------------------------------------------
    // Lifecycle
    // ---------------------------------------------------------------------

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        try {
            requestWindowFeature(Window.FEATURE_NO_TITLE);
        } catch (Throwable ignored) {
        }
        try {
            initApp(savedInstanceState);
        } catch (Throwable t) {
            showStartupError(t);
        }
    }

    private void initApp(Bundle savedInstanceState) {
        setContentView(R.layout.activity_main);
        rootLayout = findViewById(R.id.root_layout);
        webView = findViewById(R.id.webview);

        assetLoader = new WebViewAssetLoader.Builder()
                .addPathHandler("/assets/", new WebViewAssetLoader.AssetsPathHandler(this))
                .build();

        configureWebView();
        attachDownloadListener();
        attachJavaScriptBridge();

        boolean restored = false;
        if (savedInstanceState != null) {
            try {
                WebBackForwardList list = webView.restoreState(savedInstanceState);
                restored = list != null;
            } catch (Throwable ignored) {
                restored = false;
            }
        }
        if (!restored) {
            loadStartUrl();
        }

        // System bars / insets are only touched AFTER setContentView, on a
        // posted runnable, and never from inside an insets listener.
        rootLayout.post(new Runnable() {
            @Override
            public void run() {
                applySystemBars();
                hideSystemBars();
                requestLegacyStoragePermission();
            }
        });
    }

    @Override
    protected void onResume() {
        super.onResume();
        applyCacheModeForNetwork();
        hideSystemBars();
        try {
            if (webView != null) {
                webView.onResume();
            }
        } catch (Throwable ignored) {
        }
    }

    @Override
    protected void onPause() {
        try {
            if (webView != null) {
                webView.onPause();
                CookieManager.getInstance().flush();
            }
        } catch (Throwable ignored) {
        }
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        uiHandler.removeCallbacksAndMessages(null);
        try {
            if (webView != null) {
                webView.setWebChromeClient(null);
                webView.destroy();
            }
        } catch (Throwable ignored) {
        }
        super.onDestroy();
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) {
            hideSystemBars();
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        try {
            if (webView != null) {
                webView.saveState(outState);
            }
        } catch (Throwable ignored) {
        }
        super.onSaveInstanceState(outState);
    }

    @Override
    public void onBackPressed() {
        try {
            if (webView != null && webView.canGoBack()) {
                webView.goBack();
                return;
            }
        } catch (Throwable ignored) {
        }
        super.onBackPressed();
    }

    // ---------------------------------------------------------------------
    // WebView wiring
    // ---------------------------------------------------------------------

    @SuppressLint("SetJavaScriptEnabled")
    private void configureWebView() {
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setJavaScriptCanOpenWindowsAutomatically(true);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setSupportMultipleWindows(false);
        settings.setUseWideViewPort(true);
        settings.setLoadWithOverviewMode(true);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);
        settings.setAllowContentAccess(true);
        settings.setAllowFileAccess(false);
        settings.setAllowFileAccessFromFileURLs(false);
        settings.setAllowUniversalAccessFromFileURLs(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE);
        // Never LOAD_NO_CACHE / LOAD_CACHE_ONLY here: the live flavor relies on
        // LOAD_DEFAULT plus its service worker for offline behaviour.
        settings.setCacheMode(WebSettings.LOAD_DEFAULT);
        settings.setTextZoom(100);

        if (BuildConfig.DEBUG) {
            WebView.setWebContentsDebuggingEnabled(true);
        }

        setupCookies();

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                if (assetLoader != null && isBundled()) {
                    try {
                        return assetLoader.shouldInterceptRequest(request.getUrl());
                    } catch (Throwable ignored) {
                        return null;
                    }
                }
                return null;
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if (uri == null) {
                    return false;
                }
                String scheme = uri.getScheme();
                if ("http".equalsIgnoreCase(scheme) || "https".equalsIgnoreCase(scheme)) {
                    // Keep navigation inside the app (PWA routes, anchors, CDNs).
                    return false;
                }
                // mailto:, tel:, intent:, etc. go to the system.
                try {
                    startActivity(new Intent(Intent.ACTION_VIEW, uri));
                } catch (Throwable ignored) {
                }
                return true;
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                if (!errorPageVisible && url != null && !url.startsWith("data:") && !url.startsWith("about:")) {
                    loadedAppOnce = true;
                    coldStartRetries = 0;
                    if (isLive() && isNetworkAvailable()) {
                        try {
                            view.getSettings().setCacheMode(WebSettings.LOAD_DEFAULT);
                        } catch (Throwable ignored) {
                        }
                    }
                }
                try {
                    CookieManager.getInstance().flush();
                } catch (Throwable ignored) {
                }
                injectDownloadHook(view);
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                if (request == null || !request.isForMainFrame()) {
                    return;
                }
                int code = -1;
                String description = "";
                try {
                    code = error.getErrorCode();
                    description = String.valueOf(error.getDescription()) + " (" + code + ")";
                } catch (Throwable ignored) {
                }
                if (isLive() && coldStartRetries < 2 && isRecoverableNetworkError(code)) {
                    coldStartRetries++;
                    try {
                        view.getSettings().setCacheMode(WebSettings.LOAD_CACHE_ELSE_NETWORK);
                    } catch (Throwable ignored) {
                    }
                    long delay = coldStartRetries == 1 ? 350L : 900L;
                    uiHandler.postDelayed(new Runnable() {
                        @Override
                        public void run() {
                            if (webView != null) {
                                errorPageVisible = false;
                                webView.loadUrl(getStartUrl());
                            }
                        }
                    }, delay);
                    return;
                }
                lastErrorMessage = "URL: " + request.getUrl() + "\nReason: " + description;
                if (!loadedAppOnce) {
                    showOfflineErrorPage(lastErrorMessage);
                } else if (isLive()) {
                    toast("Connection problem. The cached copy keeps working offline.");
                }
            }

            @Override
            public boolean onRenderProcessGone(WebView view, RenderProcessGoneDetail detail) {
                // Some OEM WebView builds kill the renderer under memory
                // pressure. Recover once instead of letting the app die.
                if (rendererRecovered) {
                    showStartupError(new RuntimeException("WebView renderer crashed twice."));
                    return true;
                }
                rendererRecovered = true;
                try {
                    ViewGroup parent = (ViewGroup) view.getParent();
                    if (parent != null) {
                        parent.removeView(view);
                    }
                    view.destroy();
                } catch (Throwable ignored) {
                }
                try {
                    rebuildWebView();
                } catch (Throwable t) {
                    showStartupError(t);
                }
                return true;
            }
        });

        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onPermissionRequest(final PermissionRequest request) {
                runOnUiThread(new Runnable() {
                    @Override
                    public void run() {
                        handleWebPermissionRequest(request);
                    }
                });
            }

            @Override
            public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback,
                                             FileChooserParams params) {
                return openFileChooser(callback, params);
            }
        });
    }

    private void rebuildWebView() {
        if (rootLayout == null) {
            return;
        }
        webView = new WebView(this);
        webView.setLayoutParams(new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        webView.setBackgroundColor(Color.parseColor("#0B2E28"));
        rootLayout.addView(webView, 0);
        configureWebView();
        attachDownloadListener();
        attachJavaScriptBridge();
        loadStartUrl();
    }

    private void setupCookies() {
        try {
            CookieManager cookieManager = CookieManager.getInstance();
            cookieManager.setAcceptCookie(true);
            if (Build.VERSION.SDK_INT >= 21) {
                cookieManager.setAcceptThirdPartyCookies(webView, true);
            }
        } catch (Throwable ignored) {
        }
    }

    private boolean isBundled() {
        return "bundled".equals(BuildConfig.FLAVOR);
    }

    private boolean isLive() {
        return "live".equals(BuildConfig.FLAVOR);
    }

    private String getStartUrl() {
        return BuildConfig.START_URL;
    }

    private boolean isNetworkAvailable() {
        try {
            ConnectivityManager cm = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
            if (cm == null) return false;
            Network network = cm.getActiveNetwork();
            if (network == null) return false;
            NetworkCapabilities caps = cm.getNetworkCapabilities(network);
            return caps != null && caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET);
        } catch (Throwable ignored) {
            return true;
        }
    }

    private void applyCacheModeForNetwork() {
        try {
            if (webView == null || !isLive()) return;
            webView.getSettings().setCacheMode(isNetworkAvailable()
                    ? WebSettings.LOAD_DEFAULT
                    : WebSettings.LOAD_CACHE_ELSE_NETWORK);
        } catch (Throwable ignored) {
        }
    }

    private boolean isRecoverableNetworkError(int code) {
        return code == WebViewClient.ERROR_HOST_LOOKUP
                || code == WebViewClient.ERROR_CONNECT
                || code == WebViewClient.ERROR_IO
                || code == WebViewClient.ERROR_TIMEOUT;
    }

    private void loadStartUrl() {
        if (webView == null) {
            return;
        }
        errorPageVisible = false;
        coldStartRetries = 0;
        applyCacheModeForNetwork();
        try {
            webView.loadUrl(getStartUrl());
        } catch (Throwable t) {
            showStartupError(t);
        }
    }

    // ---------------------------------------------------------------------
    // Permissions requested by web content (camera / microphone)
    // ---------------------------------------------------------------------

    private void handleWebPermissionRequest(PermissionRequest request) {
        try {
            List<String> needed = new ArrayList<>();
            for (String resource : request.getResources()) {
                if (PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(resource)) {
                    needed.add(Manifest.permission.CAMERA);
                } else if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(resource)) {
                    needed.add(Manifest.permission.RECORD_AUDIO);
                }
            }
            if (needed.isEmpty()) {
                request.grant(request.getResources());
                return;
            }
            List<String> missing = new ArrayList<>();
            for (String permission : needed) {
                if (checkSelfPermission(permission) != PackageManager.PERMISSION_GRANTED) {
                    missing.add(permission);
                }
            }
            if (missing.isEmpty()) {
                request.grant(request.getResources());
                return;
            }
            pendingPermissionRequest = request;
            requestPermissions(missing.toArray(new String[0]), REQ_WEB_PERMISSIONS);
        } catch (Throwable ignored) {
            try {
                request.deny();
            } catch (Throwable ignoredToo) {
            }
        }
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode != REQ_WEB_PERMISSIONS) {
            return;
        }
        PermissionRequest request = pendingPermissionRequest;
        pendingPermissionRequest = null;
        if (request == null) {
            return;
        }
        boolean granted = grantResults.length > 0;
        for (int result : grantResults) {
            if (result != PackageManager.PERMISSION_GRANTED) {
                granted = false;
                break;
            }
        }
        try {
            if (granted) {
                request.grant(request.getResources());
            } else {
                request.deny();
            }
        } catch (Throwable ignored) {
        }
    }

    private void requestLegacyStoragePermission() {
        try {
            if (Build.VERSION.SDK_INT <= 28
                    && checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) != PackageManager.PERMISSION_GRANTED) {
                requestPermissions(new String[]{Manifest.permission.WRITE_EXTERNAL_STORAGE}, REQ_STORAGE);
            }
        } catch (Throwable ignored) {
        }
    }

    // ---------------------------------------------------------------------
    // File chooser (<input type="file">) for import / restore
    // ---------------------------------------------------------------------

    private boolean openFileChooser(ValueCallback<Uri[]> callback, WebChromeClient.FileChooserParams params) {
        if (filePathCallback != null) {
            filePathCallback.onReceiveValue(null);
        }
        filePathCallback = callback;
        try {
            Intent intent = new Intent(Intent.ACTION_GET_CONTENT);
            intent.addCategory(Intent.CATEGORY_OPENABLE);
            String type = "*/*";
            if (params != null) {
                String[] acceptTypes = params.getAcceptTypes();
                if (acceptTypes != null && acceptTypes.length > 0
                        && acceptTypes[0] != null && acceptTypes[0].trim().length() > 0) {
                    String first = acceptTypes[0].trim();
                    if (first.contains("/")) {
                        type = first;
                    }
                }
            }
            intent.setType(type);
            if (params != null && params.getMode() == WebChromeClient.FileChooserParams.MODE_OPEN_MULTIPLE) {
                intent.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
            }
            startActivityForResult(Intent.createChooser(intent, "Select file"), REQ_FILE_CHOOSER);
            return true;
        } catch (ActivityNotFoundException e) {
            filePathCallback = null;
            toast("No file manager available on this device.");
            return false;
        } catch (Throwable t) {
            filePathCallback = null;
            return false;
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        if (requestCode != REQ_FILE_CHOOSER) {
            super.onActivityResult(requestCode, resultCode, data);
            return;
        }
        if (filePathCallback == null) {
            return;
        }
        Uri[] results = null;
        try {
            if (resultCode == RESULT_OK && data != null) {
                ClipData clipData = data.getClipData();
                if (clipData != null) {
                    results = new Uri[clipData.getItemCount()];
                    for (int i = 0; i < clipData.getItemCount(); i++) {
                        results[i] = clipData.getItemAt(i).getUri();
                    }
                } else if (data.getData() != null) {
                    results = new Uri[]{data.getData()};
                }
            }
        } catch (Throwable ignored) {
        }
        filePathCallback.onReceiveValue(results);
        filePathCallback = null;
    }

    // ---------------------------------------------------------------------
    // Downloads: blob:, data: and plain http(s) links
    // ---------------------------------------------------------------------

    private void attachDownloadListener() {
        webView.setDownloadListener(new DownloadListener() {
            @Override
            public void onDownloadStart(String url, String userAgent, String contentDisposition,
                                        String mimetype, long contentLength) {
                if (url == null) {
                    return;
                }
                if (url.startsWith("blob:")) {
                    fetchBlobAndSave(url, guessFileName(contentDisposition, mimetype), mimetype);
                    return;
                }
                if (url.startsWith("data:")) {
                    saveDataUrl(url, guessFileName(contentDisposition, mimetype));
                    return;
                }
                try {
                    DownloadManager.Request request = new DownloadManager.Request(Uri.parse(url));
                    request.setMimeType(mimetype);
                    request.addRequestHeader("User-Agent", userAgent);
                    request.setNotificationVisibility(
                            DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
                    request.setDestinationInExternalPublicDir(
                            Environment.DIRECTORY_DOWNLOADS,
                            DOWNLOAD_DIR_NAME + "/" + guessFileName(contentDisposition, mimetype));
                    DownloadManager manager = (DownloadManager) getSystemService(Context.DOWNLOAD_SERVICE);
                    if (manager != null) {
                        manager.enqueue(request);
                        toast("Downloading…");
                    }
                } catch (Throwable t) {
                    try {
                        startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
                    } catch (Throwable ignored) {
                        toast("Could not download this file.");
                    }
                }
            }
        });
    }

    private void injectDownloadHook(WebView view) {
        if (view == null) {
            return;
        }
        try {
            view.evaluateJavascript(DOWNLOAD_HOOK_JS, null);
        } catch (Throwable ignored) {
        }
    }

    private void fetchBlobAndSave(String blobUrl, String fileName, String mime) {
        try {
            String js = "(function(){"
                    + "fetch(" + jsString(blobUrl) + ").then(function(r){return r.blob();}).then(function(b){"
                    + "var fr=new FileReader();fr.onloadend=function(){"
                    + "var d=String(fr.result||'');var i=d.indexOf(',');var b64=i>=0?d.substring(i+1):'';"
                    + "AndroidApp.saveBase64(" + jsString(fileName) + "," + jsString(mime == null ? "" : mime)
                    + ",b64);};fr.readAsDataURL(b);"
                    + "}).catch(function(e){AndroidApp.toast('Download failed: '+e);});"
                    + "})();";
            webView.evaluateJavascript(js, null);
        } catch (Throwable t) {
            toast("Could not save this file.");
        }
    }

    private void saveDataUrl(String dataUrl, String fileName) {
        try {
            int comma = dataUrl.indexOf(',');
            if (comma < 0) {
                return;
            }
            String header = dataUrl.substring(0, comma);
            String payload = dataUrl.substring(comma + 1);
            String mime = "application/octet-stream";
            int mimeStart = header.indexOf(':');
            int mimeEnd = header.indexOf(';');
            if (mimeStart >= 0 && mimeEnd > mimeStart) {
                mime = header.substring(mimeStart + 1, mimeEnd);
            }
            byte[] bytes;
            if (header.contains("base64")) {
                bytes = Base64.decode(payload, Base64.DEFAULT);
            } else {
                bytes = Uri.decode(payload).getBytes("UTF-8");
            }
            writeBytesToDownloads(fileName, mime, bytes);
        } catch (Throwable t) {
            toast("Could not save this file: " + t.getMessage());
        }
    }

    private void writeBytesToDownloads(String fileName, String mime, byte[] bytes) {
        String safeName = sanitizeFileName(fileName);
        if (safeName.length() == 0) {
            safeName = "nur-al-quran-" + System.currentTimeMillis();
        }
        String safeMime = (mime == null || mime.length() == 0) ? "application/octet-stream" : mime;
        try {
            if (Build.VERSION.SDK_INT >= 29) {
                ContentValues values = new ContentValues();
                values.put(MediaStore.MediaColumns.DISPLAY_NAME, safeName);
                values.put(MediaStore.MediaColumns.MIME_TYPE, safeMime);
                values.put(MediaStore.MediaColumns.RELATIVE_PATH,
                        Environment.DIRECTORY_DOWNLOADS + "/" + DOWNLOAD_DIR_NAME);
                values.put(MediaStore.MediaColumns.IS_PENDING, 1);
                Uri uri = getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values);
                if (uri == null) {
                    throw new IllegalStateException("MediaStore refused the download entry");
                }
                OutputStream out = getContentResolver().openOutputStream(uri);
                if (out == null) {
                    throw new IllegalStateException("No output stream");
                }
                out.write(bytes);
                out.flush();
                out.close();
                ContentValues done = new ContentValues();
                done.put(MediaStore.MediaColumns.IS_PENDING, 0);
                getContentResolver().update(uri, done, null, null);
            } else {
                File dir = new File(
                        Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS),
                        DOWNLOAD_DIR_NAME);
                if (!dir.exists() && !dir.mkdirs()) {
                    throw new IllegalStateException("Cannot create the Download folder");
                }
                File target = uniqueFile(dir, safeName);
                FileOutputStream out = new FileOutputStream(target);
                out.write(bytes);
                out.flush();
                out.close();
            }
            toast("Saved to Downloads/" + DOWNLOAD_DIR_NAME + "/" + safeName);
        } catch (Throwable t) {
            toast("Could not save file: " + t.getMessage());
        }
    }

    private static File uniqueFile(File dir, String name) {
        File candidate = new File(dir, name);
        if (!candidate.exists()) {
            return candidate;
        }
        int dot = name.lastIndexOf('.');
        String base = dot > 0 ? name.substring(0, dot) : name;
        String ext = dot > 0 ? name.substring(dot) : "";
        for (int i = 1; i < 500; i++) {
            File next = new File(dir, base + "-" + i + ext);
            if (!next.exists()) {
                return next;
            }
        }
        return new File(dir, base + "-" + System.currentTimeMillis() + ext);
    }

    private static String sanitizeFileName(String name) {
        if (name == null) {
            return "";
        }
        String cleaned = name.replace('\\', '/');
        int slash = cleaned.lastIndexOf('/');
        if (slash >= 0) {
            cleaned = cleaned.substring(slash + 1);
        }
        cleaned = cleaned.replaceAll("[\\r\\n\\t\\\"<>|:*?]", "_").trim();
        if (cleaned.length() > 120) {
            cleaned = cleaned.substring(cleaned.length() - 120);
        }
        return cleaned;
    }

    private static String guessFileName(String contentDisposition, String mime) {
        if (contentDisposition != null) {
            String[] parts = contentDisposition.split(";");
            for (String part : parts) {
                String trimmed = part.trim();
                if (trimmed.startsWith("filename=")) {
                    String value = trimmed.substring("filename=".length()).replace("\"", "").trim();
                    if (value.length() > 0) {
                        return sanitizeFileName(value);
                    }
                }
            }
        }
        String extension = "bin";
        if (mime != null) {
            if (mime.contains("json")) {
                extension = "json";
            } else if (mime.contains("pdf")) {
                extension = "pdf";
            } else if (mime.contains("png")) {
                extension = "png";
            } else if (mime.contains("word")) {
                extension = "docx";
            } else if (mime.contains("markdown")) {
                extension = "md";
            } else if (mime.contains("text")) {
                extension = "txt";
            }
        }
        return "nur-al-quran-" + System.currentTimeMillis() + "." + extension;
    }

    // ---------------------------------------------------------------------
    // JS bridge
    // ---------------------------------------------------------------------

    private void attachJavaScriptBridge() {
        try {
            webView.addJavascriptInterface(new WebAppBridge(), "AndroidApp");
        } catch (Throwable ignored) {
        }
    }

    private class WebAppBridge {
        @JavascriptInterface
        public void saveBase64(String fileName, String mime, String base64) {
            try {
                if (base64 == null || base64.length() == 0) {
                    toast("Nothing to save.");
                    return;
                }
                final byte[] bytes = Base64.decode(base64, Base64.DEFAULT);
                final String name = fileName;
                final String type = mime;
                runOnUiThread(new Runnable() {
                    @Override
                    public void run() {
                        writeBytesToDownloads(name, type, bytes);
                    }
                });
            } catch (Throwable t) {
                toast("Could not save file: " + t.getMessage());
            }
        }

        @JavascriptInterface
        public void copyText(String text) {
            try {
                ClipboardManager clipboard =
                        (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
                if (clipboard != null) {
                    clipboard.setPrimaryClip(ClipData.newPlainText("Nur Al-Quran Studio", text));
                }
            } catch (Throwable ignored) {
            }
        }

        @JavascriptInterface
        public void retry() {
            runOnUiThread(new Runnable() {
                @Override
                public void run() {
                    loadStartUrl();
                }
            });
        }

        @JavascriptInterface
        public void openExternal(String url) {
            try {
                startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
            } catch (Throwable ignored) {
            }
        }

        @JavascriptInterface
        public void toast(final String message) {
            runOnUiThread(new Runnable() {
                @Override
                public void run() {
                    MainActivity.this.toast(message);
                }
            });
        }
    }

    // ---------------------------------------------------------------------
    // Fullscreen + insets
    // ---------------------------------------------------------------------

    private void applySystemBars() {
        try {
            Window window = getWindow();
            window.addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
            if (Build.VERSION.SDK_INT >= 28) {
                WindowManager.LayoutParams attributes = window.getAttributes();
                attributes.layoutInDisplayCutoutMode =
                        WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
                window.setAttributes(attributes);
            }
        } catch (Throwable ignored) {
        }
        applySafeInsets();
    }

    /**
     * Pad ONLY the software keyboard inset. Status bar / navigation bar /
     * cutout insets are deliberately ignored so pages render truly
     * edge-to-edge with no empty strip at the top.
     */
    private void applySafeInsets() {
        try {
            rootLayout.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
                @Override
                public WindowInsets onApplyWindowInsets(View view, WindowInsets insets) {
                    int keyboardBottom = 0;
                    try {
                        if (Build.VERSION.SDK_INT >= 30) {
                            keyboardBottom = insets.getInsets(WindowInsets.Type.ime()).bottom;
                        } else {
                            int systemBottom = insets.getSystemWindowInsetBottom();
                            if (systemBottom > dp(120)) {
                                keyboardBottom = systemBottom;
                            }
                        }
                    } catch (Throwable ignored) {
                    }
                    if (view.getPaddingBottom() != keyboardBottom) {
                        view.setPadding(0, 0, 0, keyboardBottom);
                    }
                    return insets;
                }
            });
            rootLayout.requestApplyInsets();
        } catch (Throwable ignored) {
        }
    }

    /** Sticky immersive fullscreen: hides BOTH status bar and navigation bar. */
    private void hideSystemBars() {
        try {
            Window window = getWindow();
            if (Build.VERSION.SDK_INT >= 30) {
                window.setDecorFitsSystemWindows(false);
                if (window.getInsetsController() != null) {
                    window.getInsetsController().setSystemBarsBehavior(
                            WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                    window.getInsetsController().hide(
                            WindowInsets.Type.statusBars() | WindowInsets.Type.navigationBars());
                }
            } else if (Build.VERSION.SDK_INT >= 19) {
                window.getDecorView().setSystemUiVisibility(
                        View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                                | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                                | View.SYSTEM_UI_FLAG_FULLSCREEN
                                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                                | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
            }
        } catch (Throwable ignored) {
        }
    }

    // ---------------------------------------------------------------------
    // Error screens
    // ---------------------------------------------------------------------

    private void showOfflineErrorPage(String details) {
        errorPageVisible = true;
        String safeDetails = escapeHtml(details);
        String badge = isBundled() ? "Bundled copy could not load" : "First launch needs internet";
        String heading = isBundled()
                ? "The offline copy could not be opened"
                : "This app needs internet once";
        String message = isBundled()
                ? "The app files inside this APK could not be read. Reinstall the latest APK from the "
                  + "GitHub releases page, or tap Retry if you only need to reload."
                : "Connect to a network and tap <strong>Retry</strong>. After the first successful "
                  + "load the whole app is cached on your phone and keeps working with no internet at all.";
        String html = "<!DOCTYPE html><html lang=\"en\"><head>"
                + "<meta charset=\"utf-8\">"
                + "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1,viewport-fit=cover\">"
                + "<title>Connection needed</title>"
                + "<style>"
                + "html,body{margin:0;height:100%;background:#0b2e28;color:#eaf7f3;"
                + "font-family:-apple-system,'Segoe UI',Roboto,sans-serif;}"
                + ".wrap{min-height:100%;display:flex;align-items:center;justify-content:center;padding:28px;box-sizing:border-box;}"
                + ".card{max-width:520px;text-align:center;}"
                + ".badge{display:inline-block;font-size:12px;letter-spacing:.18em;text-transform:uppercase;"
                + "color:#7fe3d5;border:1px solid #1f6f63;border-radius:999px;padding:6px 14px;margin-bottom:20px;}"
                + "h1{font-size:24px;margin:0 0 12px;font-weight:700;}"
                + "p{color:#b7d6cf;line-height:1.6;font-size:15px;margin:0 0 22px;}"
                + "button{appearance:none;border:0;border-radius:12px;padding:14px 22px;font-size:15px;"
                + "font-weight:600;margin:0 6px 10px;background:#0d9488;color:#fff;}"
                + "button.secondary{background:transparent;border:1px solid #2b6f64;color:#cfeee7;}"
                + "pre{text-align:left;white-space:pre-wrap;word-break:break-word;font-size:12px;color:#9fc4bc;"
                + "background:#08211d;border:1px solid #14453d;border-radius:12px;padding:14px;margin-top:18px;"
                + "max-height:180px;overflow:auto;}"
                + "</style></head><body><div class=\"wrap\"><div class=\"card\">"
                + "<div class=\"badge\">" + badge + "</div>"
                + "<h1>" + heading + "</h1>"
                + "<p>" + message + "</p>"
                + "<button onclick=\"AndroidApp.retry()\">Retry</button>"
                + "<button class=\"secondary\" onclick=\"copyDetails()\">Copy Error</button>"
                + "<pre id=\"details\">" + safeDetails + "</pre>"
                + "</div></div>"
                + "<script>function copyDetails(){var el=document.getElementById('details');"
                + "AndroidApp.copyText(el?el.innerText:'');}</script>"
                + "</body></html>";
        try {
            webView.loadDataWithBaseURL(ASSET_ORIGIN + "/", html, "text/html", "utf-8", null);
        } catch (Throwable ignored) {
            showStartupError(new RuntimeException(details));
        }
    }

    private void showStartupError(Throwable throwable) {
        try {
            StringWriter writer = new StringWriter();
            throwable.printStackTrace(new PrintWriter(writer));
            String details = throwable.getClass().getName() + ": " + throwable.getMessage()
                    + "\n\n" + writer.toString();
            lastErrorMessage = details;

            ScrollView scrollView = new ScrollView(this);
            scrollView.setBackgroundColor(Color.parseColor("#0B2E28"));

            LinearLayout box = new LinearLayout(this);
            box.setOrientation(LinearLayout.VERTICAL);
            box.setPadding(dp(22), dp(48), dp(22), dp(22));

            TextView title = new TextView(this);
            title.setText(getString(R.string.startup_error_title));
            title.setTextColor(Color.parseColor("#EAE7DF"));
            title.setTextSize(22);
            title.setTypeface(title.getTypeface(), android.graphics.Typeface.BOLD);

            TextView hint = new TextView(this);
            hint.setText("The app could not start on this device. Copy the details below and share them "
                    + "so the problem can be fixed.");
            hint.setTextColor(Color.parseColor("#9FC4BC"));
            hint.setTextSize(13);
            hint.setPadding(0, dp(10), 0, dp(14));

            TextView detailsView = new TextView(this);
            detailsView.setText(details);
            detailsView.setTextIsSelectable(true);
            detailsView.setTextColor(Color.parseColor("#CFEEE7"));
            detailsView.setTextSize(11);
            detailsView.setTypeface(android.graphics.Typeface.MONOSPACE);
            detailsView.setPadding(dp(14), dp(14), dp(14), dp(14));
            detailsView.setBackgroundColor(Color.parseColor("#08211D"));

            Button copyButton = new Button(this);
            copyButton.setText(getString(R.string.copy_error));
            copyButton.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    try {
                        ClipboardManager clipboard =
                                (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
                        if (clipboard != null) {
                            clipboard.setPrimaryClip(
                                    ClipData.newPlainText("Nur Al-Quran Studio error", lastErrorMessage));
                        }
                        toast("Error copied to clipboard.");
                    } catch (Throwable ignored) {
                    }
                }
            });

            Button retryButton = new Button(this);
            retryButton.setText("Retry");
            retryButton.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    recreate();
                }
            });

            box.addView(title);
            box.addView(hint);
            box.addView(copyButton);
            box.addView(retryButton);
            box.addView(detailsView);
            scrollView.addView(box);
            setContentView(scrollView);
        } catch (Throwable ignored) {
        }
    }

    private static String escapeHtml(String value) {
        if (value == null) {
            return "";
        }
        return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;");
    }

    private static String jsString(String value) {
        if (value == null) {
            return "null";
        }
        StringBuilder builder = new StringBuilder("\"");
        for (int i = 0; i < value.length(); i++) {
            char c = value.charAt(i);
            switch (c) {
                case '\\':
                    builder.append("\\\\");
                    break;
                case '"':
                    builder.append("\\\"");
                    break;
                case '\n':
                    builder.append("\\n");
                    break;
                case '\r':
                    builder.append("\\r");
                    break;
                case '\t':
                    builder.append("\\t");
                    break;
                case '<':
                    builder.append("\\u003c");
                    break;
                default:
                    if (c < 0x20) {
                        builder.append(String.format("\\u%04x", (int) c));
                    } else {
                        builder.append(c);
                    }
            }
        }
        builder.append("\"");
        return builder.toString();
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private void toast(final String message) {
        try {
            runOnUiThread(new Runnable() {
                @Override
                public void run() {
                    Toast.makeText(MainActivity.this, message, Toast.LENGTH_LONG).show();
                }
            });
        } catch (Throwable ignored) {
        }
    }

    private static final String DOWNLOAD_HOOK_JS =
            "(function(){"
                    + "if(window.__nurDownloadHook){return;}window.__nurDownloadHook=true;"
                    + "function save(url,name,mime){"
                    + "fetch(url).then(function(r){return r.blob();}).then(function(b){"
                    + "var fr=new FileReader();fr.onloadend=function(){"
                    + "var d=String(fr.result||'');var i=d.indexOf(',');"
                    + "var b64=i>=0?d.substring(i+1):'';"
                    + "AndroidApp.saveBase64(name||'download',mime||b.type||'application/octet-stream',b64);"
                    + "};fr.readAsDataURL(b);"
                    + "}).catch(function(e){AndroidApp.toast('Download failed: '+e);});}"
                    + "document.addEventListener('click',function(ev){"
                    + "var t=ev.target;var a=t&&t.closest?t.closest('a[download]'):null;"
                    + "if(!a){return;}var href=a.href||'';"
                    + "if(href.indexOf('blob:')!==0&&href.indexOf('data:')!==0){return;}"
                    + "ev.preventDefault();ev.stopPropagation();"
                    + "save(href,a.getAttribute('download')||'download','');"
                    + "},true);"
                    + "})();";
}
