# Nur Al-Quran Studio (Al-Furqan Studio) — Complete Project Context

> **Purpose:** Handover reference for Gemini / AI assistants and developers. This file documents the entire architecture, connected files, datasets, databases, schemas, client-side storage, sync protocol, build pipelines, key logic, and verified caveats of **Al-Furqan Studio (`Al-Furqan-Studio-new`)**.
>
> **Workspace Path:** `C:\phpserver\www\Al-Furqan-Studio-new`  
> **Live Deployment:** `https://yasinullah.github.io/Al-Furqan-Studio/`  
> **License:** MIT (`LICENSE`)  
> **Author:** Yasin Ullah  
> **Version:** Live release `v1.0.40` (`version.json` `1.0.39` + CI release bump `8e7f6c9` on remote `main`), PWA cache `v39`  
> **Snapshot Date:** 2026-12-25 (Git HEAD: `32ab766`)

---

## 1. Executive Summary

**Nur Al-Quran Studio (Al-Furqan Studio)** is an **offline-first, zero-backend, single-file HTML/CSS/JavaScript PWA** (`index.html`, ~1.14 MB, 20,512 lines) for Quranic reading, research, Tafsir authoring, memorization (Hifz), Arabic root analysis, audio recitation comparison, Khatam planning, curated Duas & Adhkar, learning games, and serverless multi-device CRDT synchronization. It also includes the **Maktaba Jibreel Tafsir Hub** (30 tafsirs + 25 translations), **40-language word-by-word packs with transliteration**, **Hisn al-Hasin / Masnoon Adhkar**, an interactive **Digital Tasbih 2.0**, a **Surah Progress & Daily Ayah ribbon**, an **audio seek scrubber**, **recent search chips**, and a **Material 3 tablet/mobile layout** (v39 / `v1.0.40`).

### Two Historical Eras in This Repository
1. **Active Edition (Serverless PWA — Root Directory)**
   - Entry point: `index.html` + `sw.js` + `manifest.json` + `pwa-register.js`
   - Storage: Browser **IndexedDB** (`NurAlQuranStudioDBz`, version **10**, 15 object stores) + `localStorage` (40 keys)
   - Primary corpora: 6 bundled `.AM` files + `info.csv` in root, 40-language word-by-word packs under `data/wbw/`, plus Maktaba Jibreel packs under `data/maktaba/`
   - Native wrappers: Android WebView APK (`builds/android/`) and Windows Portable Electron EXE (`builds/electron/`)
   - **No backend server or database is required** to run the active app (only a local HTTP server so `fetch()`, Service Worker, and IndexedDB work properly instead of `file://`).
2. **Legacy Editions (Archived — `archive/` + `data/databases/` + Live MySQL)**
   - `archive/php-versions/index.php` connects via `mysqli` to local **MySQL** database **`nur_ul_quran_studio_db`** (`localhost`, `root`/`root`, 13 tables).
   - `archive/php-versions/index9new.php` connects via `SQLite3` to **`quran4.db`** (archived under `data/databases/quran4.db`).
   - Multiple earlier PHP/HTML iterations live in `archive/php-versions/` and `archive/html-versions/`.

---

## 2. Repository Structure & File Inventory

```text
Al-Furqan-Studio-new/
├── index.html                        # Complete active single-file SPA (20,512 lines, ~1.14 MB)
├── manifest.json                     # PWA manifest (icons, shortcuts #quran/#tafsir/#hifz/#search)
├── sw.js                             # Service Worker (CACHE_NAME = 'nur-ul-quran-cache-v39')
├── pwa-register.js                   # Registers './sw.js?v39' on window load (reloads once on controllerchange)
├── info.csv                          # Corpus manifest mapping 6 root .AM files
├── data new.AM                       # Primary Arabic + Urdu corpus (6,236 lines, 2.75 MB)
├── dataENG.AM                        # Arabic + English translation (6,236 lines, 2.40 MB)
├── dataBNG.AM                        # Arabic + Bengali translation (6,236 lines, 3.63 MB)
├── dataPS.AM                         # Arabic + Pashto translation (6,236 lines, 2.62 MB)
├── data5 new.AM                      # Word-by-word meanings: id, arabic, ur, en, ps (77,430 lines, 5.08 MB)
├── word2.AM                          # Word position map: word_id, surah, ayah, word_position (77,430 lines, 1.16 MB)
├── word_by_word_full.csv             # Source 40-language word-by-word + transliteration CSV (77,429 rows, 52.37 MB)
├── favicon.png                       # App favicon (63 KB)
├── icon-192.png                      # PWA & Android launcher icon (28 KB)
├── icon-512.png                      # PWA & Electron icon (90 KB)
├── robots.txt                        # Static robots file
├── README.md                         # Bilingual English + Urdu documentation (updated for v1.0.40 / PWA v39)
├── LICENSE                           # MIT license
├── .gitignore                        # Ignores .cache_libs/, android build/assets, electron dist/node_modules/app
├── .github/
│   └── workflows/
│       ├── build.yml                 # CI workflow: builds Android APK & Windows Portable EXE on push to main/master
│       └── publish-datasets.yml      # CI workflow: publishes dataset packages to Kaggle & Google Drive
├── data/                             # 6,925 files, ~612.49 MB total
│   ├── maktaba/                      # 673 files, ~403.85 MB (actively used by index.html)
│   │   ├── quran/
│   │   │   ├── manifest.json         # Source catalog (25 translations + 30 tafsirs) & per-surah chunk map (30 KB)
│   │   │   └── chunks/               # 671 JSON chunk files (001_01.json .. 114_01.json, ~402.94 MB total)
│   │   └── duas/
│   │       └── duas.json             # Masnoon Adhkar (76 entries) + Hisn al-Hasin (256 TOC / 359 pages, 925 KB)
│   ├── wbw/                          # 42 files, 56.54 MB raw (~12.47 MB gz) — 40-language WBW packs
│   │   ├── manifest.json             # Language catalog, BCP 47 tags, dir, raw/gz sizes, defaultLangs
│   │   ├── trlit.json                # 77,429 corpus word transliterations (738 KB raw / 198 KB gz)
│   │   └── <code>.json               # 40 flat JSON arrays indexed by word_id - 1 (lazy-loaded into IDB)
│   ├── tajweed_data/                 # 6,200 HTML files across 114 surah folders (~3.52 MB, Quran.com tajweed scrape)
│   ├── databases/                    # 17 legacy SQLite / DB Browser files (~70.03 MB)
│   ├── datasets/                     # 31 raw/intermediate .AM, .csv, .xlsx, .xml, .js, .txt datasets (~85.08 MB)
│   ├── sql-backups/                  # 2 MySQL SQL dumps (~44.88 MB)
│   └── uploads/                      # 2 legacy upload copies: data2.AM, data5.AM (~5.13 MB)
├── builds/                           # 16 files, ~0.13 MB
│   ├── build-scripts/
│   │   ├── prepare-app.js            # Node script downloading CDN libs & copying assets for APK/Electron
│   │   ├── version.js                # Monotonic versionName / versionCode / buildNumber manager
│   │   ├── stamp-release.js          # Bumps sw.js CACHE_NAME + pwa-register.js and records Android shell hash
│   │   ├── release-notes.js          # Generates the release download table + changelog body
│   │   └── make-social-preview.ps1   # Renders the 1280x640 GitHub social preview image
│   ├── android/                      # Gradle WebView wrapper (com.alfurqan.studio, compileSdk 34, minSdk 21)
│   │   ├── build.gradle, settings.gradle, gradle.properties
│   │   └── app/src/main/java/com/alfurqan/studio/MainActivity.java
│   └── electron/                     # Electron wrapper (app://localhost/index.html, fullscreen portable EXE)
│       ├── main.js, package.json, icon.png
├── tools/                            # 7 files, ~0.07 MB
│   ├── scripts/
│   │   ├── build_maktaba_tafsir_data.py   # Builds data/maktaba/quran/ from external Maktaba Jibreel JSONL
│   │   ├── build_maktaba_duas_data.py     # Builds data/maktaba/duas/duas.json from external Maktaba Jibreel JSONL
│   │   ├── build_wbw_data.py              # Builds data/wbw/ (40 languages + trlit + manifest) from word_by_word_full.csv
│   │   ├── makeitoffline.py               # Scrapes/localizes remote URLs for offline backup
│   │   ├── tajweed_scrap.py               # Scrapes api.quran.com uthmani_tajweed into tajweed_data/
│   │   └── db thing for index.php.php     # Legacy PHP DB helper script
│   └── vosk/                         # @solyarisoftware/voskjs package.json & lock (offline ASR experiment)
├── scripts/                          # Dataset publishing pipeline
│   ├── publish_datasets.py           # Stages Kaggle/Drive dataset packages (core, Maktaba, databases)
│   └── kaggle_manifest.json          # SHA-256 fingerprints for incremental Kaggle publishing
├── docs/                             # 648 files, ~126.25 MB
│   ├── manuals/                      # MAKTABA_TAFSIR_HUB.md, READMEold.md, PDF/DOCX manuals
│   ├── exports/                      # Sample Personal Tafsir exports (.pdf, .docx, .md, LTR & RTL)
│   ├── social-preview.png            # 1280x640 GitHub social preview / Open Graph image (built by make-social-preview.ps1)
│   └── media/                        # quran-images/ (surah/page PNGs), screenshots/ (13), videos/ (demo MP4)
└── archive/                          # 119 files, ~33.03 MB (historical reference only)
    ├── html-versions/                # 55 older HTML builds, exam*.html, app_backup/ (17 files)
    ├── php-versions/                 # 21 older PHP builds (index.php, index9new.php, manage.php, etc.)
    ├── notes/                        # 6 helper text/regex/online-tajweed snippet notes
    └── screenshots/                  # 37 historical screenshots
```

### Recent Git History
- `8e7f6c9` — `chore(release): v1.0.40 [skip ci]` (CI release bump on remote `main`)
- `32ab766` — Fix mobile UI/UX, bottom nav layout, and bump PWA to v39
- `f9f3b9e` — `chore(release): v1.0.38 [skip ci]`
- `579b062` — updates (V35 mobile-first UX module, Surah Progress + Daily Ayah ribbon, audio seek scrubber, recent search chips, Tasbih 2.0, Hifz Review Due refresh, reliability fixes)
- `438a8a2` — Add 40-language word-by-word translations and transliteration packs (`data/wbw/`, `build_wbw_data.py`, `wbw_langs` IDB v10, searchable picker modal, tooltip/image/games integration)
- `e57cda1` — `chore(release): v1.0.34 [skip ci]`
- `3fedda7` — docs: add future plan with dataset research and production roadmap
- `fad4187` — Enhance Tafsir Hub typography, reading controls, reload persistence, sidebar M3 polish, and layout overflow fixes
- `e25c9ec` — Include Maktaba tafsir chunks for GitHub Pages and redesign unified collapsible sidebar & smart bottom nav
- `50a26a1` — Add du'a for acceptance (2:127) to README
- `9573b5a` — Compact desktop sidebar spacing (v23)
- `fdec6eb` — Add app fullscreen toggle button to topbar (v22)
- `f3005f9` — Fix Qari Studio, Hifz banner, Khatam planner, progress bars, and form layouts (v21)
- `cc5fb2b` — Fix Exam srcdoc syntax error, enable desktop fullscreen dialogs, bump PWA (v20)
- `673283a` — Optimize mobile scaling/performance (v19) & update README screenshots
- `866d575` — Fix Android PWA/WebView safe-area cutout handling (v18)
- `2244ba5` — Upgrade tablet/mobile UI/UX to native app style (v17)

---

## 3. Architecture of `index.html` (Active App)

### File Layout (20,512 lines)
| Line Range | Contents |
| :--- | :--- |
| `1–125` | `<head>`: viewport/iOS detection, pre-paint `localStorage` bootstrap (sidebar collapse + font/line-height CSS vars), SEO/OG/Twitter/JSON-LD metadata (now pointing to `docs/media/social-preview.png`), CDN `<script>` libs, Google Fonts |
| `126–6918` | Complete CSS (~6,800 lines): Serene Mosque (default light), Manuscript (`body.theme-manuscript`), Holo Dark (`body.theme-holo`), desktop/tablet (`641–1024px`) / phone (`≤640px`) / compact (`≤380px`) Material 3 layouts, bottom nav & bottom-sheet modals, V35 additions (progress strip, audio seek, search chips, Tasbih ring, back-to-top, Hifz cards), slim scrollbars |
| `6921–8424` | Complete HTML markup: sidebar (`#appSidebar`), topbar, quick workflow bar (`#uxQuickWorkflowBar`), 11 `<section>` views, audio bars (+ seek row `#mainAudioSeekRow`), Surah Progress ribbon (`#surahProgressStrip`), search history chips (`#searchHistoryChipsRow`), fullscreen Mushaf reader, command palette, Back-to-Top (`#mobileBackToTopBtn`), all modals (incl. Tasbih 2.0 tab) |
| `8425–20512` | Single inline `<script>` block (~12,000 lines; 280+ named functions + `MultiTierSyncEngine` + `initV35MobileAndUxUpgrades()` + embedded Exam Studio `srcdoc` HTML/JS) |

### Embedded Exam Studio (`srcdoc`)
At line `16744` (`launchExamSystemInIframe()`), the app launches a self-contained HTML/CSS/JS exam inside an `<iframe>` using `srcdoc` (`#setupView`, `#examView`, `#resultView`), with timed questions (5/8/12) in English, Urdu, Pashto, or Bengali, live scoring, candidate name persistence (`examCandidateName`), and printable certificate view.

### UI Themes
- Default (Light): **Serene Mosque** (`:root` variables, `#0d9488` teal accent)
- Warm: **Manuscript** (`body.theme-manuscript`)
- Dark: **Holo Dark** (`body.theme-holo`)
- Stored in IndexedDB `settings` store under key `'theme'`.

### External Libraries Loaded in `index.html`
**Eagerly loaded via CDN (`<head>` L112–L120):**
- `vis-network@latest` (Theme Graph & Root Node Graph)
- `diff_match_patch@20121119` (Recitation Practice speech diff evaluation)
- `html2pdf.js@0.10.1` (PDF exports for Tafsir & Theme Synthesis)
- `gun@0.2020.1240` (Tier 1 WAN CRDT relay sync)
- `mqtt@5.3.5` (Tier 1 WAN MQTT-over-WebSockets sync)
- `peerjs@1.5.2` (Tier 2 WebRTC DataChannel P2P sync)
- `qrcodejs@1.0.0` (Pairing QR generation)
- `html5-qrcode@2.3.8` (Pairing QR camera scanner)

**Lazy-loaded on demand:**
- `docx@9.5.0` (L10431) — Export Personal Tafsir to `.docx`
- `html2canvas@1.4.1` (L12147) — Generate shareable Ayah images (`#ayahImageModal`)
- `jszip@3.10.1` (L14648) — Export offline app bundle as `.zip`

**Fonts:**
- Google Fonts: `Inter`, `Roboto`, `Merriweather`, plus Arabic/Urdu/Bengali families
- `db.onlinewebfonts.com` (`f0034555c887b9dbfb67c6fd228d8f33.{woff2,woff,ttf}`) — mirrored locally in `archive/html-versions/app_backup/` and copied by `prepare-app.js` for native builds.

### PWA & Service Worker
- `manifest.json`: `start_url: "./index.html"`, `display: "standalone"`, `theme_color: "#0d9488"`, 4 shortcuts (`#quran`, `#tafsir`, `#hifz`, `#search`).
- `sw.js`:
  - `CACHE_NAME = 'nur-ul-quran-cache-v39'`
  - Precaches: `./`, `./index.html`, `./favicon.png`, `./icon-192.png`, `./icon-512.png`, `./manifest.json`, `./info.csv`, `./pwa-register.js`
  - **Crucial bypass rule:** Any request whose URL path contains `/data/maktaba/` or `/data/wbw/` is **skipped** by the Service Worker so Maktaba chunks and WBW language packs are NOT double-stored (they are cached in IndexedDB `mj_quran` / `mj_duas` / `wbw_langs`).
  - Only `GET` requests on `http:`/`https:` are handled; live sync brokers and streaming audio hosts (`broker.emqx.io`, `test.mosquitto.org`, `gun-manhattan.herokuapp.com`, `peerjs.com`, `0.peerjs.com`, `everyayah.com`, `cdn.islamic.network`) are bypassed via `BYPASS_HOSTS`.
  - Navigation requests use network-first with `./index.html` offline fallback (and refresh the cached shell); other HTTP requests use cache-first + dynamic cache put, caching only `ok` / status 200 `basic` or `cors` responses.
  - `pwa-register.js` registers `./sw.js?v39`, calls `reg.update()`, and reloads once on `controllerchange` only when a service worker was already controlling the page (no reload loop on first install).

---

## 4. Application Modules, Views & Navigation

### 11 Primary `<section>` Views (`VALID_APP_SECTIONS`)
Sidebar groups: *Study & Read*, *Practice & Track*, *Tools & Sync*.

| Section ID | Nav Title | Purpose & Key Features |
| :--- | :--- | :--- |
| `quran` | Quran Viewer | Single-ayah & continuous-surah modes, 4 bundled `.AM` translations + parallel 4-translation mode + 25 Maktaba translations selectable, Latin transliteration, client-side Tajweed colors + legend/guide, **40-language word-by-word inspector & tooltip** (with corpus transliteration, searchable `#wbwLanguagesModal` picker, per-pack offline caching, RTL/LTR handling & Find Root), **Surah Progress & Daily Ayah ribbon (`#surahProgressStrip`)**, **audio seek scrubber + time labels**, **touch swipe prev/next Ayah**, 20 quick bookmarks strip, persistent audio bar + mobile mini bar, fullscreen 604-page Mushaf reader |
| `maktaba` | Tafsir Hub | Parallel viewer for **30 classical/modern tafsirs + 25 translations** across 6,348 ayah records (`data/maktaba/quran/`). Single-source mode, Compare mode, All-Tafsirs expanded mode, surah-wide full-text search with highlights, language filter bar, pinned sources, tafsir bookmarks, reading history, quote-to-personal-tafsir, print/share/copy, `⬇ Save Surah` offline caching, font size / line height / focused width controls |
| `tafsir` | Personal Tafsir | Verse-by-verse notes with debounced auto-save, annotation tag chips (`#Tadabbur`, `#Fiqh`, `#Dua`, `#Grammar`, `#ActionItem`), Arabic quote prepend, searchable notebook + tag filter bar, export to `.docx` / `.md` / PDF |
| `themes` | Thematic Linker | Hierarchical parent/child themes, duplicate guards, inline edit, linked-verse counts, 40 curated starter themes (`staticQuranicThemes`), interactive `vis.js` Theme Graph (`#theme-graph-view`), printable/PDF Theme Synthesis modal |
| `roots` | Root Word Analyzer | Flexible Arabic root search (handles separators/diacritics), highlighted corpus matches, pagination, saved root notes, 18-root curated lexicon, interactive `vis.js` Root Node Graph with occurrence popup & verse jump |
| `search` | Advanced Search | 7-scope search across diacritic-normalized Arabic, translations, Tafsir, Themes, Roots, Recitation notes, Hifz notes; highlighted snippets, batched pagination, action links, **Enter-to-search**, and **recent search history chips** (8 terms in `nurQuranSearchHistoryV1` with Clear) |
| `hifz` | Memorization Hub | SRS tracking (`not-started`, `in-progress`, `memorized`), `nextReviewDate`, **Global Due Reviews Banner**, Review Due queue (refreshes in place after grading, shows an all-caught-up state), active recall modes (Full Text, First/Last Word Cue, Blindfold tap-to-reveal), bulk mark/reset per Surah |
| `recitation` | Recitation Log | Side-by-side Qari comparison (`Qari A` vs `Qari B`), one-click prefill into recitation logs, monthly & daily chart sections, direct jump links |
| `goals` | My Goals | Interactive Khatam-ul-Quran planner (`3–365 days`, daily quota & Wird auto-advance) + **11 goal types**: `read_surah`, `listen_surah`, `read_quran`, `listen_quran`, `read_ayahs_daily`, `listen_ayahs_daily`, `memorize_surah`, `tafsir_juz`, `link_theme`, `recurring_surah_daily`, `recurring_surah_weekly` |
| `reporting` | Reporting | Summary KPI cards, Hifz breakdown chart, Monthly & 7-day Daily activity bar charts, filters (type, Surah, quick period, timezone-safe date range, keyword), fullscreen report view |
| `data` | Data Management | Offline `.AM` corpus importer/status pill, **40-language Word-by-Word pack stats & manager (`#wbwStatsBadge`, `#manageWbwLangsBtn`)**, Maktaba Jibreel cache stats & clear button, full JSON Backup/Restore (overwrite or relational-safe Smart Merge), mobile display safe-area override (`Auto`/`+36px`/`+44px`/`0px`), app bundle export (zipped/unzipped) |

### Mobile-First UX, Progress & Utility Upgrades (`initV35MobileAndUxUpgrades`, L20283)
- **Material 3 adaptive layouts**: tablet (`641–1024px`), phone (`≤640px`), and compact phone (`≤380px`) rules; glass bottom nav; bottom-sheet modals with drag handle for all modals except Command Palette; scrollable modal bodies; responsive Reporting/Data/Themes grids; 8-column Ayah action grid; larger Arabic font clamp (`3.4rem` viewer / `4.2rem` Mushaf reader); `:focus-visible` outlines; 16 px mobile input floor.
- **Surah Progress ribbon (`#surahProgressStrip`)**: Meccan/Medinan pill (`MADINAH_SURAHS` set), Ayah `n / total` pill, Juz pill (`getJuzForPosition`), `role="progressbar"` percentage bar, and `✨ Daily Ayah` button. Live-updates via a `MutationObserver` on `#uxActiveAyahBadge`.
- **Daily Ayah (`#jumpDailyAyahBtn`)**: date-seeded selection from a 40-Ayah `DAILY_AYAH_POOL` (`year*372 + month*31 + date` modulo pool length).
- **Audio seek row (`#mainAudioSeekRange` / `#mainAudioTimeLabel`)**: draggable scrubber, elapsed/total time, Buffering and Playing status messages, reset on Stop.
- **Recent search chips (`#searchHistoryChipsRow`)**: `nurQuranSearchHistoryV1` localStorage key, up to 8 terms, one-click re-run, Clear button; Enter-to-search and Enter-to-analyze on `#root-input`.
- **Touch gestures & navigation**: swipe left/right on `#quran-display` in Single-Ayah mode (threshold 68 px, <550 ms, vertical guard, selection guard, 8 ms haptic); floating `#mobileBackToTopBtn` after 420 px scroll (hidden when sidebar/word sheet/fullscreen reader is open).
- **Tasbih 2.0**: animated SVG progress ring (`#tasbihRingFg`, circumference `2π×82`), WebAudio bead click + completion chime, `🔔 Sound` toggle, custom dhikr phrase, custom target `1–10000`, persisted in `tasbihStateV1`.
- **Reliability fixes**: global Hifz due queue reloads in place after SRS grading (`hifzGlobalDueMode`, `loadGlobalDueHifzQueue(silentRefresh)`); escaped peer data in the sync peer list; unified `showConfirmModal`; single import/merge file-input handler; QR scanner stopped safely when Connect & Sync modal closes; Word Inspector `focusin` auto-open disabled at `≤1024px`.

### Key Modals & Overlays
- `#fullScreenReaderOverlay` — 604-page Taj Company Mushaf reader (Paged vs Continuous Scroll, 6 Arabic fonts, configurable lines/page, Tajweed, transliteration, audio source Arabic/EN/UR, auto-scroll, Surah/Juz/Theme index, spot bookmark)
- `#quranicDuasModal` — Unified Duas modal (`Quranic Duas (81)` [42 Rabbana + 39 Prophetic/essential] · `Masnoon Adhkar (76)` · `Hisn al-Hasin (256 chapters / 359 pages)`) plus the **📿 Digital Tasbih 2.0** tab (progress ring, presets 33/34/100, sound toggle, custom phrase/target, daily total) and an horizontally scrollable tab bar on phones
- `#quranGameModal` — **7 offline games**: Word Whiz (`Lughat-ul-Nur`), Ayah Jumble (`Nazm-ul-Ayah`), Flashcard & Memory Match, Ayah Typing Challenge (WPM, strict/base modes), Recitation Practice (mic + diff-match-patch), Verse Jigsaw (`Takmil al-Ayah`, Easy/Med/Hard), Ayah-Translation Match, plus **Exam & Certification Studio** iframe
- `#connectSyncModal` — Multi-tier CRDT sync hub, room code, QR render/scan, BLE/Serial pairing, Base64 Sync Code copy/paste, activity log
- `#commandPalette` — Quick jump & action palette (`Ctrl+K`)
- `#tafsirQuickModal`, `#themeQuickModal`, `#recitationQuickModal`, `#hifzQuickModal` — In-context editors from any ayah
- `#themeSynthesisModal`, `#themeAyahsModal`, `#rootOccurrencesModal`, `#goalDetailsModal`, `#ayahImageModal`, `#wbwLanguagesModal`, `#uxShortcutsModal`, `#appDialogModal`

### Keyboard Shortcuts
`Ctrl+K` (Command Palette) · `Alt+S` (Sync Hub) · `Alt+N` (Quick Tafsir Note) · `Alt+H` (Cycle Hifz Status) · `Alt+Left/Right` (Prev/Next Ayah) · `Alt+P` (Play/Pause Audio) · `Esc` (Close modal / exit fullscreen reader) · `Enter` in Search (run search + save history) · `Enter` in Root Word Analyzer (analyze root). Touch: swipe left/right on the verse in Single-Ayah mode for Next/Previous Ayah.

### Major JS Module Line Map (`index.html`, approx. current lines)
| Lines | Module |
| :--- | :--- |
| `8425–8570` | Storage helpers (`safeGetStorage`, `safeSetStorage`), toast & custom dialogs |
| `8565–8900` | Constants (`DB_NAME = 'NurAlQuranStudioDBz'`, `DB_VERSION = 10`, `STORE_*` incl. `wbw_langs`), `juzBoundariesData`, `staticQuranicThemes` (40), `surahNames`, `surahAyahCounts` (6,236), `openDB()` v10 schema creation & `getObjectStore()` |
| `8900–9380` | CRDT metadata helpers (`computeRecordUUID`, `enrichRecordWithCRDT`, tombstones, monotonic clock) & seed data |
| `9380–9845` | **40-Language Word-by-Word engine** (`initWbwEngine` L9604, `ensureWbwPack`, `getWbwWordMeaningSync`, `getWbwTranslitSync`, `wbwSelectedLangs`, pack download/clear, stats badge) |
| `9846–10290` | Loading overlay, translation config, `info.csv` loader, chunked `.AM` corpus importer, `normalizeArabicForSearch` (L10059), `alignWordsToMetadata` (L10136) |
| `10291–10744` | Single & Continuous Quran renderers (`renderSingleAyahView` L10291), Tajweed-colored word inspector/tooltips, bookmark strip (`renderBookmarksStrip`) |
| `10745–12306` | `VALID_APP_SECTIONS` (L10745), **Maktaba Jibreel Tafsir Hub** (`openMaktabaHub` L11500, LRU cache, IDB caching, bookmarks, history, search, offline download), Duas/Hisn renderer |
| `12307–12448` | Smart navigation (`showSection` L12307, desktop collapsible sidebar, mobile bottom nav) |
| `12449–13149` | Personal Tafsir CRUD (`saveTafsir` L12449) + `.docx` / `.md` / PDF export |
| `13150–13974` | Root Word Analyzer (`analyzeRoot` L13150), Thematic Linker, `vis.js` Theme/Root graphs, Hifz SRS (`calculateNextReview` L13713), Recitation Log |
| `13975–14675` | 7-Scope Search Engine (`performSearch` L13975), `exportData`/`importData` (backup schema validation + `_studioMeta`), quick modals, `html2canvas` Ayah image generator, Goal engine |
| `14676–15060` | Reporting dashboard (`renderReportingDashboard` L14838) & bar charts |
| `15061–16743` | Tajweed regex engine (`applyClientSideTajweedColors` L15061), 604-page Mushaf reader, Qari audio player + mini bar + seek scrubber |
| `16744–17628` | 7 Quranic Games + Exam Studio (`launchExamSystemInIframe` L16744), `renderQuranicDuasModal` (L17331), `getAbsoluteAyahIndex` (L17411), JSZip bundle export, `mergeDataFromFile` Smart Merge (L17472) |
| `17629–18459` | `MultiTierSyncEngine` (L17629: Gun.js / MQTT / PeerJS / BroadcastChannel / BLE / Serial / Offline Queue), Command Palette, `syncPlatformSafeAreas` (L18387) |
| `18460–20282` | `setupEventListeners` (L18460), quick workflow bar, theme loader, WBW UI listeners, import/merge handlers, Tasbih 2.0 (`tasbihTapOrbBtn` wiring around L20011) |
| `20283–20512` | `initV35MobileAndUxUpgrades()` (L20283: Surah Progress strip, Daily Ayah, audio seek, search history chips, swipe navigation, QR stop guard, back-to-top) + final service-worker registration (`./sw.js?v39`) |


---

## 5. Client-Side Storage Architecture (Active App)

### IndexedDB
- **Database Name:** `NurAlQuranStudioDBz` *(note the trailing `z`)*
- **Version:** `10`
- **Object Stores (15 total):**

| Store Constant / Name | KeyPath | AutoIncrement | Indexes | Purpose |
| :--- | :--- | :---: | :--- | :--- |
| `STORE_QURAN` (`quran`) | `['surah', 'ayah']` | No | — | Ayah Arabic text & translations (`urdu`, `english`, `Bangali`, `pashto`) |
| `STORE_TAFSIR` (`tafsir`) | `['surah', 'ayah']` | No | — | User's personal Tafsir notes *(CRDT synced)* |
| `STORE_THEMES` (`themes`) | `'id'` | Yes | — | Custom themes & parent/child hierarchy (`parentId`) *(CRDT synced)* |
| `STORE_THEME_AYAHS` (`theme_ayahs`) | `'id'` | Yes | `themeId`, `surahAyah` (`['surah','ayah']`) | Many-to-many links between themes and ayahs *(CRDT synced)* |
| `STORE_ROOTS` (`roots`) | `'id'` | Yes | — | Saved Arabic roots & notes *(CRDT synced)* |
| `STORE_ROOT_AYAHS` (`root_ayahs`) | `'id'` | Yes | `rootId`, `surahAyah`, `word` | Linked occurrences of saved roots *(CRDT synced)* |
| `STORE_RECITATIONS` (`recitations`) | `'id'` | Yes | `surah`, `date` | Recitation & Qari comparison logs *(CRDT synced)* |
| `STORE_HIFZ` (`hifz`) | `['surah', 'ayah']` | No | `status`, `nextReviewDate` | Memorization status, SRS dates, notes *(CRDT synced)* |
| `STORE_SETTINGS` (`settings`) | `'name'` | No | — | App settings (`'theme'`, `'bookmarks_list'`) |
| `STORE_WORD_TRANSLATIONS` (`word_translations`) | `'word_id'` | No | — | Trilingual word meanings from `data5 new.AM` |
| `STORE_WORD_METADATA` (`word_metadata`) | `'word_id'` | No | `location_idx` (unique: `['surah','ayah','word_position']`) | Word position map from `word2.AM` |
| `'goals'` *(literal name)* | `'id'` | Yes | `type`, `isComplete` | User study & Khatam goals *(CRDT synced)* |
| `STORE_MJ_QURAN` (`mj_quran`) | `'id'` | No | `surah` (`'s'`) | Cached Maktaba Jibreel tafsir/translation JSON chunks (e.g., `'001_01'`) |
| `STORE_MJ_DUAS` (`mj_duas`) | `'id'` | No | — | Cached `duas.json` collections (`adhkar` & `hisn`) |
| `STORE_WBW_LANGS` (`wbw_langs`) | `'code'` | No | — | Cached columnar 40-language word-by-word arrays + `trlit` (`{ code, data[77429], version, bytes, updatedAt }`) |

> Note: Both `exportData()`/`importData()` and `MultiTierSyncEngine` operate on the **8 user stores**: `tafsir`, `themes`, `theme_ayahs`, `roots`, `root_ayahs`, `recitations`, `hifz`, `goals`.

### `localStorage` Keys (41 total)
- **Viewer / Layout / Theme / Prefs:** `lastActiveSection`, `lastViewedPosition`, `selectedTranslation`, `viewerTogglePrefs`, `viewerCustomFontSizeRem`, `sidebarCollapsedDesktop`, `safeAreaTopOverride`, `pashtoNoticeShown`, `lastUpdateCheck`
- **Word-by-Word 40-Language Packs:** `wbwSelectedLangs`, `wbwManifestCache`
- **Mushaf Fullscreen Reader:** `fsReaderSettingsEnhanced`, `fsReaderLastPosEnhanced`
- **Tafsir & Duas:** `tafsirNotebookTagFilter`, `tafsirNotesFontSizeRem`, `duasCategoryFilter`, `duasSearchInput`
- **Maktaba Jibreel Hub:** `mjLastPosition`, `mjSelectedSource`, `mjShowAll`, `mjSearchScope`, `mjLangFilter`, `mjCompareMode`, `mjCompareSource`, `mjTafsirFontSizeRem`, `mjTafsirLineHeight`, `mjReadingWidth`, `mjDuaFontSizeRem`, `mjPinnedSources`, `mjTafsirBookmarks`, `mjReadingHistory`, `mjDuasTab`, `mjDuasSection`, `mjHisnChapter`
- **Khatam & Exam:** `khatamPlannerState`, `examCandidateName`
- **Search & Content UX (v39):** `nurQuranSearchHistoryV1` (up to 8 recent search terms), `tasbihStateV1` (Digital Tasbih count/target/phrase/sound/daily total)
- **CRDT Sync Engine:** `nur_sync_device_id`, `nur_sync_room_code`, `nur_crdt_tombstones`, `nur_crdt_offline_queue`

---

## 6. Multi-Tier Zero-Backend CRDT Sync Engine (`MultiTierSyncEngine`)

Defined at `index.html` L15280–L15960.

### Synced Stores (`CRDT_SYNCED_STORES`)
`tafsir`, `themes`, `theme_ayahs`, `roots`, `root_ayahs`, `recitations`, `hifz`, `goals`

### Three Sync Tiers
1. **Tier 1 — Internet / WAN**
   - **Gun.js relays:** `https://gun-manhattan.herokuapp.com/gun`, `https://peer.wallie.io/gun`
   - **MQTT over WebSockets:** `wss://broker.emqx.io:8084/mqtt`, `wss://broker.hivemq.com:8884/mqtt`, `wss://test.mosquitto.org:8081/mqtt`
2. **Tier 2 — Direct P2P / LAN**
   - **WebRTC DataChannels** via PeerJS (`peerjs@1.5.2`)
   - **Same-origin tab sync** via `BroadcastChannel('nur_quran_lan_sync_v1')`
3. **Tier 3 — Offline Proximity & Portable Codes**
   - **Web Bluetooth (BLE)** (`navigator.bluetooth`) & **Web Serial** (`navigator.serial`)
   - **Offline CRDT Delta Queue** persisted in `nur_crdt_offline_queue`
   - **QR Code Pairing** & **Base64 Sync Code** export/import

### Conflict Resolution Metadata
Every record in a synced store is enriched by `enrichRecordWithCRDT(storeName, data, isDelete)`:
- `uuid` — deterministic key via `computeRecordUUID()`:
  - `tafsir`/`hifz`: `${store}:${surah}:${ayah}`
  - `themes`: `themes:${name.trim().toLowerCase()}`
  - `theme_ayahs`: `theme_ayahs:${themeId}:${surah}:${ayah}`
  - `roots`: `roots:${root.trim()}`
  - `root_ayahs`: `root_ayahs:${rootId}:${surah}:${ayah}:${word}`
  - fallback: `${store}:${id}` or random UUID
- `updatedAt` — monotonic millisecond timestamp (`getNextMonotonicTimestamp()`)
- `version` — incremented integer version
- `deviceId` — generated as `DEV-XXXXX` (`nur_sync_device_id`)
- `_fieldTimestamps` — per-field LWW timestamps
- `_tombstones` — soft-delete ledger (`nur_crdt_tombstones`) preventing deleted records from resurrecting when older snapshots arrive.
- Default room code template: `BANNU-XXXX` (`encryptionSalt: 'NUR-QURAN-CRDT-V1'`).

---

## 7. Connected Datasets & Exact Formats

### 7.1 Active Root Corpus Manifest (`info.csv` + 6 `.AM` Files)
`info.csv`:
```csv
file_type,key,version,url,label,lang_code,direction
quran_translation,english,1.1,dataENG.AM,English,en,ltr
quran_translation,urdu,1,data new.AM,Urdu,ur,rtl
quran_translation,Bangali,1.1,dataBNG.AM,Bangali,bn,ltr
quran_translation,pashto,1.2,dataPS.AM,Pashto,ps,rtl
word_translation,word_trans_main,2,data5 new.AM,Word Meanings,n/a,n/a
word_metadata,word_meta_main,1,word2.AM,Word Positions,n/a,n/a
```

**Translation `.AM` Format (`data new.AM`, `dataENG.AM`, `dataBNG.AM`, `dataPS.AM`)** — 6,236 lines each (1 ayah per line):
```text
بِسْمِ اللَّهِ الرَّحْمَنِ الرَّحِيمِ ترجمہ: شروع اللہ کے نام سے جو بڑا مہربان نہایت رحم والا ہے<br/>س 001 آ 001
```
Delimiter between Arabic and translation: ` ترجمہ: `. Trailing reference tag: `<br/>س XXX آ YYY`.

**Word Translations CSV (`data5 new.AM`)** — 77,430 lines (header + 77,429 word rows):
```csv
word_id,quran_text,ur_meaning,en_meaning,pashto_text
1,بسم,ساتھ نام,In (the) name,نوم سره
```

**Word Position Metadata CSV (`word2.AM`)** — 77,430 lines (header + 77,429 word rows):
```csv
word_id,surah,ayah,word_position
1,1,1,0
```
(`word_position` is **0-indexed** per ayah.)

### 7.2 Maktaba Jibreel Quran Pack (`data/maktaba/quran/`)
Generated by `tools/scripts/build_maktaba_tafsir_data.py` from external sibling repo `Maktaba Jibreel` (`quran_dataset/quran_parallel.jsonl`).
- **`manifest.json`** (30,063 bytes):
  - `generatedAt`: `2026-12-22T09:52:58Z`
  - `ayahRecords`: **6,348** (`6,236` ayahs + `112` basmala `ay["0"]` records for all surahs except Surah 1 & 9)
  - `maxChunkChars`: `450000`
  - `defaultTranslation`: `"t2990"` (Fateh Muhammad Jalandhari, Urdu)
  - `defaultTafsir`: `"f3023"` (Tafsir Ibn Kathir, Urdu)
  - `sources`: **55 sources** (`25` translations prefixed `t*`, `30` tafsirs prefixed `f*`)
  - `surahs`: map `"1"`..`"114"` → array of `[fromAyah, toAyah, chunkId]`
- **`chunks/`** — **671 JSON files** (`001_01.json` .. `114_01.json`), **~402.94 MB** total. Chunk schema:
  ```json
  {
    "s": 1,
    "id": "001_01",
    "from": 1,
    "to": 1,
    "ay": {
      "1": {
        "t": { "t2990": "..." },
        "f": { "f3023": "..." }
      }
    }
  }
  ```

**All 25 Translations (`t*`):**
| ID | Label | Lang | Book ID |
| :--- | :--- | :---: | :---: |
| `t2990` | Fateh Muhammad Jalandhari | `ur` | 2990 |
| `t2992` | Ahmed Ali Lahori | `ur` | 2992 |
| `t3019` | Nazr Ahmed (Literal) | `ur` | 3019 |
| `t2996` | Shah Abdul Qadir | `ur` | 2996 |
| `t2757` | Sindhi Tarjuma *(tagged `ur` in manifest)* | `ur` | 2757 |
| `t2993` | Muhammad Ali | `en` | 2993 |
| `t3000` | Pickthall | `en` | 3000 |
| `t2998` | Abdul Majid Daryabadi | `en` | 2998 |
| `t3025` | Taqi Usmani (EN) | `en` | 3025 |
| `t3022` | Ma'arif al-Quran (EN) | `en` | 3022 |
| `t3021` | Ma'arif al-Quran Tarjuma | `ur` | 3021 |
| `t3030` | Tafsir Uthmani Tarjuma | `ur` | 3030 |
| `t3031` | Bayan al-Quran Tarjuma | `ur` | 3031 |
| `t3037` | Dar Manthur Tarjuma | `ur` | 3037 |
| `t3039` | Anwar al-Bayan Tarjuma | `ur` | 3039 |
| `t3047` | Majidi Tarjuma | `ur` | 3047 |
| `t3048` | Asan Quran Tarjuma | `ur` | 3048 |
| `t3049` | Haqqani Tarjuma | `ur` | 3049 |
| `t3052` | Quran Grammar (Anwar al-Bayan) | `ur` | 3052 |
| `t3072` | Jawahir al-Quran Tarjuma | `ur` | 3072 |
| `t4166` | Dhakhirat al-Jinan Tarjuma | `ur` | 4166 |
| `t4170` | Ma'alim al-Irfan Tarjuma | `ur` | 4170 |
| `t4174` | Fawaid al-Quran Tarjuma | `ur` | 4174 |
| `t4175` | Siraj al-Bayan Tarjuma | `ur` | 4175 |
| `t4179` | Asrar al-Tanzil Tarjuma | `ur` | 4179 |

**All 30 Tafsirs (`f*`):**
`f3023` Ibn Kathir · `f3021` Ma'arif al-Quran (Mufti Shafi) · `f3048` Asan Quran (Taqi Usmani) · `f3031` Bayan al-Quran (Thanwi) · `f3030` Tafsir Uthmani · `f3024` Mazhari · `f3067` Qurtubi · `f4177` Baghawi · `f3037` Dar Manthur · `f3049` Haqqani · `f3050` Ma'arif al-Quran (Idris Kandhlawi) · `f3047` Majidi · `f3039` Anwar al-Bayan · `f4166` Dhakhirat al-Jinan · `f4170` Ma'alim al-Irfan · `f3066` Madarik al-Tanzil · `f3065` Jalalayn · `f3051` Ibn Abbas · `f4167` Ahkam al-Quran (Jassas) · `f4169` Mufradat al-Quran (Raghib, largest at ~41.8M chars) · `f4171` Tafsir Mahmud · `f4172` Mukhtasar Atiq · `f4174` Fawaid al-Quran · `f4175` Siraj al-Bayan · `f4176` Tafsirat Ahmadiyya · `f4168` Nukat al-Quran · `f3063` Ashraf al-Tafasir · `f3072` Jawahir al-Quran · `f3022` Ma'arif al-Quran (**EN**) · `f4179` Asrar al-Tanzil.

### 7.2b Maktaba Extension Pack (data/maktaba/quran_ext/)
Built by `tools/scripts/build_maktaba_ext_data.py` from `quran_mufti_taqi_usmani_multilingual_all_csvs/00_MASTER_...csv`: 27 extra sources (15 translations `tx_*`, 12 tafsirs `fx_*`), ~65 MB, 671 chunks reusing the base chunk ids. `loadMjManifest` merges `quran_ext/manifest.json` sources into the base manifest (totals: 42 tafsirs + 40 translations); `mjGetChunk` merges each ext chunk into its base chunk and caches it in `mj_quran` as `x<chunkId>`. Ext sources carry an explicit `dir` and `ext: true`. Re-run the script after any base pack rebuild.

### 7.3 Maktaba Jibreel Duas Pack (`data/maktaba/duas/duas.json`)
Generated by `tools/scripts/build_maktaba_duas_data.py` (~925 KB, single JSON file, cached in IDB `mj_duas`):
- Top-level keys: `generatedAt`, `source`, `collections`
- Collection 1: `id: "adhkar"`, `kind: "entries"`, `bookId: 5199` (*Masnoon Adhkar — Morning & Evening*), **76 entries** across 3 sections (`صبح کےمسنون اذکار`, `سورۃ البقرۃ کی دس آیات`, `شام کےمسنون اذکار`). Entry keys: `n`, `section`, `title`, `ar`, `ur`, `virtue`, `repeat`, `page`.
- Collection 2: `id: "hisn"`, `kind: "book"`, `bookId: 3959` (*حصن حصین / Hisn al-Hasin*), **256 TOC chapters** (`{h, p}`), **359 pages** (`{p, t}`). Uses safe inline markers `[[AR]]...[[/AR]]` and `[[H]]...[[/H]]` converted after HTML escaping.

### 7.4 Scraped Tajweed HTML (`data/tajweed_data/`)
- 114 surah folders containing **6,200 `.html` files** (`{surah}/{ayah}.html`), scraped via `tools/scripts/tajweed_scrap.py` from `https://api.quran.com/api/v4/quran/verses/uthmani_tajweed`.
- Example (`1/1.html`): `<tajweed class=ham_wasl>ٱ</tajweed>للَّهِ ... <span class=end>١</span>`.
- **Not currently fetched by active `index.html`** (which uses regex-based `applyClientSideTajweedColors()` client-side).

### 7.5 Auxiliary / Raw Datasets (`data/datasets/` — 31 files, ~85 MB)
| Category | Files | Format Notes |
| :--- | :--- | :--- |
| Quran Text / `.AM` Variants | `data.AM`, `data2.AM`, `data3.AM`, `data4.AM`, `data new2.AM`, `data5.AM`, `data6.AM`, `Copy (2) of data5 new.AM`, `Copy of data5 new.AM`, `dataPS pashto word by word...AM`, `word.AM` | Intermediate/older `.AM` snapshots (`word.AM` is JSON keyed by `"word_id"` → `{surah, ayah, ...}`) |
| CSV / XLSX Exports | `data new2.csv`, `data4.csv`, `Copy of data4.csv`, `data4.xlsx`, `data5.csv`, `data5 for index9new.csv`, `data5 new.csv`, `data5 newa.csv`, `data7.csv`, `dataps.csv`, `dataps.xlsx`, `holy_quran_dataset.csv`, `holy_quran_dataset.xlsx`, `quran_words.csv`, `word2.csv` | Tabular conversions used during PHP/SQLite/MySQL imports & cleaning |
| Tanzil Metadata & Translations | `quran-data.xml`, `quran-data.js`, `ur.kanzuliman.txt` (`surah|ayah|text`), `ur.qadri.txt` (`surah|ayah|text`) | Standard Tanzil metadata & Kanzul Iman / Tahir-ul-Qadri Urdu translations |
| Linguistic Morphology | `quranic-corpus-morphology-0.4.txt` (6.02 MB) | Quranic Arabic Corpus v0.4 morphology file |

### 7.6 40-Language Word-by-Word Packs (`data/wbw/`)
Generated by `tools/scripts/build_wbw_data.py` from root source CSV **`word_by_word_full.csv`** (52.37 MB, 77,429 rows × 46 columns, RFC-4180 parsed to preserve embedded commas and quotes such as `ru_meaning` and `bn_meaning`):
- Verified **0 diffs** against `word2.AM` (`word_id`, `surah`, `ayah`, `word_position`, contiguous `1..77429`) and `data5 new.AM` (`quran_text`, `ur_meaning`, `en_meaning`, `pashto_text`).
- **42 files total** (**56.54 MB raw / ~12.47 MB gzipped**, largest single file ~2.80 MB):
  - `manifest.json` — `version`, `generatedAt`, `wordCount` (`77429`), `defaultLangs` (`["en","ur","ps"]`), `translit`, `totalBytes`, `totalGzBytes`, and 40 language descriptors (`code`, `lang`, `label`, `nativeLabel`, `dir`, `file`, `bytes`, `gzBytes`, `default`, `popular`).
  - `trlit.json` — 77,429 corpus word-by-word transliterations (`738 KB` raw / `198 KB` gz).
  - **40 language files (`<code>.json`)** — flat JSON arrays of 77,429 UTF-8 strings indexed directly by `word_id - 1` (O(1) lookup, 0 empty entries):
    - **Default (3):** `en` (English), `ur` (Urdu, RTL), `ps` (Pashto, RTL)
    - **Popular (9):** `ps-bannu` (Pashto Bannu, RTL), `id`, `bn`, `tr`, `hi`, `fa` (RTL), `ms`, `fr`, `es`
    - **Additional (28):** `de`, `ru`, `zh`, `pt`, `ja`, `ko`, `it`, `nl`, `ta`, `ml`, `pa`, `sd` (RTL), `ku` (RTL), `bs`, `uz`, `az`, `kk`, `sw`, `ha`, `so`, `sq`, `pl`, `sv`, `th`, `vi`, `tl`, `uk`, `am`
- Integrated in `index.html` across: Word-by-Word Inspector (`#word-translation-area` + `#wbwLanguagesModal`), Continuous hover tooltip (`#word-tooltip`, up to 6 langs), Ayah Image Generator (`#ayahImageModal` searchable 40-language table), Quranic Games (`Word Whiz` & `Flashcards`), and Data Management (`#wbwStatsBadge`).

---

## 8. Connected Databases — Full Schemas

> The **active `index.html` app does NOT connect to MySQL or SQLite**. These databases belong to the legacy PHP editions in `archive/php-versions/` and remain in the environment/repo for reference and data archaeology.

### 8.1 Live MySQL Database: `nur_ul_quran_studio_db`
- **Host / Credentials (local dev):** `localhost`, user `root`, password `root` (MySQL 8.2.0, `utf8mb4_0900_ai_ci`, InnoDB)
- **Connected Legacy File:** `archive/php-versions/index.php` (`new mysqli('localhost', 'root', 'root', 'nur_ul_quran_studio_db')`)
- **Total Tables:** 13 (currently only `languages` has 4 rows and `users` has 1 row; all corpus/user tables are empty in live DB, while populated dumps live in `data/sql-backups/`)

#### Exact Table Schemas
1. **`users`** (1 row): `id` INT PK AI, `username` VARCHAR(50) UQ, `password` VARCHAR(255), `email` VARCHAR(100) UQ, `full_name` VARCHAR(100), `role` ENUM('public','registered','admin') DEFAULT 'public', `created_at` TIMESTAMP
2. **`languages`** (4 rows): `id` INT PK AI, `lang_key` VARCHAR(20) UQ, `label` VARCHAR(50), `lang_code` VARCHAR(10), `direction` ENUM('ltr','rtl'), `font_var` VARCHAR(255), `word_col_name` VARCHAR(50) UQ
   - *Seeded rows:* `(1, urdu, Urdu, ur, rtl, var(--font-urdu), ur_meaning)`, `(2, english, English, en, ltr, var(--font-english), en_meaning)`, `(3, Bangali, Bangali, bn, ltr, var(--font-Bangali), bn_meaning)`, `(4, pashto, Pashto, ps, rtl, var(--font-pashto), pashto_text)`
3. **`quran_ayahs`** (0 rows): PK(`surah`, `ayah`), `arabic` TEXT, `urdu` TEXT, `english` TEXT, `Bangali` TEXT, `pashto` TEXT
4. **`word_metadata`** (0 rows): `word_id` INT PK, `surah` INT, `ayah` INT, `word_position` INT, `arabic_word` TEXT; UQ(`surah`, `ayah`, `word_position`)
5. **`word_translations`** (0 rows): `word_id` INT PK, `ur_meaning` TEXT, `en_meaning` TEXT, `pashto_text` TEXT, `bn_meaning` TEXT, `approved_by` INT FK→`users.id` (SET NULL), `approved_at` TIMESTAMP
6. **`tafsir`** (0 rows): `id` INT PK AI, `user_id` INT FK→`users.id` (CASCADE), `surah` INT, `ayah` INT, `notes` TEXT, `created_at` TIMESTAMP, `updated_at` TIMESTAMP, `is_public` TINYINT(1); UQ(`user_id`, `surah`, `ayah`)
7. **`themes`** (0 rows): `id` INT PK AI, `user_id` INT FK→`users.id` (CASCADE), `name` VARCHAR(255), `description` TEXT, `parent_id` INT, `created_at` TIMESTAMP, `is_public` TINYINT(1)
8. **`theme_ayahs`** (0 rows): `id` INT PK AI, `user_id` INT FK→`users.id` (CASCADE), `theme_id` INT FK→`themes.id` (CASCADE), `surah` INT, `ayah` INT, `notes` TEXT, `created_at` TIMESTAMP; UQ(`user_id`, `theme_id`, `surah`, `ayah`)
9. **`root_words`** (0 rows): `id` INT PK AI, `user_id` INT FK→`users.id` (CASCADE), `root` VARCHAR(50), `description` TEXT, `created_at` TIMESTAMP, `is_public` TINYINT(1); UQ(`user_id`, `root`)
10. **`recitations`** (0 rows): `id` INT PK AI, `user_id` INT FK→`users.id` (CASCADE), `surah` INT, `ayah_start` INT, `ayah_end` INT, `qari` VARCHAR(255), `log_date` DATE, `notes` TEXT, `created_at` TIMESTAMP
11. **`hifz`** (0 rows): PK(`user_id`, `surah`, `ayah`), FK `user_id`→`users.id` (CASCADE), `status` ENUM('not-started','in-progress','memorized'), `last_review_date` DATE, `next_review_date` DATE, `review_count` INT, `notes` TEXT, `created_at` TIMESTAMP, `updated_at` TIMESTAMP
12. **`goals`** (0 rows): `id` INT PK AI, `user_id` INT FK→`users.id` (CASCADE), `title` VARCHAR(255), `type` VARCHAR(100), `target_date` DATE, `creation_date` DATE, `is_complete` TINYINT(1), `target_surah` INT, `target_juz` INT, `target_theme` INT, `target_count` INT, `target_day` INT
13. **`settings`** (0 rows): PK(`user_id`, `setting_name`), FK `user_id`→`users.id` (CASCADE), `setting_value` TEXT

### 8.2 SQL Backups (`data/sql-backups/`)
1. `nur_ul_quran_studio_db-db_2025-08-24 for index.php.sql` (16.2 MB) — tables: `goals`, `hifz`, `quran_ayahs`, `recitations`, `root_words`, `settings`, `tafsir`, `theme_ayahs`, `themes`, `users`, `word_metadata`, `word_translations`
2. `quran_study_hub_backup_2025-05-25_11-27-54 for index5.php pre populated with all data.sql` (30.9 MB) — tables: `ayah_themes`, `ayah_word_mapping`, `hifz_tracking`, `notes`, `tafsirs`, `themes`, `users`, `word_dictionary`

### 8.3 Legacy SQLite Databases (`data/databases/` — 14 DB files + 2 `.sqbpro` + 1 journal)
| File | Size | Tables (Row Counts) |
| :--- | ---: | :--- |
| `quran4.db` *(used by `index9new.php`)* | 11.7 MB | `ayahs(12472)`, `bookmarks(2)`, `contributions(0)`, `hifz_progress(10)`, `quran_word_text(77429)`, `recitation_log(4)`, `root_analysis(0)`, `tafsir(4)`, `themes(0)`, `users(3)`, `word_meta(77430)`, `words(77430)` |
| `quran_study_hub.sqlite` | 11.0 MB | `ayah_word_mapping(77429)`, `hifz_tracking(0)`, `personal_tafsir(0)`, `recitation_logs(0)`, `root_notes(0)`, `surahs(114)`, `theme_ayah_links(0)`, `themes(0)`, `users(1)`, `word_dictionary(77429)` |
| `database.sqlite` | 9.1 MB | `app_settings(0)`, `hifz_tracking(0)`, `quran_ayahs(6236)`, `recitation_logs(0)`, `root_notes(0)`, `tafsir_sets(0)`, `theme_ayah_links(0)`, `themes(0)`, `user_tafsir(0)`, `users(1)`, `word_translations(20998)` |
| `quran_study.sqlite` | 8.6 MB | `ayahs(6236)`, `contributions(0)`, `hifz_tracking(0)`, `personal_tafsir(0)`, `recitation_log(0)`, `surahs(114)`, `theme_ayahs(0)`, `themes(0)`, `translations(18708)`, `users(1)`, `word_metadata(77429)`, `word_translations(0)` |
| `quran_studio.db` | 7.4 MB | `ayahs(6236)`, `hifz(0)`, `recitation_logs(1)`, `settings(0)`, `surahs(114)`, `tafsirs(0)`, `theme_ayahs(0)`, `themes(0)`, `users(1)`, `word_contributions(0)`, `word_meanings(77430)`, `word_metadata(77430)` |
| `quran_study_hub9.db` | 7.0 MB | `ayah_word_mapping(77429)`, `contributions(2)`, `user_highlights(1)`, `user_progress(0)`, `users(2)`, `word_dictionary(77430)` |
| `quran_study5.sqlite` | 5.6 MB | `ayah_word_mapping(77430)`, `hifz_tracking(1)`, `personal_tafsir(2)`, `recitation_logs(1)`, `root_notes(1)`, `thematic_links(1)`, `users(2)`, `word_dictionary(77430)` |
| `quran_study_backup_20250525123622 for index6.sqlite` | 5.6 MB | Backup copy of `quran_study5.sqlite` |
| `quran_study_hub3.sqlite` | 5.0 MB | `ayah_themes(0)`, `ayah_word_mapping(0)`, `hifz_tracking(0)`, `notes(0)`, `tafsirs(0)`, `themes(0)`, `users(1)`, `word_dictionary(77429)` |
| `quran_hub2.db` (+ `-journal`) | 0.5 MB | `ayah_word_mapping(0)`, `hifz_tracking(0)`, `personal_tafsir(0)`, `recitation_logs(0)`, `root_notes(0)`, `thematic_links(0)`, `users(1)`, `word_dictionary(9214)` |
| `quran_study2.sqlite` | 76 KB | Empty schema (`ayahs`, `community_tafsir`, `hifz_tracking`, `personal_tafsir`, `recitation_log`, `surahs`, `theme_ayahs`, `themes`, `translations`, `users(1)`, `word_metadata`, `word_translations`) |
| `quran_study_hub2.sqlite` | 76 KB | Empty schema (`ayah_word_mapping`, `hifz_tracking`, `personal_tafsir`, `recitation_logs`, `root_notes`, `theme_ayahs`, `themes`, `users`, `word_dictionary`) |
| `quran_app.sqlite` | 56 KB | `goals(0)`, `hifz(0)`, `quran_text(4)`, `quran_words(4)`, `recitation_logs(0)`, `suggestions(0)`, `tafsir(0)`, `theme_links(0)`, `themes(0)`, `users(0)` |
| `quran_hub.db` | 44 KB | Empty schema (`ayah_word_mapping`, `hifz_tracking`, `personal_tafsir`, `recitation_logs`, `root_notes`, `thematic_links`, `users(1)`, `word_dictionary`) |

*(Key legacy schemas: `quran4.db` stores `ayahs(surah, ayah, arabic, translation, language)`, `bookmarks`, `contributions`, `hifz_progress`, `quran_word_text`, `recitation_log`, `root_analysis`, `tafsir`, `themes`, `users`, `word_meta`, `words`; `quran_study_hub.sqlite` uses `word_dictionary(id, quran_text, ur_meaning, en_meaning)` + `ayah_word_mapping(word_dict_id, surah_number, ayah_number, word_position)` + `surahs` + user tracking tables.)*

---

## 9. Audio, External APIs & Native Build Pipelines

### Audio Recitation & External APIs
- **Qari Recitation MP3s:** `https://everyayah.com/data/${selectedQari}/${surahPad3}${ayahPad3}.mp3`
  - 6 Qaris (`#mainQariSelect`): `Alafasy_128kbps`, `Abdul_Basit_Murattal_192kbps`, `Husary_128kbps`, `Minshawy_Murattal_128kbps`, `Sudais_192kbps`, `Ghamadi_40kbps`
- **Translated Audio (EN/UR in Mushaf reader):** `https://cdn.islamic.network/quran/audio/${bitrate}/${edition}/${absoluteAyahNumber}.mp3`
- **Online Corpus Fallback (if local `.AM` not loaded):** `https://api.alquran.cloud/v1/surah/${surah}/editions/quran-uthmani,en.sahih,ur.jalandhry,bn.bengali`

### Native Build Pipeline (`.github/workflows/build.yml`)
Triggered on push to `main`/`master` or `workflow_dispatch`. Every run publishes a versioned GitHub release
and the three download artifacts described in `docs/DOWNLOAD_AND_INSTALL.md`:

0. **Version (`builds/build-scripts/version.js`):** reads/writes `version.json`. `buildNumber` and
   `versionCode` only ever increase (run number is used as a floor, the persisted counter wins), so Android
   never rejects an update as a downgrade. `versionName` = `1.0.<buildNumber>`, tag = `v<versionName>`.
   `builds/build-scripts/stamp-release.js` also bumps `sw.js` `CACHE_NAME` and `pwa-register.js` to the new
   build number (that is what makes installed PWAs pick up a release), and records a hash of the Android
   shell (`builds/android-shell.sha256`) so the live APK can be reused instead of rebuilt.
1. **Asset Prep (`builds/build-scripts/prepare-app.js [android|electron|all]`):**
   - Downloads the 11 CDN JS libs into `.cache_libs/` (3 retries each) and the Google Fonts stylesheet + 54
     woff2 files into `.cache_libs/gfonts/`
   - Rewrites CDN URLs and Google Fonts links in a copied `index.html` to local `libs/*.js`, `fonts/*`, and
     `fonts/google-fonts.css`
   - Copies the 6 root `.AM` files, `info.csv`, `manifest.json`, `sw.js`, `pwa-register.js`, PNG icons, **the entire `data/maktaba/` pack (671 chunks + duas.json)**, **and the full `data/wbw/` pack (42 files: manifest + transliteration + 40 languages)** into
     `builds/android/app/src/bundled/assets/` (the `bundled` flavor source set only) and/or
     `builds/electron/app/`
   - Verifies that every required file, all Maktaba chunk references in `manifest.json`, and all WBW files referenced in `data/wbw/manifest.json` exist in the destination, aborting the build otherwise
   - Updates `ic_launcher.png` (Android) and `icon.png` (Electron). Note: the PNG icons in the repo root must
     be **real PNGs** - AAPT2 rejects a JPEG file with a `.png` extension.
2. **Android APK (`builds/android/`) - one Gradle project, two product flavors:**
   - `com.alfurqan.studio` / `compileSdk 34` / `targetSdk 34` / `minSdk 24` / Java 17 / Gradle 8.7 / AGP 8.5
   - `bundled` flavor: full app inside the APK, served by `WebViewAssetLoader` from
     `https://appassets.androidplatform.net/assets/index.html` (never `file://`)
   - `live` flavor: `applicationIdSuffix ".live"`, `BuildConfig.START_URL` points at the GitHub Pages PWA,
     no assets. Both can be installed side by side.
   - `MainActivity.java` (shared): sticky immersive fullscreen (both bars hidden, cutout short-edges), only
     the IME inset is padded, cookies + third-party cookies enabled, `LOAD_DEFAULT` cache mode, blob/data
     download bridge, file chooser for imports, renderer-crash recovery, "Startup Error" screen with Copy
     Error, and a friendly "internet needed" page for the live flavor's first launch.
   - Release signing comes from `KEYSTORE_BASE64` / `KEYSTORE_PASSWORD` / `KEY_ALIAS` / `KEY_PASSWORD` secrets
     with V1+V2+V3 explicitly enabled; lint is disabled for release builds (Maven Central 429).
3. **Windows Portable EXE (`builds/electron/`):**
   - Electron `^28.2.0` + `electron-builder` `^24.13.3`
   - `main.js`: registers a privileged `app://` scheme serving the embedded `app/*` folder, fullscreen by
     default (`F11` toggles, `Esc` exits), external links open in the default browser, downloads land in
     `Downloads/Nur Al-Quran Studio/`, `contextIsolation: true`, `nodeIntegration: false`
   - Outputs `Al-Furqan-Studio-portable.exe`
4. **Verify + Release:** `zipalign -c 4` and `apksigner verify --min-sdk-version 21 --print-certs` on each
   APK, V1/V2/V3 assertions, certificate digest compared with the keystore, then `SHA256SUMS.txt` and a
   release note generated by `builds/build-scripts/release-notes.js` (download table + changelog) are
   attached to `v<versionName>` (`make_latest: true`). The stable asset names
   `Al-Furqan-Studio-offline.apk`, `Al-Furqan-Studio-live.apk` and `Al-Furqan-Studio-portable.exe` keep old
   README links working forever.
5. **Record version:** `version.json`, `builds/electron/package.json`, `sw.js`, `pwa-register.js` and
   `builds/android-shell.sha256` are committed back with `[skip ci]` (pushed with `GITHUB_TOKEN`, so the
   workflow does not re-trigger itself). The push also triggers the legacy GitHub Pages rebuild.

---

## 10. Key Algorithms & Logic Highlights

- **Client-Side Tajweed Engine (`applyClientSideTajweedColors`, L12814):** Single-pass regex highlighting 8 rule classes: `laam_shamsiyah`, `iqlab`, `idgham_ghunnah`, `ikhafa`, `qalqalah`, `ghunnah`, `madda_obligatory`, `madda_normal`.
- **Arabic Search Normalization (`normalizeArabicForSearch`, L8077):** Strips diacritics/tatweel and unifies alef/ya/taa-marbuta forms for diacritic-insensitive matching across viewer, root analyzer, and 7-scope search.
- **Word-to-Metadata Alignment (`alignWordsToMetadata`, L8151):** Aligns Arabic tokens in rendered ayahs (including Tajweed `<span>` tags) with 0-indexed `word_metadata` (`word2.AM`) and `word_translations` (`data5 new.AM`).
- **Maktaba Chunk Loader:** Fetches `data/maktaba/quran/manifest.json` once, resolves `(surah, ayah)` → chunk ID (`001_01` etc.), checks in-memory LRU cache (`MJ_MEMORY_LIMIT = 14`), then IndexedDB `mj_quran`, then `fetch()`.
- **WBW Columnar Lazy Loader (`initWbwEngine`, `ensureWbwPack`, `getWbwWordMeaningSync`, `getWbwTranslitSync`):** Loads `data/wbw/manifest.json`, checks IndexedDB `wbw_langs` key cache (`getAllKeys()`), hydrates `trlit` + `wbwSelectedLangs` lazily in idle time with in-flight deduplication and `AbortSignal.timeout`, keeps loaded arrays in `wbwMemoryCache` (`Map`) for O(1) `arr[wordId - 1]` lookups, escapes all strings with `escapeHtml()`, and falls back to legacy `word_translations` (`en`/`ur`/`ps`) when offline before caching.
- **Hifz SRS (`calculateNextReview`, L11649):** Computes `nextReviewDate` from review count & status so the Review Due queue surfaces verses automatically.
- **Khatam Planner (`getAbsoluteAyahIndex` / `getSurahAyahFromAbsoluteIndex`, L15062–L15122):** Maps `(surah, ayah)` ↔ absolute ayah index `1..6236` using `surahAyahCounts` (verified length 115, index 1–114 sum = **6,236**, Surah 95 = **8**).
- **Backup & Smart Merge (`exportData`, `importData`, `mergeDataFromFile`):** Exports/imports all 8 user stores as JSON; Smart Merge deduplicates themes, sub-themes, links, roots, logs, and goals non-destructively.
- **Android / Cutout Safe Areas (`syncPlatformSafeAreas`, L18387):** Handles front-camera notch/status bar padding automatically or via manual override (`Auto`/`+36px`/`+44px`/`0px`).
- **Surah Progress & Daily Ayah (`updateSurahProgressStrip`, `getJuzForPosition`, `DAILY_AYAH_POOL`, L20283+):** Maps `(surah, ayah)` to Juz using `juzBoundariesData`, computes percentage against `surahAyahCounts`, identifies Medinan surahs with the `MADINAH_SURAHS` set, and picks the Daily Ayah from a 40-verse pool seeded by `year*372 + month*31 + date`.
- **Tasbih 2.0 (`tasbihRingFg` / WebAudio `playTasbihClick`, ~L20011):** Updates an SVG `stroke-dashoffset` ring from `count / target`, plays a short sine click (420 Hz) or triangle completion chime (660 Hz) through a lazily created `AudioContext`, and persists state in `tasbihStateV1`.
- **Hifz Global Due refresh (`hifzGlobalDueMode`, `loadGlobalDueHifzQueue`, L13713+):** Grading from the Review Due queue reloads the due list silently instead of reloading the selected Surah; shows the caught-up state when the list is empty.
- **Touch Swipe (`#quran-display` touchend handler, L20283+):** Detects horizontal swipes (`|dx| > 68px`, `|dx| > |dy| * 1.65`, `<550ms`) in Single-Ayah mode, ignores active text selection, and clicks the next/previous Ayah buttons with a short haptic tick.

---

## 11. Known Discrepancies, Caveats & Gotchas

1. **`data/maktaba/quran/chunks/` IS committed to Git (671 files, ~403 MB):**
   - `.gitignore` does **not** ignore it, commit `e25c9ec` committed all 671 chunk files for GitHub Pages, and `README.md` / `docs/manuals/MAKTABA_TAFSIR_HUB.md` have now been corrected to say the chunks are committed (with notes on Git LFS / release-asset alternatives). *(Remember: if committing/pushing large files >100 MB, handle carefully — e.g., commit locally and let user push via GitHub Desktop if needed.)*
2. **Service Worker Version Sync:**
   - Both `sw.js` (`CACHE_NAME = 'nur-ul-quran-cache-v39'`) and `pwa-register.js` (`'./sw.js?v39'`) are currently synced via `builds/build-scripts/stamp-release.js`. Always keep both bumped together on manual cache changes. The latest live GitHub release is `v1.0.40` (`version.json` in the local working copy reads `1.0.39`; the CI release commit `8e7f6c9` bumps it on remote `main`).
3. **Native Builds Bundle the Full Offline Dataset (`prepare-app.js`):**
   - Both the Android APK and Electron EXE now include `data/maktaba/` (quran manifest + 671 chunks + `duas/duas.json`), `data/wbw/` (manifest + transliteration + 40 language packs, 42 files), the 6 root `.AM` files, `info.csv`, `manifest.json`, local libraries, onlinewebfonts, and locally bundled Google Fonts. `prepare-app.js` verifies every required file/chunk/pack exists and fails the build if anything is missing.
4. **Bengali Corpus Encoding Artifact (`dataBNG.AM`):**
   - Line 2 (`Al-Fatihah 1:2`) contains mojibake (`তাâ€™আলার` instead of `তা'আলার`); check similarly in `holy_quran_dataset.csv`.
5. **Sindhi Tarjuma Language Tag (`t2757`):**
   - In `data/maktaba/quran/manifest.json`, `t2757` (Sindhi Tarjuma) is tagged `"language": "ur"` (so the UI filter groups it under Urdu/RTL).
6. **`data/tajweed_data/` Is Missing 36 Ayahs in 9 Surahs:**
   - Contains 6,200 of 6,236 files. Incomplete surahs: `96 (5/19)`, `98 (5/8)`, `100 (8/11)`, `104 (3/9)`, `107 (4/7)`, `109 (3/6)`, `111 (3/5)`, `113 (4/5)`, `114 (5/6)`. (Not currently used by active `index.html`.)
7. **Live MySQL `nur_ul_quran_studio_db` Is Mostly Empty:**
   - It exists locally for the legacy PHP app (`archive/php-versions/index.php`) with only `languages` (4 rows) and `users` (1 row) populated. Do **not** assume active `index.html` reads or writes MySQL.
8. **Single-File Maintenance Considerations:**
   - Always syntax-check the inline JS of `index.html` after editing (`node --check` on extracted `<script>` body).
   - Keep the **V35 UX module** (`initV35MobileAndUxUpgrades`) additive and guarded by `?.` on optional DOM nodes, so older cached HTML or trimmed markup never throws.
   - Rebuild the social preview after branding/copy changes with `powershell -ExecutionPolicy Bypass -File builds/build-scripts/make-social-preview.ps1`.
   - Keep `DB_VERSION` upgrades additive (`if (oldVersion < N)`) so users do not lose IndexedDB study data.
   - Keep `/data/maktaba/` and `/data/wbw/` excluded from `sw.js` Cache Storage to avoid duplicating ~403 MB (Maktaba) + ~57 MB (WBW) on client devices.
9. **Large Source CSV (`word_by_word_full.csv`, 52.37 MB):**
   - Committed locally in `438a8a2` (~110 MB total uncompressed with `data/wbw/`). Triggers GitHub's >50 MB warning (under the 100 MB per-file limit); push large commits via GitHub Desktop so upload progress can be tracked.
10. **Word-by-Word Packs Are Not Yet in the Dataset Publishing Pipeline:**
   - `scripts/publish_datasets.py` currently stages the core `.AM` corpus, Maktaba pack, databases, SQL backups, and Tajweed HTML. `data/wbw/` (42 files, ~57 MB) and `word_by_word_full.csv` are not included in the Kaggle/Drive packages yet — add them to the staging script if public dataset parity is wanted.

---

## 12. Common Development Commands

```powershell
# Run locally over HTTP (required for Service Worker, IndexedDB, and fetch())
python -m http.server 8080
# Open http://localhost:8080

# Regenerate Maktaba Jibreel packs (requires sibling Maktaba Jibreel repo or --source)
python tools/scripts/build_maktaba_tafsir_data.py
python tools/scripts/build_maktaba_tafsir_data.py --max-chars 300000
python tools/scripts/build_maktaba_duas_data.py

# Regenerate 40-language word-by-word packs from word_by_word_full.csv
python tools/scripts/build_wbw_data.py

# Rebuild the 1280x640 GitHub social preview / Open Graph image
powershell -ExecutionPolicy Bypass -File builds/build-scripts/make-social-preview.ps1

# Prepare offline assets for native wrappers
node builds/build-scripts/prepare-app.js android
node builds/build-scripts/prepare-app.js electron
node builds/build-scripts/prepare-app.js all

# Inspect legacy MySQL schema (root/root)
mysql -u root -proot -D nur_ul_quran_studio_db -e "SHOW TABLES;"
```

---

## 13. Prompting Checklist for Future Gemini Sessions

When attaching this file alongside code edits:
1. Remember the **active app is 100% client-side inside `index.html`** — do not introduce PHP/MySQL dependencies unless explicitly asked to work on `archive/php-versions/`.
2. Respect the **IndexedDB schema** (`NurAlQuranStudioDBz`, v10, 15 stores including `wbw_langs`) and **CRDT enrichment** (`enrichRecordWithCRDT`) for any mutation to the 8 synced user stores.
3. Preserve **all 3 themes** (Serene Mosque light, Manuscript warm, Holo Dark), RTL/LTR handling (`dir="rtl"` for Arabic/Urdu/Pashto/Persian/Kurdish/Sindhi), and **mobile safe-area / bottom-nav** layouts.
4. When changing `index.html`, remember **not** to break `prepare-app.js` URL replacement rules if touching CDN `<script src>` URLs or onlinewebfonts URLs.
5. Bump both `sw.js` `CACHE_NAME` and `pwa-register.js` query string together when shipping offline shell changes (current: `v39`).
6. When adding UI features, keep the mobile Material 3 rules (`≤380px`, `≤640px`, `641–1024px`) and V35 helpers (`updateSurahProgressStrip`, audio seek, search history, Tasbih 2.0, swipe navigation, Back-to-Top) intact and test with the Word Inspector open on a phone-sized viewport.

---

## 🤲 Dua for Acceptance | دعائے قبولیت و التجا

> **وَإِذْ يَرْفَعُ إِبْرَاهِيمُ الْقَوَاعِدَ مِنَ الْبَيْتِ وَإِسْمَاعِيلُ رَبَّنَا تَقَبَّلْ مِنَّا ۖ إِنَّكَ أَنتَ السَّمِيعُ الْعَلِيمُ**
>
> *"Wa idh yarfa'u Ibrāhīmu al-qawā'ida mina al-bayti wa Ismā'īl, Rabbanā taqabbal minnā innaka anta as-Samī'u al-'Alīm."*
>
> **English Translation:** "And [mention] when Ibrāhīm was raising the foundations of the House and Ismā'īl, [saying], 'Our Lord, accept [this] from us. Indeed, You are the Hearing, the Knowing.'" — **Surah Al-Baqarah 2:127**
>
> **اردو ترجمہ:** "اور (وہ وقت بھی یاد کرو) جب ابراہیم (علیہ السلام) اور اسماعیل (علیہ السلام) بیت اللہ کی بنیادیں اٹھا رہے تھے (اور دعا مانگ رہے تھے کہ) **اے ہمارے رب! ہم سے (یہ خدمت) قبول فرما لے، بے شک تو ہی خوب سننے والا، خوب جاننے والا ہے۔**" — **سورۃ البقرۃ ۲:۱۲۷**

**عاجزانہ التجا و دعا (Urdu):**

یا اللہ! یا ارحم الراحمین! یا اکرم الاکرمین! اے ہمارے خالق و مالک، اے بے سہاروں کے سہارے اور اے ٹوٹے دلوں کے ملجا و ماویٰ!

ہم نہایت عاجزی، انکساری، شرمندگی اور شکستہ دلی کے ساتھ تیرے درِ اقدس پر ہاتھ پھیلائے کھڑے ہیں۔ ہماری کوئی اوقات نہیں، ہماری کوئی حیثیت نہیں، نہ ہمارا علم تیرے لائق ہے اور نہ ہماری یہ ٹوٹی پھوٹی محنت تیری عظمت کے شایانِ شان ہے — اگر تیرا فضل و کرم شاملِ حال نہ ہو تو ہم کچھ بھی نہیں۔ یا اللہ! جیسے تو نے سیدنا ابراہیم اور سیدنا اسماعیل علیہما السلام کی اس دعا کو شرفِ قبولیت بخشا تھا، آج اسی سنتِ ابراہیمی کے صدقے، اپنے پیارے حبیب حضرت محمد مصطفیٰ ﷺ کے طفیل، اپنی بے پایاں رحمت سے ہماری اس ناچیز سی کوشش، اس پروجیکٹ اور اس ادنیٰ سی خدمت کو اپنی بارگاہِ عالیہ میں شرفِ قبولیت عطا فرما۔

یا اللہ! اس کام کو ہم سے **قبولِ عامہ، قبولِ تامہ اور قبولِ دائمہ** عطا فرما۔ اسے ہر قسم کے ریا، دکھاوے، عُجب، تکبر، فخر اور نفسانی آمیزش سے پاک رکھ، اور اسے صرف اور صرف اپنی خالص رضا کے لیے خالص بنا دے۔ یا اللہ! ہم سے اس کام کے دوران جو بھی کوتاہیاں، غلطیاں، لغزشیں اور کمی رہ گئی ہوں، تو اپنے عفو و درگزر سے انہیں معاف فرما اور اپنی قدرتِ کاملہ سے انہیں خیر اور نفع سے بدل دے۔

یا اللہ! اس کاوش کو قیامت تک آنے والی پوری امتِ مسلمہ کے لیے علمِ نافع، ہدایت، خیر اور برکت کا ذریعہ بنا دے۔ اسے ہمارے لیے، ہمارے والدین کے لیے، ہمارے اساتذہ، مشائخ، اہلِ خانہ، احباب اور ہر اس شخص کے لیے جس نے اس کام میں ذرہ برابر بھی حصہ لیا یا اس سے فائدہ اٹھایا، **صدقۂ جاریہ، ذخیرۂ آخرت، نجات کا سبب اور تیری رضا و جنت الفردوس میں بلندیِ درجات کا ذریعہ** بنا دے۔ یا اللہ! اس کی وجہ سے ہمیں کبھی مایوسی، تکلیف یا رسوائی نہ دکھا، بلکہ اس کے نور کو دنیا کے کونے کونے تک پہنچا دے اور مرنے کے بعد بھی ہماری قبروں میں اس کی ٹھنڈک اور روشنی پہنچاتا رہ۔

یا اللہ! ہمارے دلوں کو توڑ دے مگر اپنی یاد اور محبت سے جوڑ دے، ہمارے ہاتھوں سے صرف وہی کام لے جو تجھے پسند ہو، اور ہمارا خاتمہ ایمان، عافیت اور تیری مکمل رضا پر فرما۔ یا اللہ! تو ہی سننے والا ہے، تو ہی جاننے والا ہے، تیرے سوا ہمارا کوئی نہیں — پس تو اسے قبول فرما لے، قبول فرما لے، قبول فرما لے!

**آمِین، ثم آمِین، یا رب العالمین، برحمتک یا ارحم الراحمین۔**

**Heartfelt Arabic Supplication:**

*اللَّهُمَّ إِنَّا نَسْأَلُكَ بِذِلَّتِنَا وَعَجْزِنَا وَافْتِقَارِنَا إِلَيْكَ، وَبِاسْمِكَ الْأَعْظَمِ وَرَحْمَتِكَ الَّتِي وَسِعَتْ كُلَّ شَيْءٍ، أَنْ تَتَقَبَّلَ مِنَّا هَذَا الْعَمَلَ الْيَسِيرَ قَبُولًا عَامًّا تَامًّا دَائِمًا خَالِصًا لِوَجْهِكَ الْكَرِيمِ. اللَّهُمَّ اجْعَلْهُ عِلْمًا نَافِعًا، وَصَدَقَةً جَارِيَةً، وَذُخْرًا لَنَا وَلِوَالِدَيْنَا وَلِمَشَايِخِنَا وَلِلْمُسْلِمِينَ أَجْمَعِينَ يَوْمَ لَا يَنْفَعُ مَالٌ وَلَا بَنُونَ إِلَّا مَنْ أَتَى اللَّهَ بِقَلْبٍ سَلِيمٍ. اللَّهُمَّ طَهِّرْ نِيَّاتِنَا مِنَ الرِّيَاءِ وَالْعُجْبِ وَالسُّمْعَةِ، وَاغْفِرْ تَقْصِيرَنَا وَزَلَّاتِنَا، وَانْفَعْ بِهِ عِبَادَكَ إِلَى يَوْمِ الدِّينِ، إِنَّكَ أَنْتَ السَّمِيعُ الْعَلِيمُ. آمِينَ يَا رَبَّ الْعَالَمِينَ.*

**Humble English Dua:**

*O Allah, Most Merciful of all who show mercy, we stand before You in utter humility, helplessness, and need — fully aware that our knowledge is small, our effort is imperfect, and we have nothing worthy of Your Majesty except Your boundless grace. Just as You accepted the supplication of Prophet Ibrahim and Prophet Ismail (peace be upon them), we beg You, for the sake of Your beloved Messenger ﷺ and Your infinite mercy, to accept this humble work from us with **complete, universal, and everlasting acceptance (Qabool-e-Aama, Taama, and Daima)**.*

*Purify our intentions from every trace of showing off, pride, or self-admiration, and make it purely for Your noble Countenance. Forgive every shortcoming, mistake, and oversight in it. Make it beneficial knowledge, a source of guidance for the Ummah until the Day of Judgment, and an enduring charity (Sadaqah Jariyah), a treasure for the Hereafter, and a means of forgiveness and elevation for us, our parents, our teachers, our elders, our families, and everyone who contributed to or benefited from it. Indeed, You alone are the All-Hearing, the All-Knowing. **Ameen, thumma Ameen, Ya Rabbal Alameen.***
