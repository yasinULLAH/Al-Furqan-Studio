# Nur Al-Quran Studio (Al-Furqan Studio) — Complete Project Context

> **Purpose:** Handover reference for Gemini / AI assistants and developers. This file documents the entire architecture, connected files, datasets, databases, schemas, client-side storage, sync protocol, build pipelines, key logic, and verified caveats of **Al-Furqan Studio (`Al-Furqan-Studio-new`)**.
>
> **Workspace Path:** `C:\phpserver\www\Al-Furqan-Studio-new`  
> **Live Deployment:** `https://yasinullah.github.io/Al-Furqan-Studio/`  
> **License:** MIT (`LICENSE`)  
> **Author:** Yasin Ullah  
> **Snapshot Date:** 2026-12-25 (Git HEAD: `438a8a2`)

---

## 1. Executive Summary

**Nur Al-Quran Studio (Al-Furqan Studio)** is an **offline-first, zero-backend, single-file HTML/CSS/JavaScript PWA** (`index.html`, ~1,067 KB, 19,476 lines) for Quranic reading, research, Tafsir authoring, memorization (Hifz), Arabic root analysis, audio recitation comparison, Khatam planning, curated Duas & Adhkar, learning games, and serverless multi-device CRDT synchronization.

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
├── index.html                        # Complete active single-file SPA (19,476 lines, ~1,067 KB)
├── manifest.json                     # PWA manifest (icons, shortcuts #quran/#tafsir/#hifz/#search)
├── sw.js                             # Service Worker (CACHE_NAME = 'nur-ul-quran-cache-v34')
├── pwa-register.js                   # Registers './sw.js?v34' on window load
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
├── README.md                         # Bilingual English + Urdu documentation (36 KB)
├── LICENSE                           # MIT license
├── .gitignore                        # Ignores .cache_libs/, android build/assets, electron dist/node_modules/app
├── .github/
│   └── workflows/
│       └── build.yml                 # CI workflow: builds Android APK & Windows Portable EXE on push to main/master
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
│   │   └── prepare-app.js            # Node script downloading CDN libs & copying assets for APK/Electron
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
├── docs/                             # 648 files, ~126.25 MB
│   ├── manuals/                      # MAKTABA_TAFSIR_HUB.md, READMEold.md, PDF/DOCX manuals
│   ├── exports/                      # Sample Personal Tafsir exports (.pdf, .docx, .md, LTR & RTL)
│   └── media/                        # quran-images/ (surah/page PNGs), screenshots/ (13), videos/ (demo MP4)
└── archive/                          # 119 files, ~33.03 MB (historical reference only)
    ├── html-versions/                # 55 older HTML builds, exam*.html, app_backup/ (17 files)
    ├── php-versions/                 # 21 older PHP builds (index.php, index9new.php, manage.php, etc.)
    ├── notes/                        # 6 helper text/regex/online-tajweed snippet notes
    └── screenshots/                  # 37 historical screenshots
```

### Recent Git History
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

### File Layout (17,610 lines)
| Line Range | Contents |
| :--- | :--- |
| `1–126` | `<head>`: viewport/iOS detection, pre-paint `localStorage` bootstrap (sidebar collapse + font/line-height CSS vars), SEO/OG/Twitter/JSON-LD metadata, CDN `<script>` libs, Google Fonts |
| `127–5522` | Complete CSS (~5,400 lines): Serene Mosque (default light), Manuscript (`body.theme-manuscript`), Holo Dark (`body.theme-holo`), responsive mobile/tablet bottom nav, M3 sidebar, Mushaf reader, Tafsir Hub, modals, slim scrollbars |
| `5525–6898` | Complete HTML markup: sidebar (`#appSidebar`), topbar, quick workflow bar (`#uxQuickWorkflowBar`), 11 `<section>` views, audio bars, fullscreen Mushaf reader, command palette, all modals |
| `6899–17607` | Single inline `<script>` block (275 named functions + `MultiTierSyncEngine` + embedded Exam Studio `srcdoc` HTML/JS) |

### Embedded Exam Studio (`srcdoc`)
Around lines `9172` and `14395–14632`, `launchExamSystemInIframe()` launches a self-contained HTML/CSS/JS exam inside an `<iframe>` using `srcdoc` (`#setupView`, `#examView`, `#resultView`), with timed questions (5/8/12) in English, Urdu, Pashto, or Bengali, live scoring, candidate name persistence (`examCandidateName`), and printable certificate view.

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
  - `CACHE_NAME = 'nur-ul-quran-cache-v34'`
  - Precaches: `./`, `./index.html`, `./favicon.png`, `./icon-192.png`, `./icon-512.png`, `./manifest.json`, `./info.csv`, `./pwa-register.js`
  - **Crucial bypass rule:** Any request whose URL path contains `/data/maktaba/` or `/data/wbw/` is **skipped** by the Service Worker so Maktaba chunks and WBW language packs are NOT double-stored (they are cached in IndexedDB `mj_quran` / `mj_duas` / `wbw_langs`).
  - Navigation requests use network-first with `./index.html` offline fallback; other HTTP requests use cache-first + dynamic cache put.

---

## 4. Application Modules, Views & Navigation

### 11 Primary `<section>` Views (`VALID_APP_SECTIONS`)
Sidebar groups: *Study & Read*, *Practice & Track*, *Tools & Sync*.

| Section ID | Nav Title | Purpose & Key Features |
| :--- | :--- | :--- |
| `quran` | Quran Viewer | Single-ayah & continuous-surah modes, 4 bundled `.AM` translations + parallel 4-translation mode + 25 Maktaba translations selectable, Latin transliteration, client-side Tajweed colors + legend/guide, **40-language word-by-word inspector & tooltip** (with corpus transliteration, searchable `#wbwLanguagesModal` picker, per-pack offline caching, RTL/LTR handling & Find Root), 20 quick bookmarks strip, persistent audio bar + mobile mini bar, fullscreen 604-page Mushaf reader |
| `maktaba` | Tafsir Hub | Parallel viewer for **30 classical/modern tafsirs + 25 translations** across 6,348 ayah records (`data/maktaba/quran/`). Single-source mode, Compare mode, All-Tafsirs expanded mode, surah-wide full-text search with highlights, language filter bar, pinned sources, tafsir bookmarks, reading history, quote-to-personal-tafsir, print/share/copy, `⬇ Save Surah` offline caching, font size / line height / focused width controls |
| `tafsir` | Personal Tafsir | Verse-by-verse notes with debounced auto-save, annotation tag chips (`#Tadabbur`, `#Fiqh`, `#Dua`, `#Grammar`, `#ActionItem`), Arabic quote prepend, searchable notebook + tag filter bar, export to `.docx` / `.md` / PDF |
| `themes` | Thematic Linker | Hierarchical parent/child themes, duplicate guards, inline edit, linked-verse counts, 40 curated starter themes (`staticQuranicThemes`), interactive `vis.js` Theme Graph (`#theme-graph-view`), printable/PDF Theme Synthesis modal |
| `roots` | Root Word Analyzer | Flexible Arabic root search (handles separators/diacritics), highlighted corpus matches, pagination, saved root notes, 18-root curated lexicon, interactive `vis.js` Root Node Graph with occurrence popup & verse jump |
| `search` | Advanced Search | 7-scope search across diacritic-normalized Arabic, translations, Tafsir, Themes, Roots, Recitation notes, Hifz notes; highlighted snippets, batched pagination, action links |
| `hifz` | Memorization Hub | SRS tracking (`not-started`, `in-progress`, `memorized`), `nextReviewDate`, Review Due queue, active recall modes (Full Text, First/Last Word Cue, Blindfold tap-to-reveal), bulk mark/reset per Surah |
| `recitation` | Recitation Log | Side-by-side Qari comparison (`Qari A` vs `Qari B`), one-click prefill into recitation logs, monthly & daily chart sections, direct jump links |
| `goals` | My Goals | Interactive Khatam-ul-Quran planner (`3–365 days`, daily quota & Wird auto-advance) + **11 goal types**: `read_surah`, `listen_surah`, `read_quran`, `listen_quran`, `read_ayahs_daily`, `listen_ayahs_daily`, `memorize_surah`, `tafsir_juz`, `link_theme`, `recurring_surah_daily`, `recurring_surah_weekly` |
| `reporting` | Reporting | Summary KPI cards, Hifz breakdown chart, Monthly & 7-day Daily activity bar charts, filters (type, Surah, quick period, timezone-safe date range, keyword), fullscreen report view |
| `data` | Data Management | Offline `.AM` corpus importer/status pill, **40-language Word-by-Word pack stats & manager (`#wbwStatsBadge`, `#manageWbwLangsBtn`)**, Maktaba Jibreel cache stats & clear button, full JSON Backup/Restore (overwrite or relational-safe Smart Merge), mobile display safe-area override (`Auto`/`+36px`/`+44px`/`0px`), app bundle export (zipped/unzipped) |

### Key Modals & Overlays
- `#fullScreenReaderOverlay` — 604-page Taj Company Mushaf reader (Paged vs Continuous Scroll, 6 Arabic fonts, configurable lines/page, Tajweed, transliteration, audio source Arabic/EN/UR, auto-scroll, Surah/Juz/Theme index, spot bookmark)
- `#quranicDuasModal` — 3-tab modal (`Quranic Duas (81)` [42 Rabbana + 39 Prophetic/essential] · `Masnoon Adhkar (76)` · `Hisn al-Hasin (256 chapters / 359 pages)`)
- `#quranGameModal` — **7 offline games**: Word Whiz (`Lughat-ul-Nur`), Ayah Jumble (`Nazm-ul-Ayah`), Flashcard & Memory Match, Ayah Typing Challenge (WPM, strict/base modes), Recitation Practice (mic + diff-match-patch), Verse Jigsaw (`Takmil al-Ayah`, Easy/Med/Hard), Ayah-Translation Match, plus **Exam & Certification Studio** iframe
- `#connectSyncModal` — Multi-tier CRDT sync hub, room code, QR render/scan, BLE/Serial pairing, Base64 Sync Code copy/paste, activity log
- `#commandPalette` — Quick jump & action palette (`Ctrl+K`)
- `#tafsirQuickModal`, `#themeQuickModal`, `#recitationQuickModal`, `#hifzQuickModal` — In-context editors from any ayah
- `#themeSynthesisModal`, `#themeAyahsModal`, `#rootOccurrencesModal`, `#goalDetailsModal`, `#ayahImageModal`, `#wbwLanguagesModal`, `#uxShortcutsModal`, `#appDialogModal`

### Keyboard Shortcuts
`Ctrl+K` (Command Palette) · `Alt+S` (Sync Hub) · `Alt+N` (Quick Tafsir Note) · `Alt+H` (Cycle Hifz Status) · `Alt+Left/Right` (Prev/Next Ayah) · `Alt+P` (Play/Pause Audio) · `Esc` (Close modal / exit fullscreen reader)

### Major JS Module Line Map (`index.html`)
| Lines | Module |
| :--- | :--- |
| `6902–6984` | Storage helpers (`safeGetStorage`, `safeSetStorage`), toast & custom dialogs |
| `6985–7202` | Constants (`DB_NAME`, `STORE_*`), `juzBoundariesData`, `staticQuranicThemes` (40), `surahNames`, `surahAyahCounts` (6,236) |
| `7203–7295` | `openDB()` IndexedDB v9 schema creation & `getObjectStore()` |
| `7296–7566` | CRDT metadata helpers (`computeRecordUUID`, `enrichRecordWithCRDT`, tombstones, monotonic clock) & seed data |
| `7567–7977` | Loading overlay, translation config, `info.csv` manifest loader, chunked `.AM` corpus importer |
| `7978–8715` | Transliteration, Arabic normalization, word-to-metadata alignment, Single & Continuous Quran renderers, word inspector/tooltips |
| `8716–10162` | **Maktaba Jibreel Tafsir Hub** (LRU memory cache `MJ_MEMORY_LIMIT = 14`, IDB caching, bookmarks, history, search, offline download) & **Duas/Hisn al-Hasin** renderer |
| `10163–10401` | Smart navigation (desktop collapsible sidebar, mobile bottom nav, `showSection`) |
| `10402–10574` | Personal Tafsir CRUD + `.docx` / `.md` / PDF export |
| `10575–11047` | Thematic Linker CRUD, `vis.js` Theme Graph, Theme Synthesis |
| `11048–11387` | Root Word Analyzer, concordance, saved notes, `vis.js` Root Graph |
| `11388–11717` | Recitation Log CRUD & Hifz 2.0 SRS (`calculateNextReview`) |
| `11718–12011` | 7-Scope Search Engine + JSON `exportData()` / `importData()` |
| `12012–12253` | Quick modals & `html2canvas` Ayah image generator |
| `12254–12567` | Goals engine & progress calculations |
| `12568–12775` | Reporting & bar-chart analytics dashboard |
| `12776–13442` | Tajweed regex engine, 604-page Mushaf reader, Qari audio player & mini bar |
| `13443–14635` | 7 Quranic Games + Exam Studio (`srcdoc` iframe) |
| `14636–15276` | JSZip bundle export, Command Palette, Khatam Planner math, `mergeDataFromFile()` Smart Merge |
| `15277–15960` | `MultiTierSyncEngine` (Gun.js / MQTT / PeerJS / BroadcastChannel / BLE / Serial / Offline Queue) |
| `15961–17607` | Quick workflow bar, platform safe-area sync, theme loader, `setupEventListeners()` |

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

### `localStorage` Keys (40 total)
- **Viewer / Layout / Theme / Prefs:** `lastActiveSection`, `lastViewedPosition`, `selectedTranslation`, `viewerTogglePrefs`, `viewerCustomFontSizeRem`, `sidebarCollapsedDesktop`, `safeAreaTopOverride`, `pashtoNoticeShown`, `lastUpdateCheck`
- **Word-by-Word 40-Language Packs:** `wbwSelectedLangs`, `wbwManifestCache`
- **Mushaf Fullscreen Reader:** `fsReaderSettingsEnhanced`, `fsReaderLastPosEnhanced`
- **Tafsir & Duas:** `tafsirNotebookTagFilter`, `tafsirNotesFontSizeRem`, `duasCategoryFilter`, `duasSearchInput`
- **Maktaba Jibreel Hub:** `mjLastPosition`, `mjSelectedSource`, `mjShowAll`, `mjSearchScope`, `mjLangFilter`, `mjCompareMode`, `mjCompareSource`, `mjTafsirFontSizeRem`, `mjTafsirLineHeight`, `mjReadingWidth`, `mjDuaFontSizeRem`, `mjPinnedSources`, `mjTafsirBookmarks`, `mjReadingHistory`, `mjDuasTab`, `mjDuasSection`, `mjHisnChapter`
- **Khatam & Exam:** `khatamPlannerState`, `examCandidateName`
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
- **Android / Cutout Safe Areas (`syncPlatformSafeAreas`, L16038):** Handles front-camera notch/status bar padding automatically or via manual override (`Auto`/`+36px`/`+44px`/`0px`).

---

## 11. Known Discrepancies, Caveats & Gotchas

1. **`data/maktaba/quran/chunks/` IS committed to Git (671 files, ~403 MB):**
   - `README.md` and `docs/manuals/MAKTABA_TAFSIR_HUB.md` still state that `chunks/` is git-ignored, but `.gitignore` does **not** ignore it, and commit `e25c9ec` committed all 671 chunk files for GitHub Pages. *(Remember: if committing/pushing large files >100 MB, handle carefully — e.g., commit locally and let user push via GitHub Desktop if needed.)*
2. **Service Worker Version Sync:**
   - Both `sw.js` (`CACHE_NAME = 'nur-ul-quran-cache-v34'`) and `pwa-register.js` (`'./sw.js?v34'`) are currently synced via `builds/build-scripts/stamp-release.js`. Always keep both bumped together on manual cache changes.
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
   - Keep `DB_VERSION` upgrades additive (`if (oldVersion < N)`) so users do not lose IndexedDB study data.
   - Keep `/data/maktaba/` and `/data/wbw/` excluded from `sw.js` Cache Storage to avoid duplicating ~403 MB (Maktaba) + ~57 MB (WBW) on client devices.
9. **Large Source CSV (`word_by_word_full.csv`, 52.37 MB):**
   - Committed locally in `438a8a2` (~110 MB total uncompressed with `data/wbw/`). Triggers GitHub's >50 MB warning (under the 100 MB per-file limit); push large commits via GitHub Desktop so upload progress can be tracked.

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
5. Bump both `sw.js` `CACHE_NAME` and `pwa-register.js` query string together when shipping offline shell changes.
