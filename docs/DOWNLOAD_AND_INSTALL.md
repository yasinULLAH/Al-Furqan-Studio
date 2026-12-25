# Download, Install & Update Guide

Everything here is built automatically by GitHub Actions from the `main` branch and published on the
[**Releases**](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest) page.

---

## 1. Choose your download

| Download | File | Size | Works offline? | Updates | Best for |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Live APK** *(recommended)* | [`Al-Furqan-Studio-live.apk`](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest/download/Al-Furqan-Studio-live.apk) | ~0.4 MB | After the first online launch, yes | Automatically, from the web | Daily use on a phone |
| **Offline APK** | [`Al-Furqan-Studio-offline.apk`](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest/download/Al-Furqan-Studio-offline.apk) | ~113 MB | On the very first launch, forever | Reinstall the new APK | No-internet devices, archiving, frozen deployments |
| **Portable EXE** | [`Al-Furqan-Studio-portable.exe`](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest/download/Al-Furqan-Studio-portable.exe) | ~124 MB | Yes | Replace the file | Windows desktops, USB sticks |
| **Web / PWA** | [yasinullah.github.io/Al-Furqan-Studio](https://yasinullah.github.io/Al-Furqan-Studio/) | — | After first load | Automatically | Any browser, no install |

### What's new in v1.0.40 (PWA cache v39)

- **40-language word-by-word packs** with transliteration, selectable and cacheable offline.
- **Surah Progress & Daily Ayah ribbon** in the Quran Viewer, plus **touch swipe** prev/next Ayah navigation.
- **Audio seek scrubber** with elapsed/total time and buffering/playing status.
- **Recent search history chips** and Enter-to-search / Enter-to-analyze shortcuts.
- **Digital Tasbih 2.0** — progress ring, click sound toggle, custom dhikr phrase and target count.
- **Material 3 phone & tablet layouts** — bottom-sheet modals, larger Arabic text, Back-to-Top button, and refined bottom navigation.

Version-pinned copies of the offline APK are also published as
`Al-Furqan-Studio-v<version>-offline.apk` (for example `Al-Furqan-Studio-v1.0.29-offline.apk`) so you can always
go back to an exact build. Checksums: [`SHA256SUMS.txt`](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest/download/SHA256SUMS.txt).

### Live APK vs Offline APK

* **Live APK** — a thin native shell (no browser toolbar, no white top bar, no close button) that opens the
  hosted PWA. On the first successful online load, the app's service worker caches the entire app on the
  phone. From then on it launches and runs with **no internet at all**, and when the phone is online again
  the new version is pulled silently in the background. This is the file you want for normal use.
* **Offline APK** — the complete app (604-page Mushaf, 30 Tafsirs, 25 translations, Duas, libraries, fonts)
  is packed inside the APK. It never contacts the network for the app shell, so it works in airplane mode
  from the first second and forever. Because the code lives inside the APK, **each update = install the new
  APK** (your data is preserved).

> **They do not share data.** The live APK is installed as `com.alfurqan.studio.live`, the offline APK as
> `com.alfurqan.studio`, so both can be installed at the same time — but each keeps its own IndexedDB store.
> Use the app's **Data Management → Export / Import** to move your notes, settings and Hifz progress between
> them.

---

## 2. Install the APK on Android

1. Download the APK on the phone (tap the link above while on the device).
2. Tap the downloaded file. Android will ask to allow *"Install unknown apps"* for your browser or file
   manager — allow it for that app only.
3. Confirm the install and open the app. It starts **fullscreen** (no status bar, no navigation bar, no title
   bar). Swipe from a screen edge to reveal the system bars temporarily.
4. On first start the app shows a splash for a moment while it prepares the local database.

**Requirements:** Android 7.0 (API 24) or newer. No account, no Play Store, no Google services required.

### Keep the same keystore forever

All releases are signed with one permanent release keystore (`V1 + V2 + V3` schemes, RSA 2048). That is what
allows a new APK to install straight over an older one **without uninstalling and without losing app data**.
The certificate SHA-256 is:

```
A2:5D:5E:78:24:EE:91:F4:55:2D:8E:EF:62:8C:4A:0D:2A:9D:38:22:55:36:A7:B7:0B:8F:CD:DB:C3:84:AF:6D
```

CI prints and compares this digest on every build, so a mis-signed APK can never be published.

If you ever install a build signed with a different key (for example an old debug-signed test APK), Android
reports *"App not installed" / signature conflict*. Uninstall that old copy once; every future release then
updates in place.

---

## 3. Install the portable EXE on Windows

1. Download `Al-Furqan-Studio-portable.exe`.
2. Double-click it. There is no installer, no dependencies and no local web server — the app is embedded in
   the single file. It extracts to a temporary folder for the session and leaves no permanent installation.
3. Use `F11` to toggle fullscreen and `Esc` to leave fullscreen.
4. Put it on a USB stick or a sync folder if you want to carry it around.

Windows SmartScreen may warn once because the executable is not code-signed (certificates for Windows
binaries are paid). Choose **More info → Run anyway**. The SHA-256 in `SHA256SUMS.txt` lets you verify the
download yourself.

Exports (DOCX / PDF / JSON backups) are written to `Downloads\Nur Al-Quran Studio\`.

---

## 4. Updating

| Variant | How updates arrive |
| :--- | :--- |
| Live APK | Nothing to do. The site's service worker updates on the next launch when internet is available. If a new release just went out, **close the app completely and reopen it once** (GitHub Pages caches assets for roughly 10 minutes). |
| Offline APK | Download and install the new APK from the Releases page. Same signature + higher versionCode = it installs over the old one, keeping your data. |
| Portable EXE | Replace the `.exe` with the new one. Your data lives in the app's local storage profile, not in the EXE. |
| PWA | Reload the page. The new service worker activates automatically. |

Version numbers are auto-incrementing: every release gets `1.0.<build>` and a strictly larger `versionCode`,
so Android never treats an update as a downgrade. The current release is `v1.0.40`, and the web shell is
cached as `nur-ul-quran-cache-v39` (`pwa-register.js` requests `./sw.js?v39`).

---

## 5. Troubleshooting

| Symptom | Fix |
| :--- | :--- |
| **Infinite "Installing…" spinner** on Infinix XOS, Tecno, Realme or similar OEM skins | Temporarily disable **Play Protect** in the Play Store settings, install, then re-enable it. This is an OEM installer bug that affects valid, zipaligned, V2/V3-signed sideloads. |
| **"App not installed" / signature conflict** | An older build signed with a different key is present. Uninstall it once, then install the new APK. |
| **Live APK: "This app needs internet once"** | It needs one successful online load to create the offline cache. Connect, tap **Retry**. It will not ask again unless app storage is cleared. |
| **Update is not visible yet** | GitHub Pages caches for ~10 minutes and the service worker swaps on the next launch. Fully close and reopen the app. |
| **Blank screen or startup crash on an OEM device** | The app shows a selectable **Startup Error** screen with a **Copy Error** button — copy that text into a GitHub issue. Renderer crashes are recovered automatically once before the error screen appears. |
| **Google reCAPTCHA appears in long multi-site searches** | That is Google's anti-bot check inside a WebView on shared mobile IPs. It is never bypassed automatically — solve it once manually (cookies are enabled so it sticks), or open the search URL in your default browser. |
| **A PDF/DOCX/image export does nothing** | Exports are saved to `Downloads/Nur Al-Quran Studio/` via the system download manager. If saving fails, grant the storage permission Android asks for (Android 9 and older). |
| **No PDF/DOCX import file picker** | The app opens the system file picker; if none is installed, install a file manager app. |

---

## 6. Verify your download (optional)

```bash
# Linux / macOS
sha256sum Al-Furqan-Studio-live.apk

# Windows PowerShell
Get-FileHash .\Al-Furqan-Studio-live.apk -Algorithm SHA256
```

Compare against [`SHA256SUMS.txt`](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest/download/SHA256SUMS.txt).
For APKs you can also check the signature:

```bash
apksigner verify --min-sdk-version 21 --print-certs Al-Furqan-Studio-offline.apk
```

The printed SHA-256 certificate digest must match the one listed in section 2.

---

## 7. How the builds are made

* **Android** — a pure native `Activity + WebView` shell (no third-party web-to-app wrapper, no injected
  toolbar). `compileSdk 34`, `targetSdk 34`, `minSdk 24`, JDK 17, Gradle 8.7, AGP 8.5. The bundled flavor
  serves its assets from `https://appassets.androidplatform.net/` (never `file://`) so service workers,
  camera/microphone, clipboard and storage behave exactly like the web version. Sticky immersive fullscreen
  hides both system bars; only the keyboard inset is padded, so there is never an empty strip at the top.
* **Windows** — Electron portable target with the whole app embedded via a custom privileged `app://`
  protocol, fullscreen by default, external links handed to the default browser.
* **CI** — `.github/workflows/build.yml` builds both APK flavors and the EXE, verifies alignment and
  signature, writes `SHA256SUMS.txt`, publishes the release with a download table and changelog, then commits
  the new version + service-worker cache name back to the repository.
