#!/usr/bin/env node
/**
 * Builds the GitHub release body. Every release gets the same download table,
 * install notes and troubleshooting so users always know which file to grab.
 */

const fs = require('fs');

const env = process.env;
const repo = env.REPO || 'yasinULLAH/Al-Furqan-Studio';
const versionName = env.VERSION_NAME || '0.0.0';
const versionCode = env.VERSION_CODE || '0';
const buildNumber = env.BUILD_NUMBER || versionName.split('.').pop();
const sha = (env.COMMIT_SHA || '').slice(0, 7);
const date = new Date().toISOString().slice(0, 10);

const pagesUrl = `https://${repo.split('/')[0].toLowerCase()}.github.io/${repo.split('/')[1]}/`;
const releasesUrl = `https://github.com/${repo}/releases`;
const latest = `https://github.com/${repo}/releases/latest/download`;

const offlineVersioned = `Al-Furqan-Studio-v${versionName}-offline.apk`;
const offlineStable = 'Al-Furqan-Studio-offline.apk';
const liveApk = 'Al-Furqan-Studio-live.apk';
const portableExe = 'Al-Furqan-Studio-portable.exe';

let changes = '';
if (env.CHANGES_FILE && fs.existsSync(env.CHANGES_FILE)) {
    changes = fs.readFileSync(env.CHANGES_FILE, 'utf8').trim();
}
if (!changes) {
    changes = '- Maintenance build (see commit history for details).';
}

const body = `# Nur Al-Quran Studio v${versionName}

**Offline-first Quran study suite** - 604-page Tajweed Mushaf, 30 classical Tafsirs, 25 translations
(Urdu, English, Bengali, Pashto), personal Tafsir notebook, thematic linker, Arabic root analyzer,
Hifz spaced repetition, Khatam planner, curated Duas, Quranic games, Tasbih and peer-to-peer sync.
Everything runs on your own device: no account, no server, no tracking.

| Version | Build | Release date | Web version |
| --- | --- | --- | --- |
| \`v${versionName}\` | ${versionCode} | ${date} | [Open PWA](${pagesUrl}) |

## Download

| Download | File | Size | What it is |
| --- | --- | --- | --- |
| **Live APK (recommended)** | [\`${liveApk}\`](${latest}/${liveApk}) | ~1 MB shell | Install once and forget. Opens the hosted app; after the first online launch the service worker keeps the whole app cached, so it works with no internet and quietly updates itself from the web. |
| **Offline APK (frozen copy)** | [\`${offlineStable}\`](${latest}/${offlineStable}) | full app inside | The complete app is bundled inside the APK. Works offline on the very first launch, forever. To update it, install the newer APK; your saved data is kept. Version-pinned copy: \`${offlineVersioned}\`. |
| **Portable EXE (Windows)** | [\`${portableExe}\`](${latest}/${portableExe}) | single file | No installer, no local server. Runs from a USB stick, fully offline, fullscreen. |

All older builds: [releases](${releasesUrl}) - checksums: [\`SHA256SUMS.txt\`](${latest}/SHA256SUMS.txt)

### Which APK should I pick?

- **Live APK** - daily driver. Needs internet only for the very first launch, then it is offline capable
  and self-updating.
- **Offline APK** - frozen/archived deployment for a device that will never see the internet, or when you
  want the exact same build forever. Each update means installing the new APK again.

> The two APKs are separate Android apps (\`com.alfurqan.studio\` and \`com.alfurqan.studio.live\`), so they
> can live side by side. Their local data is **not** shared - use the app's own Export/Import if you want
> to move your notes and progress between them.

## Install notes

1. Download the APK on the phone and tap it. Allow "Install unknown apps" for your browser/file manager
   when Android asks.
2. If the system reports a signature conflict, uninstall the old debug-signed test APK once - releases
   from this version on are signed with one permanent keystore, so every future update installs straight
   over the previous one and keeps your data.
3. The app is fullscreen by design: no status bar, no navigation bar, no title bar. Swipe from an edge to
   reveal the system bars temporarily; the keyboard still lifts the page correctly.
4. For the portable EXE: unzip nothing, just run the file. Windows SmartScreen may ask once because the
   build is not code-signed - choose "More info" > "Run anyway".

### Troubleshooting

- **Stuck on "Installing..."** on some OEM installers (Infinix XOS, Tecno, Realme): temporarily turn off
  Play Protect during installation. The APK is zipaligned and V2/V3 signed; the stall is an installer
  quirk, not a broken download.
- **Live APK shows "internet needed" on first launch**: it needs one successful online load before the
  offline cache exists. Connect, tap Retry, and it will never ask again.
- **App does not show a new version yet**: GitHub Pages caches for ~10 minutes and the service worker
  updates on the next launch. Fully close and reopen the app once.
- Any startup problem shows a "Startup Error" screen with a **Copy Error** button - paste that text into
  a GitHub issue.

## What's new in v${versionName}

${changes}

## Build details

- Commit: \`${sha || 'unknown'}\`
- Android: pure native WebView shell, \`minSdk 24\`, \`targetSdk 34\`, JDK 17, Gradle 8.7, no third-party
  web-to-app wrapper. Products are signed with the project's permanent release keystore (V1 + V2 + V3),
  verified in CI with \`zipalign -c 4\` and \`apksigner verify --print-certs\`.
- Bundled assets are served from the secure \`https://appassets.androidplatform.net/\` origin, never
  \`file://\`, so service workers, camera/mic, clipboard and storage all work offline.
- Windows: Electron portable build with the whole app embedded. Built and published by GitHub Actions on
  every commit to \`main\`.
`;

const outPath = env.RELEASE_NOTES_FILE;
if (outPath) {
    fs.writeFileSync(outPath, body, 'utf8');
    console.log(`Release notes written to ${outPath}`);
} else {
    process.stdout.write(body);
}
