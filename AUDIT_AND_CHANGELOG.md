# Al-Furqan Studio (Nur-Ul-Quran Offline) — Production Audit & Changelog (v40)

## 0.5 Tafsir Hub Multilingual Extension Pack (Mufti Taqi Usmani dataset)

1. **New pack `data/maktaba/quran_ext/`** (27 sources, 671 chunks, ~65 MB) built by `tools/scripts/build_maktaba_ext_data.py` from `quran_mufti_taqi_usmani_multilingual_all_csvs/00_MASTER_…csv`.
   - **12 tafsirs**: Mukhtasar Tafsir in English, Pashto, Hindi, French, Turkish, Indonesian, Bengali, Persian, Spanish, Russian, Chinese + Asan Quran tafsir in Roman Urdu.
   - **15 translations**: Roman Urdu (Taqi Usmani), Arabic transliteration, Pashto, Hindi, French, Turkish, Indonesian, Malay, Persian, German, Spanish, Russian, Chinese, Punjabi (Gurmukhi), Kashmiri.
   - **Skipped on purpose**: Urdu tarjuma/tafsir (identical to `t3048`/`f3048`), English translation (near-duplicate of `t3025`), English Ma'arif al-Quran (already `f3022`), Bengali tarjuma (identical to `dataBNG.AM`), Sindhi (same text as `t2757`), and the machine-romanised Hindi/Punjabi/Bengali/Sindhi/Pashto/Kashmiri columns.
2. **Hub runtime**: extension chunks reuse the base chunk ids and are merged on load (`mjMergeChunk`), cached separately in `mj_quran` as `x<chunkId>`; the hub works unchanged if the pack is absent. `Save Surah` caches both. New language filter chips are generated from the manifest, sources carry an explicit `dir`, and Bengali/Pashto get script-appropriate fonts.
3. **Totals** are now 42 tafsirs + 40 translations (UI badges, meta tags and the Quran Viewer translation group are updated; the viewer group label counts dynamically).
4. **Build tooling**: `prepare-app.js` verifies the extension chunks when the pack exists and `publish_datasets.py` stages `data/maktaba/quran_ext`.

---

## 0.4 v39 / v1.0.40 — Mobile UX Refresh, Surah Progress Strip, Audio Seek, Search History & Tasbih 2.0

1. **Material 3 adaptive layouts (new)**
   - Dedicated tablet (`641–1024 px`) and phone (`≤ 640 px`) layout systems plus compact-phone rules (`≤ 380 px`): glass bottom navigation, bottom-sheet modals with drag handle (all modals except Command Palette) and scrollable modal bodies, 16 px mobile input floor (no iOS focus zoom), responsive Reporting / Data / Themes grids, larger Arabic font clamp in the viewer and Mushaf reader, 8-column Ayah action grid, visible `:focus-visible` outlines, and tap-scale feedback.
   - Mobile header: the PWA Install button collapses to an icon-only `⬇` button, the fullscreen toggle hides on phones, and the theme switcher is compacted. Sidebar nav scrollbar is hidden; toast and Back-to-Top positions respect the mini audio bar and hidden bottom nav.
   - Phone quick workflow bar wraps cleanly, Arabic reader font scales up to `3.4rem` (`4.2rem` in Mushaf reader), and the mobile Recitation form uses a 2-column grid (Surah full width, Qari first).
2. **Surah Progress & Daily Ayah ribbon (new)**
   - `#surahProgressStrip` shows the revelation type pill (`🕋 Meccan` / `🕌 Medinan`), Ayah `n / total` pill, Juz pill, percentage progress bar (`role="progressbar"`), and a `✨ Daily Ayah` button.
   - `✨ Daily Ayah` picks a date-seeded verse from a curated 40-Ayah pool, so the same day always shows the same Ayah. The strip refreshes live when the active Ayah badge changes.
3. **Audio seek scrubber & time labels (new)**
   - `#mainAudioSeekRow` adds a draggable progress range (`#mainAudioSeekRange`) and `elapsed / total` labels (`#mainAudioTimeLabel`) to the audio bar.
   - Loading, buffering (`Buffering S:A...`), and playing (`Playing S:A (Surah)`) states update the status label. Stop resets and disables the scrubber.
4. **Recent search history chips (new)**
   - Press **Enter** in the search box to run a search; recent terms (up to 8, stored in `localStorage` key `nurQuranSearchHistoryV1`) render as one-click chips with a `✕ Clear` button under the search field.
   - Root Word Analyzer also supports **Enter** to run the analysis.
5. **Touch swipe navigation & floating Back-to-Top (new)**
   - In Single-Ayah mode, swipe left / right on the verse area to jump to the next / previous Ayah (guarded against vertical scroll, active text selection, and slow gestures; haptic tick on Android).
   - `#mobileBackToTopBtn` fades in after 420 px of scroll, scrolls smoothly to the top, and hides when the sidebar, word sheet, or fullscreen reader is open.
6. **Digital Tasbih 2.0**
   - Animated SVG progress ring around the tap orb, gentle WebAudio bead click sound with a `🔔 Sound: On / Off` toggle, completion chime, haptic feedback, and a custom dhikr phrase + custom target count (`1–10000`) bar.
7. **Hifz Review Due queue fix**
   - Grading a verse from the global **Review Due** queue now refreshes the due queue in place instead of reloading the selected Surah, shows a **“Masha'Allah! All Hifz reviews are caught up for today”** state when nothing is due, and suppresses duplicate toasts on silent refreshes.
8. **Reliability & security hardening**
   - Escaped peer id, transport, and last-seen values in the Connect & Sync peer list.
   - Unified duplicate dialogs on `showConfirmModal`, enabled both Import and Smart Merge buttons from one file-input handler, and cleanly stops the QR camera scanner when the Connect & Sync modal closes (button, backdrop, or `Esc`).
   - Word Inspector `focusin` auto-open handler is disabled on touch-sized screens (`≤ 1024 px`) so mobile taps behave as expected.
9. **PWA bump** — `CACHE_NAME` → `nur-ul-quran-cache-v39`, registration → `./sw.js?v39`; release `v1.0.40`.

---

## 0.3 v35–v38 — 40-Language Word-by-Word Packs (commit `438a8a2`)

- **Source → packs**: `word_by_word_full.csv` (77,429 rows × 46 columns) builds `data/wbw/` via `tools/scripts/build_wbw_data.py` — `manifest.json`, `trlit.json` (77,429 corpus transliterations), and 40 flat language arrays indexed by `word_id - 1` (42 files, 56.54 MB raw / ~12.47 MB gzipped).
- **Languages**: defaults `en`, `ur`, `ps`; popular `ps-bannu`, `id`, `bn`, `tr`, `hi`, `fa`, `ms`, `fr`, `es`; additional 28 languages (`de`, `ru`, `zh`, `pt`, `ja`, `ko`, `it`, `nl`, `ta`, `ml`, `pa`, `sd`, `ku`, `bs`, `uz`, `az`, `kk`, `sw`, `ha`, `so`, `sq`, `pl`, `sv`, `th`, `vi`, `tl`, `uk`, `am`).
- **Storage & loading**: IndexedDB upgraded to version **10** with new store `wbw_langs` (keyPath `code`). `initWbwEngine` / `ensureWbwPack` / `getWbwWordMeaningSync` / `getWbwTranslitSync` lazy-load packs with in-flight deduplication, `AbortSignal.timeout`, an in-memory `Map` cache, HTML escaping, and fallback to the legacy `word_translations` store when offline.
- **UI integration**: Word-by-Word Inspector + searchable `#wbwLanguagesModal` picker, Continuous-mode hover tooltip (up to 6 languages), Ayah Image Generator language table, Word Whiz / Flashcards games, and Data Management language stats, per-language download, **Download All**, and cache clear.
- **Service worker & builds**: `sw.js` skips `/data/wbw/` so packs are only stored in IndexedDB, and `prepare-app.js` bundles and verifies all 42 WBW files in the Android APK and Electron EXE.

---

## 0.2 v29–v34 — Release Pipeline & Dataset Publishing (summary)

- **CI releases**: version-pinned offline APK + side-by-side live APK + portable EXE; release notes generated per build and scoped to the last release with real download sizes; version/service-worker cache name committed back with `[skip ci]`.
- **Windows hardening**: never leave an invisible window and make exported downloads unique (`495403c`).
- **Dataset publishing**: GitHub Actions workflow publishes the core corpus, Maktaba Jibreel pack, and legacy databases/Tajweed HTML to Kaggle and mirrors them to Google Drive with compressed `data.zip` archives and rclone progress (`e793838`, `22786d1`).
- **Data sync**: automated Kaggle manifest sync commits records the published dataset versions.

---

## 0.1 v28 - Automated Dual-APK + EXE Release Pipeline

1. **Two signed APK flavors from one Gradle project (new)**
   - `bundled` (`com.alfurqan.studio`): the entire app, Maktaba pack, Duas, libraries and fonts are packed into the APK and served through `WebViewAssetLoader` from `https://appassets.androidplatform.net/assets/index.html`, so the secure origin keeps service workers, camera/mic, clipboard and storage working with zero internet.
   - `live` (`com.alfurqan.studio.live`): a ~0.4 MB shell pointing at the GitHub Pages PWA. Needs internet only for the first launch, then the site's service worker serves it offline. Both APKs can be installed side by side.
   - Flavor assets live in `app/src/bundled/assets` (flavor source set), so the live shell never grows no matter how large the offline prepare is.
2. **Permanent release signing** - one RSA 2048 keystore (validity 10000 days) stored in GitHub Secrets (`KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`), V1+V2+V3 explicitly enabled. CI asserts all three schemes, runs `zipalign -c 4`, and compares the APK certificate SHA-256 with the keystore digest. Result: every future update installs over the previous one without uninstalling and without losing data.
3. **Auto-incrementing versioning** - `version.json` + `builds/build-scripts/version.js`; `versionName` = `1.0.<build>`, `versionCode` strictly increasing, shared by both APKs and the EXE. The released version, the `sw.js` cache name and the Android shell hash are committed back to the repo with `[skip ci]`.
4. **Release notes generated per build** - `builds/build-scripts/release-notes.js` emits the download table, install steps, OEM troubleshooting, Play Protect note, signature/data-sharing disclosure and the changelog, and every release carries `SHA256SUMS.txt`.
5. **Fullscreen / OEM crash hardening** - `setDecorFitsSystemWindows`, `getInsetsController`, `setAttributes` and system-bar calls only run after `setContentView` inside `rootLayout.post(...)` with `try/catch (Throwable)`; cookie calls are wrapped; only the IME inset is padded (no empty top strip); renderer-crash recovery plus a selectable "Startup Error" screen with a Copy Error button.
6. **Native app parity for exports/imports** - `DownloadListener` plus a blob/data download bridge writes exports to `Downloads/Nur Al-Quran Studio/` via MediaStore, and `onShowFileChooser` wires the existing `<input type="file">` import flow to the system picker.
7. **Docs** - new `docs/DOWNLOAD_AND_INSTALL.md`, a Download & Install section in `README.md`, and a 1280x640 social preview image at `docs/media/social-preview.png`.

---

## 0. v27 - PWA Refresh & Mobile Toolbar Layout Fixes

1. **Maktaba Jibreel mobile toolbar broken layout (reported bug)**
   - **Root Cause**: the Quran viewer's mobile rule `.quran-subtoolbar > div:last-child { display: grid !important; grid-template-columns: 1fr 1fr; }` also matched the Maktaba toolbar, because that card reuses `class="quran-subtoolbar mj-subtoolbar"` and its `.mj-icon-toolbar` is the last `div`. All 9 reading controls (A-, 100%, A+, line-height, width, compare, bookmark, bookmarks, history) were forced into a stretched 2-column grid.
   - **Fix**: scoped the rule to `#quran .quran-subtoolbar > div:last-child` and gave the Maktaba toolbar a dedicated mobile layout — nav row (prev/next/play) as 3 equal cells, text-size row (A-/100%/A+) as 3 equal cells, and the 6 reading tools as a 6-column grid, all with 40px touch targets.
   - **Also**: the Maktaba select row now uses a compact 2-column grid (Surah | Ayah, then full-width source / compare selects) instead of 4 stacked full-width selects.

2. **PWA release bump**
   - `CACHE_NAME` → `nur-ul-quran-cache-v27`, service worker registration → `./sw.js?v27` in both `index.html` and `pwa-register.js`.
   - Added `controllerchange` handling so an already-installed PWA reloads exactly once when the new release takes control (no reload loop on first install).

---

## 1. Root-Cause Bug Fixes

1. **Tab / Page Reload Persistence Fixed (Zero-Flash Multi-Layer Restoration)**
   - **Root Cause**: During `DOMContentLoaded`, `loadQuranData()` invoked `loadAyah()`, which immediately called `history.replaceState(null, '', '#1:1')` *before* `initialSection` read `window.location.hash`. In addition, `initialSection` only ran at the very end of `DOMContentLoaded` (after 10 async steps), causing a visible flash of the Quran tab and failing completely if any earlier step threw an error. `hashchange` also ignored section hashes (`#tafsir`, `#hifz`, `#maktaba`, etc.).
   - **Fix**:
     - Added a pre-paint `<head>` boot script that snapshots `window.location.hash`, resolves the active section (`#section`, `#quran/S:A`, legacy `#S:A`, or `localStorage.lastActiveSection`), and hides `#quran` before first paint when booting into another tab.
     - Guarded `loadAyah()` so it never overwrites non-Quran hashes or pre-hydration URL state.
     - Upgraded `showSection()` to persist the active tab across **three layers**: `localStorage`, IndexedDB `settings` (`lastActiveSection`), and clean URL hash (`#section` or `#quran/S:A`).
     - Upgraded `hashchange` to support `#section`, `#quran/S:A`, and legacy `#S:A`.
     - Persisted sub-view state across reloads: Quran view mode (`single` / `continuous`) and Hifz selected Surah.

2. **Recitation `type` (`read` vs `listen`) & Goals Progress Alignment**
   - **Root Cause**: `saveRecitationLog()` and `openRecitationModal()` never stored a `type` field on recitation logs, while `handleViewGoalDetails()` filtered by `r.type === mode`, causing `read_quran` / `listen_quran` goals to show 0 progress.
   - **Fix**: Added a Reading/Listening mode selector to both the Recitation Log form (`#rec-type`) and Quick Recitation Modal (`#quickRecitationType`), updated all writers to persist `type`, and updated `calculateGoalProgress()` + `handleViewGoalDetails()` with backwards-compatible legacy fallback (`!r.type` counts as `'read'`).

3. **Multi-Surah Khatam Wird Logging Fix**
   - **Root Cause**: `advanceKhatamWirdBtn` previously truncated the logged recitation at the end of the starting Surah when a daily quota crossed Surah boundaries, and did not refresh the Goals UI.
   - **Fix**: Logs every Surah segment spanned by the daily quota with `type: 'read'` and immediately refreshes Goals and the Reading Streak badge.

4. **Local Timezone Date Consistency (17 UTC Date Bugs Fixed)**
   - **Root Cause**: 17 date calculations used `toISOString().split('T')[0]` (UTC) and `new Date('YYYY-MM-DD')` (UTC midnight), causing off-by-one-day bugs in non-UTC timezones (e.g., PKT UTC+5 between 00:00 and 05:00).
   - **Fix**: Replaced all 17 occurrences with local `getISODateString()` and added `parseLocalISODate()` for `calculateNextReview()`.

5. **Hifz Concurrency Race Condition & XSS Escaping**
   - Removed the dropping guard in `loadHifzForSurah()` in favor of token-based cancellation (`hifzRenderToken`) so fast Surah switching never drops requests.
   - Added `escapeHtml()` and escaped user-entered `goal.title` and `ayahData.notes` before DOM injection.
   - Eliminated double rendering in `openMaktabaHub()`.

6. **Hardened Backup Export / Import (`exportData` / `importData`)**
   - Added JSON schema validation before clearing IndexedDB stores so an invalid file can never wipe user data.
   - Added `transaction.onerror` recovery, refreshed Hifz & Reading Streak after import, and included `_studioMeta` (bookmarks, Khatam state, last position) in backups.

7. **Service Worker (`sw.js` v25) & PWA Registration Alignment**
   - Aligned `CACHE_NAME = 'nur-ul-quran-cache-v25'` across `sw.js`, `pwa-register.js`, and `index.html`.
   - Hardened `sw.js` to skip non-GET requests, never cache failed (`!ok` / non-200) responses, bypass live P2P sync brokers & streaming audio hosts, and preserve the `/data/maktaba/` IndexedDB exclusion.
   - Fixed CSS custom property typo (`--color-bg-secondary-rgb`).

---

## 2. Completed Features & Modules

- **Mushaf Visual Reading Session Auto-Logging**: Completed `visualReadingSession` tracking on page turns and automatic recitation logging when closing the Full-Screen Mushaf Reader after reading ≥3 Ayahs.
- **Global Hifz Spaced Repetition (SRS) Upgrade**: Added a **Global Due Reviews Banner** across all 114 Surahs with a one-tap **Review All Due** queue, plus **4-Button SRS Quality Grading** (`Again (1d)`, `Hard`, `Good`, `Easy`).
- **Audio Sleep Timer & Hifz Repeat Modes**: Added **Repeat 3×**, **Repeat 5×**, and **Sleep Timer** (`5m / 15m / 30m / 60m`) to the Quran Audio Bar.
- **Interactive Digital Tasbih Counter**: Added a tactile **📿 Digital Tasbih** tab inside the Duas Modal with Adhkar presets (33/34/100), haptic vibration feedback, and persisted daily totals.
- **Daily Reading Streak Badge & PWA Install Pill**: Live streak counter (`🔥 Nd`) in the header and native `beforeinstallprompt` install button + online/offline status toasts.

---

## 3. Mobile-First Material 3 / React-Native-Like UI & UX Polish

- Material 3 active pill indicators and spring press feedback in the mobile bottom navigation bar with translucent glassmorphism and safe-area inset handling.
- Bottom-sheet modal presentation on mobile (`<= 640px`) with rounded `24px` top corners, drag-handle indicator, and smooth slide-up motion.
- 16px mobile input floor to prevent iOS Safari auto-zoom on focus.
- Smooth section fade-in transitions and full compatibility across all 3 themes (`Serene Mosque`, `Manuscript`, `Holo Dark`).
