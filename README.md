<div align="center">

<img src="icon-192.png" alt="Nur Al-Quran Studio Icon" width="84" />

# Nur Al-Quran Studio

**Offline-First Quranic Research, Tafsir, Memorization & Recitation Suite**

[![Live App](https://img.shields.io/badge/Live%20App-GitHub%20Pages-0d9488?style=flat-square)](https://yasinullah.github.io/Al-Furqan-Studio/)
[![Latest release](https://img.shields.io/github/v/release/yasinULLAH/Al-Furqan-Studio?style=flat-square&color=0d9488&label=release)](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)
[![Offline First](https://img.shields.io/badge/Storage-IndexedDB%20%2B%20PWA-15803d?style=flat-square)](#getting-started)
[![Zero Backend](https://img.shields.io/badge/Sync-Zero--Backend%20CRDT-0284c7?style=flat-square)](#connect--sync-devices)

[English Documentation](#english-documentation) · [اردو دستاویز](#urdu-documentation) · [Screenshots](#screenshots) · [Getting Started](#getting-started) · [Shortcuts](#keyboard-shortcuts) · [Legacy PHP Edition](#legacy-php-edition)

</div>

---

<a id="download"></a>

## Download & Install

All builds are produced by GitHub Actions on every commit and published on the
[**Releases page**](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest).

| Download | File | What it is |
| :--- | :--- | :--- |
| 📱 **Live APK** *(recommended)* | [`Al-Furqan-Studio-live.apk`](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest/download/Al-Furqan-Studio-live.apk) | Thin Android shell that opens the hosted app. Needs internet **only for the first launch**; the service worker then caches everything so it works with no internet and updates itself quietly. Install once, forget forever. |
| 📱 **Offline APK** *(frozen copy)* | [`Al-Furqan-Studio-offline.apk`](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest/download/Al-Furqan-Studio-offline.apk) | The **whole app is inside the APK** (~113 MB) — 604-page Mushaf, 30 Tafsirs, 25 translations, Duas, libraries and fonts. Works on the very first launch with airplane mode on. Updating means installing the newer APK; your data is kept. |
| 💻 **Portable EXE** | [`Al-Furqan-Studio-portable.exe`](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest/download/Al-Furqan-Studio-portable.exe) | Single Windows file, no installer, no local server. Runs from a USB stick, fully offline and fullscreen. |
| 🌐 **Web / PWA** | [yasinullah.github.io/Al-Furqan-Studio](https://yasinullah.github.io/Al-Furqan-Studio/) | Nothing to download — install straight from the browser. |

Checksums for every file: [`SHA256SUMS.txt`](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest/download/SHA256SUMS.txt) ·
All versions: [releases](https://github.com/yasinULLAH/Al-Furqan-Studio/releases)

**Which APK should I use?**

- **Live APK** — the daily driver. Small download, auto-updating, offline after the first online launch.
- **Offline APK** — for a device that will never see the internet, for archiving an exact build, or when you
  want zero dependence on GitHub Pages.

> Both APKs are signed with the same permanent release keystore, so each one updates straight over its own
> older versions. They are two separate Android apps (`com.alfurqan.studio` and `com.alfurqan.studio.live`)
> and can be installed side by side — but their local data is **not** shared. Use the app's
> **Export / Import** if you want to move your notes and progress between them.

**Install in 30 seconds**

1. Open the download link on the phone and tap the APK. Allow *"Install unknown apps"* when Android asks.
2. Fullscreen by design: no status bar, no navigation bar, no title bar. Swipe from an edge to reveal the
   system bars temporarily; the keyboard still lifts the page correctly.
3. Stuck on *"Installing…"* on Infinix XOS / Tecno / Realme? Temporarily turn **Play Protect** off during
   installation. The APK is zipaligned and V1+V2+V3 signed — it is an installer quirk, not a broken file.
4. Live APK shows *"internet needed"* on first launch? It needs one successful online load before the
   offline cache exists. Connect, tap **Retry**, done.

Detailed notes, update semantics and troubleshooting: [`docs/DOWNLOAD_AND_INSTALL.md`](docs/DOWNLOAD_AND_INSTALL.md).

---

<a id="english-documentation"></a>

## Overview

**Nur Al-Quran Studio** is an offline-first, single-file HTML/CSS/JS + IndexedDB Quranic study platform designed for students, researchers, teachers, and daily readers. It combines full-text Arabic reading, four parallel translations, a **604-page Tajweed Mushaf reader**, a **Maktaba Jibreel Tafsir Hub (30 classical Tafsirs + 25 translations)**, **41-language word-by-word study packs with transliteration**, personal Tafsir authoring, spaced-repetition memorization (Hifz 2.0 SRS), thematic and Arabic root analysis, Qari comparison, structured Khatam planning, curated Duas (81 Quranic Duas · Masnoon Adhkar · Hisn al-Hasin), an interactive **Digital Tasbih**, interactive learning games and an Exam Studio, and peer-to-peer multi-device CRDT synchronization — all running locally in the browser with no account or backend required.

> **Latest version:** `v1.0.42` (PWA cache `v42`). Recent additions: the **41-language Word-by-Word packs** (now including **Roman Urdu**), **Surah Progress & Daily Ayah ribbon**, **audio seek scrubber**, **recent search history chips**, **Tasbih 2.0 (progress ring, click sound, custom dhikr/target)**, **touch swipe Ayah navigation**, a **floating Back-to-Top button**, and a full **Material 3 tablet/mobile layout refresh**. See [`AUDIT_AND_CHANGELOG.md`](AUDIT_AND_CHANGELOG.md) for details.

---

<a id="screenshots"></a>

## Screenshots

### Desktop Workspace & 604-Page Mushaf Reader

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/media/screenshots/01-quran-viewer-desktop.png" alt="Quran Viewer — Serene Mosque Theme with Tajweed and Word Inspector" /><br />
      <strong>Quran Viewer &amp; Word Inspector (Serene Mosque)</strong>
    </td>
    <td align="center" width="50%">
      <img src="docs/media/screenshots/02-mushaf-reader-holo-dark.png" alt="604-Page Immersive Mushaf Reader in Holo Dark Theme" /><br />
      <strong>604-Page Fullscreen Mushaf Reader (Holo Dark)</strong>
    </td>
  </tr>
</table>

### Tafsir, Themes, Root Analysis, Hifz, Khatam & Analytics

<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/media/screenshots/03-personal-tafsir-manuscript.png" alt="Personal Tafsir Builder in Manuscript Theme" /><br />
      <strong>Personal Tafsir (Manuscript Theme)</strong>
    </td>
    <td align="center" width="33%">
      <img src="docs/media/screenshots/04-thematic-linker.png" alt="Thematic Linker Pro Workspace" /><br />
      <strong>Thematic Linker Pro</strong>
    </td>
    <td align="center" width="33%">
      <img src="docs/media/screenshots/05-root-analyzer.png" alt="Arabic Root Word Analyzer & Concordance" /><br />
      <strong>Root Word Analyzer &amp; Concordance</strong>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <img src="docs/media/screenshots/06-memorization-hub.png" alt="Memorization Hub (Hifz 2.0) SRS Cards" /><br />
      <strong>Memorization Hub (Hifz 2.0)</strong>
    </td>
    <td align="center" width="33%">
      <img src="docs/media/screenshots/07-goals-khatam-planner.png" alt="Study Goals & Interactive Khatam-ul-Quran Planner" /><br />
      <strong>Goals &amp; Khatam Planner</strong>
    </td>
    <td align="center" width="33%">
      <img src="docs/media/screenshots/08-reporting-analytics.png" alt="Visual Reporting & Study Analytics Dashboard" /><br />
      <strong>Visual Reporting &amp; Analytics</strong>
    </td>
  </tr>
</table>

### Duas, Games, Multi-Tier Sync & Mobile PWA / Android

<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/media/screenshots/09-curated-quranic-duas.png" alt="81 Curated Rabbana and Prophetic Duas" /><br />
      <strong>81 Verified Quranic Duas</strong>
    </td>
    <td align="center" width="33%">
      <img src="docs/media/screenshots/10-quranic-games-suite.png" alt="7 Offline Quranic Games Suite and Exam Studio" /><br />
      <strong>Quranic Games &amp; Exam Studio</strong>
    </td>
    <td align="center" width="33%">
      <img src="docs/media/screenshots/11-connect-sync-hub.png" alt="Zero-Backend Multi-Tier CRDT Device Sync Hub" /><br />
      <strong>Connect &amp; Sync Hub (QR / CRDT)</strong>
    </td>
  </tr>
</table>

<div align="center">
  <img src="docs/media/screenshots/12-mobile-quran-viewer.png" width="270" alt="Mobile Responsive PWA — Quran Viewer with Bottom Tab Bar" />
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="docs/media/screenshots/13-mobile-mushaf-reader.png" width="270" alt="Mobile Responsive PWA — Fullscreen Mushaf Reader (Holo Dark)" />
  <br />
  <sub><strong>Mobile PWA &amp; Android Safe-Area UI</strong> — Native bottom navigation bar &amp; cutout-aware fullscreen Mushaf reader</sub>
</div>

---

## Core Modules & Capabilities

### Quran Viewer, Translations & Tajweed Engine
- **Complete Quran Corpus**: Full Arabic text with **Urdu**, **English**, **Bengali**, and **Pashto** translations sourced from bundled `.AM` corpus files.
- **Parallel 4-Translation Mode**: Compare all four translations side-by-side underneath each verse in both Single-Ayah and Continuous-Surah reading modes.
- **Latin Transliteration**: Toggleable inline transliteration in both the main viewer and fullscreen Mushaf reader (preferences persisted locally).
- **41-Language Word-by-Word Inspector**: Click or tap any Arabic word (including Tajweed-colored tokens) to view word meanings in **41 languages** plus **corpus transliteration**, along with a one-click **Find Root** shortcut. Open the searchable language picker (`#wbwLanguagesModal`) to choose languages, and cache any language pack into IndexedDB for offline use (RTL/LTR handled per language).
- **Client-Side Tajweed Engine**: Rule highlighting (Laam Shamsiyyah, Qalqalah, Ghunnah, Iqlab, Idgham, Ikhfa, Madd) plus an interactive rules guide with playable audio examples.
- **Persistent Audio Player**: Choose from six Qaris (`Alafasy`, `Husary`, `Abdul Basit`, `Minshawi`, `Sudais`, `Ghamdi`), adjust playback speed (`0.75x`–`1.5x`), toggle repeat-one Hifz loops, **Repeat 3× / Repeat 5×**, or a **Sleep Timer** (`5m / 15m / 30m / 60m`), or play continuously across Ayahs and Surahs. A built-in **seek scrubber with elapsed / total time labels** (`#mainAudioSeekRange`, `#mainAudioTimeLabel`) shows buffering and playing status.
- **Surah Progress & Daily Ayah Ribbon**: A compact progress strip under the toolbar shows the Surah revelation type (🕋 Meccan / 🕌 Medinan), current Ayah / total count pill, Juz pill, and a live percentage progress bar. The **✨ Daily Ayah** button jumps to a date-seeded curated Ayah from a 40-verse pool, consistent for the same day.
- **Touch Swipe Navigation**: In Single-Ayah mode, swipe left / right on the verse area to move to the next / previous Ayah (with vertical-scroll guard, text-selection guard, and haptic feedback).
- **Quick Bookmarks Strip**: Save up to 20 verses in a horizontal quick-jump strip with one-click navigation.
- **Floating Back-to-Top Button**: A compact button (`#mobileBackToTopBtn`) appears after scrolling past 420 px; it hides automatically when the sidebar, word sheet, or fullscreen reader is open.

### 41-Language Word-by-Word Packs (`data/wbw/`)
- **41 Languages + Transliteration**: English, Urdu, Pashto and **Roman Urdu** (defaults), popular packs (Pashto Bannu, Indonesian, Bengali, Turkish, Hindi, Persian, Malay, French, Spanish), and additional packs (German, Russian, Chinese, Portuguese, Japanese, Korean, Italian, Dutch, Tamil, Malayalam, Punjabi, Sindhi, Kurdish, Bosnian, Uzbek, Azerbaijani, Kazakh, Swahili, Hausa, Somali, Albanian, Polish, Swedish, Thai, Vietnamese, Tagalog, Ukrainian, Amharic).
- **Fast Indexed Lookup**: each language pack is a flat JSON array indexed by `word_id - 1` (77,429 words), loaded lazily into IndexedDB store `wbw_langs` and cached in memory for instant switching.
- **Integrated Everywhere**: used by the Word-by-Word Inspector, Continuous-mode hover tooltip (up to 6 languages at once), the **Ayah Image Generator** searchable language table, **Word Whiz / Flashcard games**, and the **Data Management** language pack stats & manager.
- **Offline Controls**: per-language download, **Download All** packs, cached-pack stats badge, and one-click cache clearing.

### Immersive 604-Page Mushaf Reader
- **Reading Modes**: Switch seamlessly between **604-page paged Mushaf layout** and **Continuous Scroll**.
- **Typography & Customization**: Six Arabic fonts (`Scheherazade New`, `KFGQPC Uthman Taha Naskh`, `Amiri`, `Lateef`, `Noto Naskh Arabic`, and App Default), adjustable base font size, configurable lines per page, Tajweed color toggle, transliteration toggle, and configurable audio highlight color — all persisted cleanly across sessions.
- **Navigation Index & Spot Bookmark**: Browse by Surah, Juz (Parah), or Theme (including custom user themes), scrub across pages, and save/resume your exact reading spot.
- **Audio & Auto-Scroll**: Stream Arabic recitation or English/Urdu audio translations with automatic verse highlighting and scrolling.

### Personal Tafsir Builder
- **Verse-by-Verse Notes**: Write rich interpretations per Ayah with automatic debounced draft saving and CRDT sync metadata.
- **One-Click Annotation Tags & Verse Quotes**: Insert `#Tadabbur`, `#Fiqh`, `#Dua`, `#Grammar`, or `#ActionItem`, or prepend the quoted Arabic verse directly into your note.
- **Searchable Notebook & Tag Filter Chips**: Filter your entire Tafsir collection instantly using one-click tag chips or text search by verse reference, Surah name, or keywords.
- **Multi-Format Export**: Export all Personal Tafsir notes to formatted **Microsoft Word (`.docx`)**, **Markdown (`.md`)**, or **PDF**.

### Thematic Linker Pro & Root Word Analyzer
- **Hierarchical Themes**: Create custom parent themes and nested sub-themes with descriptions, duplicate guards, inline editing, and linked-verse counts.
- **40 Curated Starter Themes**: Seed 40 common Quranic topics with example verses, explore connections in an interactive `vis.js` Theme Graph (4 layouts), or generate a printable/PDF Theme Synthesis report.
- **Arabic Root Word Analyzer**: Search flexible root inputs (e.g., `ق-و-ل`, `ع ل م`, `ر۔ب`) across the entire corpus with normalized matching, highlighted matches, pagination, saved root notes, a 18-root Curated Lexicon, and an interactive Root Node Graph with quick verse jump.

### Memorization Hub (Hifz 2.0)
- **Spaced-Repetition Review (SRS)**: Track Ayahs as `Not Started`, `In Progress`, or `Memorized` with automatic review scheduling (`nextReviewDate`), a **Global Due Reviews Banner** across all 114 Surahs, a one-click **Review Due** queue launcher, and **4-button SRS quality grading** (`Again`, `Hard`, `Good`, `Easy`). Grading inside the Review Due queue refreshes the queue in place and shows a **“Masha'Allah! All Hifz reviews are caught up”** state when nothing is due.
- **Active Recall Modes**: Practice with **Full Verse Text**, **First & Last Word Cue**, or **Blindfold Self-Test** (tap-to-reveal words).
- **Bulk & Quick Controls**: Per-Surah progress stats, status filtering, `Mark All Memorized`, `Reset Surah`, quick jump links back to the viewer, and instant Hifz cycling from the top workflow bar.

### Comparative Recitation Studio & Log
- **Side-by-Side Qari Comparison**: Audition two Qaris (`Qari A` vs `Qari B`) directly on the active verse with Prev/Next verse controls.
- **One-Click Log Prefill**: Populate Surah, Ayah range, date, and Qari comparison notes into your Recitation Log in a single click (`Use Active Ayah` or `Log Comparison`), with direct jump links on every saved log card.

### Study Goals & Interactive Khatam Planner
- **Khatam-ul-Quran Planner**: Set any completion window (`3–365 days`), track your daily Ayah/page quota, resume from your current Wird position, and advance your daily quota automatically while logging completion.
- **11 Goal Categories**: Create and inspect detailed progress across `Read Surah`, `Listen Surah`, `Read Entire Quran`, `Listen Entire Quran`, `Read Ayahs Daily`, `Listen Ayahs Daily`, `Memorize Surah`, `Tafsir for Juz`, `Link Theme`, and daily/weekly recurring Surah habits.

### Reporting, Analytics & Advanced Search
- **Visual Analytics Dashboard**: Summary cards plus Hifz breakdown, Monthly Sessions, and 7-Day Daily Activity charts.
- **Flexible Filtering**: Filter across report types (`All`, `Tafsir`, `Hifz`, `Themes`, `Roots`, `Recitations`), Surah, quick periods (`Today`, `This Week`, `This Month`, `This Year`, `All Time`), timezone-safe custom date ranges, keywords, plus a one-click **Reset** button and fullscreen report view.
- **7-Scope Search Engine**: Search diacritic-normalized Arabic, translations, Tafsir, Themes, Roots, Recitation notes, and Hifz notes with highlighted matches, paginated batches, and direct action links.
- **Recent Search History Chips**: Press **Enter** to search; recent terms (up to 8, stored in `nurQuranSearchHistoryV1`) appear as one-click chips with a **✕ Clear** button.
- **Mobile & Tablet Adaptive UI (Material 3)**: Dedicated layouts for phones (`≤ 640 px`), tablets (`641–1024 px`), and compact phones (`≤ 380 px`) — glass bottom navigation, bottom-sheet modals with drag handle, 16 px input floor (no iOS zoom), 8-column Ayah action grid, readable Arabic font scaling, responsive reporting/data/themes grids, and visible keyboard focus outlines.

### Curated Quranic Duas (81 Verified Supplications), Adhkar & Digital Tasbih
- **Complete 40 Rabbana Set + Prophetic Duas**: Includes all **42 Rabbana supplications** (`2:127`–`66:8`) and **39 Prophetic & essential Qur'anic Duas** (Al-Fatihah, Ayatul Isti'adhah, Nuh, Ibrahim, Yusuf, Musa, Ayyub, Yunus, Sulaiman, Zakariyya, Lut, Parents, Al-Falaq, An-Nas).
- **Filter, Search & Listen**: Filter by collection (`40 Rabbana Duas`, `Prophetic & Rabbi Duas`) or category (`Forgiveness`, `Guidance`, `Family`, `Relief`, `Protection`, `Gratitude`, `Hereafter`), search in Arabic/English/Urdu/`Surah:Ayah`, copy formatted text, listen to audio recitation, or jump directly to the verse.
- **📿 Digital Tasbih 2.0**: Tactile tap orb with an animated **SVG progress ring**, Adhkar presets (33 / 34 / 100), **gentle WebAudio bead click sound with On / Off toggle**, haptic vibration feedback, daily total persistence, and a **custom dhikr phrase + custom target count (1–10000)**.

### Maktaba Jibreel Tafsir Hub (42 Tafsirs · 40 Translations)
- **Parallel tafsir library**: Every one of the **6,348 ayah records** is aligned to **30 classical and modern tafsirs** — Ibn Kathir, Ma'arif al-Quran (Urdu + English), Bayan al-Quran, Tafsir Uthmani, Asan Quran (Taqi Usmani), Ashraf al-Tafasir, Qurtubi, Baghawi, Mazhari, Jalalayn, Madarik al-Tanzil, Dar Manthur, Ahkam al-Quran (Jassas), Mufradat al-Quran (Raghib), Ma'alim al-Irfan, Dhakhirat al-Jinan, Fawaid al-Quran, Siraj al-Bayan, Asrar al-Tanzil, Nukat al-Quran, Tafsir Mahmud, Mukhtasar Atiq, Tafsirat Ahmadiyya, Tafsir Ibn Abbas, Ma'arif al-Quran (Idris Kandhlawi) and more.
- **40 translations**: 25 from Maktaba Jibreel (20 Urdu tarjumas — Jalandhari, Lahori, Shah Abdul Qadir, Nazr Ahmed literal, Majidi, Haqqani, Jawahir al-Quran, … — plus English and a Sindhi tarjuma) and 15 from the Mufti Taqi Usmani multilingual set: Roman Urdu (Asan Tarjuma), Arabic transliteration, Pashto, Hindi, French, Turkish, Indonesian, Malay, Persian, German, Spanish, Russian, Chinese, Punjabi (Gurmukhi) and Kashmiri.
- **12 extra tafsirs (`data/maktaba/quran_ext/`)**: the concise Mukhtasar Tafsir in English, Pashto, Hindi, French, Turkish, Indonesian, Bengali, Persian, Spanish, Russian and Chinese, plus the Asan Quran tafsir in Roman Urdu. The extension pack is merged into the base chunks at runtime and cached separately in IndexedDB.
- **On-demand chunk loading**: the corpus is split into **671 size-bounded chunk files**; the app fetches only the ayah range you are reading, then stores it in IndexedDB (`mj_quran`) so it keeps working offline.
- **Single-source reader, All-Tafsirs mode, and surah-wide search**: read one tafsir at a time, expand every tafsir/translation for the ayah at once, or search the whole surah's tafsir text with highlighted matches and one-click jumps.
- **Everywhere access**: open the hub from the sidebar, the Quran Viewer header, the command palette (`Ctrl + K`), or the 📚 button on any ayah. The 40 Maktaba translations are also selectable as the main viewer translation.
- **Offline tools**: `⬇ Save Surah` caches a full surah, and **Data Management → Maktaba Jibreel Library Cache** shows cached ranges and can clear them.

### Hisn al-Hasin & Masnoon Adhkar Collections
- **Hisn al-Hasin ( Urdu )**: the complete book as a chaptered reader — **256 TOC chapters across 359 pages**, with Arabic duas rendered in a highlighted RTL panel and Urdu commentary around them.
- **Masnoon Adhkar (Anwar-e-Subah-o-Sham)**: **76 structured morning & evening adhkar** with Arabic text, Urdu translation, the *faḍīlat* (virtue/hadith reference) block, repeat counts, section chips and one-click copy.
- **Unified Dua modal**: a three-tab modal — `Quranic Duas (81)` · `Masnoon Adhkar` · `Hisn al-Hasin` — with search across Arabic/Urdu/English, copy buttons, and audio/jump links preserved for the Quranic set.


- **7 Offline Study Games**:
  1. `Lughat-ul-Nur (Word Whiz)` — Multiple-choice Arabic word mastery.
  2. `Nazm-ul-Ayah (Ayah Jumble)` — Reorder shuffled verse words cleanly.
  3. `Flashcard & Memory Match` — Active-recall flashcards paired with a matching memory board.
  4. `Ayah Typing Challenge` — Arabic typing speed (WPM) and accuracy with both diacritic-strict and base-letter modes.
  5. `Recitation Practice` — Reference playback paired with microphone recording and diff-based speech feedback.
  6. `Takmil al-Ayah (Verse Jigsaw)` — Assemble verses filtered by `Easy` (3–6 words), `Medium` (7–10 words), or `Hard` (11+ words).
  7. `Ayah-Translation Match` — Match blessed verses to accurate translations.
- **Assessment & Certification Studio**: Launch a timed multi-question exam (5, 8, or 12 questions in English, Urdu, Pashto, or Bengali) over randomized Quran corpus pools with live scoring and a printable certificate view.

<a id="connect--sync-devices"></a>

### Connect & Sync Devices (Zero-Backend Multi-Tier CRDT Engine)
- **Three Sync Tiers**:
  - **Tier 1 (Internet / WAN)**: Serverless synchronization via Gun.js relays and MQTT over WebSockets.
  - **Tier 2 (Direct P2P / LAN)**: WebRTC DataChannels via PeerJS plus local tab synchronization via BroadcastChannel.
  - **Tier 3 (Offline Proximity)**: Web Bluetooth (BLE), Web Serial, and offline delta queues.
- **CRDT Conflict-Free Merging**: Last-writer-wins timestamps, monotonic vector clocks, soft-delete tombstone propagation, QR pairing/scanning, and portable Base64 Sync Codes (`Copy Sync Code` / `Paste Sync Code`) covering all 8 user data stores.

### Data Management & Offline Corpus Manager
- **Offline Corpus Importer**: Live local-corpus status pill (`indexed Ayahs & words`) plus chunked batch loading for all bundled `.AM` files (`Load Full Local .AM Corpus`) and Full Quran / Juz 30 / Popular Surah caching.
- **Maktaba Jibreel Library Cache**: Live count of cached tafsir ayah-ranges and surahs, refresh, and one-click cache clearing for the generated tafsir/translation pack.
- **Full Backup & Smart Merge**: Overwrite restore or relational-safe non-destructive `Smart Merge` (deduplicating themes, sub-themes, links, roots, logs, and goals cleanly).
- **Mobile Display & Safe Area Controls**: Automatic Android PWA / WebView front-camera cutout and system-bar clearance plus a manual offset selector (`Auto Detect`, `+36px`, `+44px`, or `0px`) persisted locally.
- **App Bundle Export**: Package the offline shell (`Zip` / individual files) directly from the UI.

---

<a id="getting-started"></a>

## Getting Started

### 1. Hosted Web App (Fastest)
Open **[https://yasinullah.github.io/Al-Furqan-Studio/](https://yasinullah.github.io/Al-Furqan-Studio/)** in any modern desktop or mobile browser. No login or server setup is needed.

### 2. Run Locally via HTTP
Serve the project folder over HTTP so IndexedDB, service workers, and `.AM` corpus fetches operate cleanly (avoid opening directly via `file://`):

```bash
python -m http.server 8080
# Then open http://localhost:8080
```

### 3. Install as a Progressive Web App (PWA)
- **Desktop Chrome / Edge**: Click the **Install** icon in the address bar (or menu -> *Install app*).
- **Android Chrome**: Browser menu -> *Install app* / *Add to Home screen*.
- **iOS Safari**: Share -> *Add to Home Screen*.

### 4. Native Offline Builds (Android APK & Windows Portable EXE)
Every commit to `main` triggers [`.github/workflows/build.yml`](.github/workflows/build.yml), which builds and
publishes three artifacts with one monotonic version (`versionName` = `1.0.<build>`, `versionCode` kept
strictly increasing so Android never rejects an update as a downgrade):

| Artifact | Flavor | Rebuilt |
| :--- | :--- | :--- |
| `Al-Furqan-Studio-vX.Y.Z-offline.apk` (+ stable alias `Al-Furqan-Studio-offline.apk`) | `bundled` — full corpus inside the APK, served from the secure `https://appassets.androidplatform.net/` origin | every commit |
| `Al-Furqan-Studio-live.apk` | `live` — thin shell pointing at the GitHub Pages PWA | only when the Android shell (manifest, Java, theme, icon, URL) changes; otherwise the previous asset is reused |
| `Al-Furqan-Studio-portable.exe` | Electron portable, whole app embedded, no installer | every commit |

Both APKs come from **one** Gradle project with two `productFlavors` sharing the same `MainActivity`
(fullscreen, cookies, insets, downloads, file picker, crash screen), and both are signed with the project's
permanent release keystore. CI verifies every APK with `zipalign -c 4` and `apksigner verify --print-certs`,
compares the certificate digest against the keystore, and publishes `SHA256SUMS.txt` with the release.

Build locally if you want:

```bash
node builds/build-scripts/prepare-app.js android   # copies app + corpus into the bundled flavor assets
cd builds/android && gradle assembleBundledRelease assembleLiveRelease
```

The release body (download table, install notes, changelog) is generated by
`builds/build-scripts/release-notes.js`, and the version is tracked in `version.json`.

### 5. First Launch Tip
On first open, Nur Al-Quran loads the active translation `.AM` file immediately for fast startup and hydrates the remaining `.AM` translations and word corpus in the background into IndexedDB. You can check indexing status or trigger a full import anytime under **Data Management -> Offline Quran Corpus Manager**.

---

<a id="keyboard-shortcuts"></a>

## Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Ctrl + K` | Open Command Palette & quick jump |
| `Alt + S` | Open Connect & Sync Devices Hub |
| `Alt + N` | Open Quick Tafsir Note for the active Ayah |
| `Alt + H` | Cycle Hifz status (`Not Started` -> `In Progress` -> `Memorized`) |
| `Alt + Left / Right` | Navigate to Previous / Next Ayah |
| `Alt + P` | Play or Pause current Ayah recitation |
| `Esc` | Close active modal or exit fullscreen reader |

---

## Architecture & Project Structure

- **Architecture**: Single-file HTML/CSS/JS studio with responsive light (`Serene Mosque`), warm (`Manuscript`), and dark (`Holo Dark`) themes, minimal custom scrollbars, mobile bottom navigation bar, and IndexedDB v10 storage (`quran`, `tafsir`, `themes`, `theme_ayahs`, `roots`, `root_ayahs`, `recitations`, `hifz`, `settings`, `word_translations`, `word_metadata`, `goals`, `mj_quran`, `mj_duas`, `wbw_langs`).
- **PWA Cache**: Service worker [`sw.js`](sw.js) (cache `v39`, with `/data/maktaba/` and `/data/wbw/` excluded because those packs are cached in IndexedDB) registered via [`pwa-register.js`](pwa-register.js) (`./sw.js?v39`) and [`manifest.json`](manifest.json).
- **Client Libraries**: `vis-network`, `docx`, `diff-match-patch`, `html2canvas`, `html2pdf.js`, `jszip`, `gun`, `mqtt`, `peerjs`, `qrcodejs`, `html5-qrcode`, and Google Fonts (Arabic, Urdu, Bengali, Persian, Latin).

```text
Al-Furqan-Studio/
├── index.html                  Complete single-file studio application (UI, styles, logic)
├── manifest.json               PWA manifest, icons, and home-screen shortcuts
├── sw.js                       Service worker (cache v39) for offline shell caching
├── pwa-register.js             Service-worker registration helper (v39)
├── info.csv                    Surah metadata & corpus manifest configuration
├── version.json                Monotonic version tracking (versionName / versionCode / buildNumber)
├── data new.AM                 Primary Arabic + Urdu corpus
├── dataENG.AM                  English translation corpus
├── dataBNG.AM                  Bengali translation corpus
├── dataPS.AM                   Pashto translation corpus
├── data5 new.AM                Word-level corpus & semantic metadata
├── word2.AM                    Word-by-word meanings & linguistic metadata
├── word_by_word_full.csv       Source 41-language word-by-word + transliteration CSV (77,429 rows)
├── urdu_tarjuma_mufti_taqi_usmani.csv  Complete ayah-level Asan Tarjuma + Tafsir (Mufti Taqi Usmani) with juz/page/ruku/sajda metadata
├── data/
│   ├── maktaba/quran/          Generated Tafsir Hub pack (manifest.json + 671 chunk files)
│   ├── maktaba/quran_ext/      Multilingual extension pack (27 sources, manifest.json + 671 chunk files, ~65 MB)
│   ├── maktaba/duas/           Generated Hisn al-Hasin + Masnoon Adhkar pack (duas.json)
│   └── wbw/                    41-language word-by-word packs (manifest + trlit + 41 language files)
├── docs/                       Screenshots, manuals, sample exports, dataset docs, and social preview
├── builds/
│   ├── android/                Gradle Android WebView wrapper project (bundled + live flavors)
│   ├── electron/               Electron wrapper for portable Windows EXE
│   └── build-scripts/          Asset bundler, version stamping, release notes & social preview builder
├── .github/workflows/          Automated CI builds for APK & Windows EXE releases + dataset publishing
├── archive/                    Historical HTML/PHP editions & legacy screenshots
└── tools/
    ├── scripts/build_maktaba_tafsir_data.py   Maktaba tafsir/translation pack builder
    ├── scripts/build_maktaba_duas_data.py     Hisn al-Hasin & adhkar pack builder
    ├── scripts/build_wbw_data.py              40-language word-by-word pack builder
    └── scripts/                Repository helper & maintenance scripts
```

### Regenerating the Maktaba Jibreel data pack

The Tafsir Hub and Dua Collections read generated files under `data/maktaba/`. They are built from the
[Maktaba Jibreel](https://github.com/yasinULLAH/Maktaba-Jibreel-Andriod-Version-With-Books-and-info) datasets
(the scripts expect that repository next to this folder, or pass `--source`):

```bash
# 30 tafsirs + 25 translations, ayah-aligned, split into size-bounded chunks (~422 MB / 671 files)
python tools/scripts/build_maktaba_tafsir_data.py
python tools/scripts/build_maktaba_tafsir_data.py --max-chars 300000   # smaller chunks

# Multilingual extension pack from quran_mufti_taqi_usmani_multilingual_all_csvs/ (re-run after the base pack changes)
python tools/scripts/build_maktaba_ext_data.py

# Hisn al-Hasin chaptered book + 76 structured masnoon adhkar (~0.9 MB, one file)
python tools/scripts/build_maktaba_duas_data.py

# 41-language word-by-word packs + transliteration (43 files, ~59 MB raw / ~13 MB gzipped)
python tools/scripts/build_wbw_data.py
```

`data/maktaba/quran/chunks/` is now committed to the repository (671 files, ~403 MB) so the hosted PWA
and GitHub Pages have the full Tafsir corpus without an extra host. `data/maktaba/quran/manifest.json`
(29 KB) stays in the repo so the app always knows which sources exist; you can still move the chunks to
Git LFS, a release asset, or your own server if the repository size becomes a problem.

### Public Datasets (Kaggle & Google Drive)

The corpus, Maktaba Jibreel tafsir/translation pack, legacy databases and Tajweed HTML are packaged and published automatically from GitHub Actions ([`.github/workflows/publish-datasets.yml`](.github/workflows/publish-datasets.yml)):

| Dataset | Kaggle |
| --- | --- |
| Core Quran corpus, 4 translations, word-by-word data & research files | <https://www.kaggle.com/datasets/yasinullah/nur-al-quran-studio-core-corpus> |
| Maktaba Jibreel — 25 translations, 30 tafsirs & Duas/Adhkar | <https://www.kaggle.com/datasets/yasinullah/maktaba-jibreel-quran-tafsirs-translations> |
| Legacy SQLite/MySQL databases, SQL backups & Tajweed HTML | <https://www.kaggle.com/datasets/yasinullah/nur-al-quran-studio-databases-tajweed> |

A matching mirror is uploaded to Google Drive (`gdrive:Al-Furqan-Studio-Datasets/`) with rclone. See [`docs/datasets/PUBLISHING.md`](docs/datasets/PUBLISHING.md) for the pipeline, required secrets and manual triggers.

---

## Privacy, Offline Design & Acknowledgements

- **Privacy by Design**: Zero servers, zero accounts, zero analytics tracking. Your notes, goals, logs, and memorization history remain exclusively on your own devices. Peer sync only connects when you explicitly join a Room Code or scan a pairing QR.
- **Audio Streams**: Quranic recitations stream from `everyayah.com` and translated audio from `islamic.network`, cached automatically as played.
- **Open-Source Gratitude**: Powered by `vis.js`, `docx.js`, `diff-match-patch`, `html2pdf.js`, `html2canvas`, `JSZip`, `Gun.js`, `MQTT.js`, `PeerJS`, `QRCode.js`, `html5-qrcode`, `Google Fonts`, and the MIT-licensed community.

---

<a id="urdu-documentation"></a>

<div dir="rtl" align="right">

## مکمل اردو دستاویز (Urdu Documentation)

### تعارف

**نور القرآن اسٹوڈیو (Nur Al-Quran Studio)** قرآنِ مجید کے مطالعے، ذاتی تفسیر نگاری، حفظ (Hifz)، عربی جڑ (Root Word) کے تجزیے، تقابلی تلاوت، اور ختمِ قرآن کی منصوبہ بندی کا ایک مکمل **آفلائن فرسٹ** ڈیجیٹل ماحول ہے۔ یہ مکمل ایپلیکیشن خالص HTML، CSS، JavaScript اور IndexedDB پر مشتمل ہے اور بغیر کسی سرور یا اکاؤنٹ کے براہِ راست آپ کے براؤزر، موبائل یا کمپیوٹر پر کام کرتی ہے۔

---

### نمایاں خصوصیات اور ماڈیولز

#### 1. قرآن ویور، متوازی تراجم، 40 زبانیں اور تجوید انجن
- **مکمل قرآنی متن اور چار تراجم**: عربی متن کے ساتھ اردو، انگریزی، بنگالی اور پشتو تراجم مقامی `.AM` کارپس فائلوں سے دستیاب ہیں۔
- **متوازی (Parallel) تراجم اور تلفظ**: کسی بھی آیت کے نیچے چاروں تراجم بیک وقت دیکھیں اور ضرورت کے مطابق لاطینی تلفظ (Transliteration) آن یا آف کریں۔
- **40 زبانی لفظ بہ لفظ پیک**: عربی الفاظ کے معنی 40 زبانوں میں (انگریزی، اردو، پشتو، انڈونیشی، بنگالی، ترکی، ہندی، فارسی، فرانسیسی، ہسپانوی اور مزید) اور تلفظ (Transliteration) دیکھیں، تلاش کے قابل زبان منتخب کریں اور آفلائن کے لیے کیش کریں۔
- **تجوید انجن اور مخارج گائیڈ**: لامِ شمسیہ، قلقلہ، غنہ، اقلاب، ادغام، اخفاء اور مد کے قواعد کی رنگین نشان دہی مع قابلِ سماعت مثالوں کے۔
- **مستقل آڈیو بار، سیک بار اور بک مارکس**: چھ مشہور قاریوں، رفتار کنٹرول (`0.75x` تا `1.5x`)، تکرارِ آیت (3× / 5×)، سلیپ ٹائمر اور **پلے بیک سیک سلائیڈر + وقت کے لیبل** کے ساتھ۔
- **سورہ پروگریس اور یوم کی آیت**: سورہ کی مکّی/مدنی حیثیت، آیت نمبر، پارہ نمبر، فیصد پروگریس بار اور **✨ Daily Ayah** بٹن جو روزانہ ایک منتخب آیت پر لے جاتا ہے۔
- **اسکرین سوائپ نیویگیشن**: موبائل پر آیت کے حصے پر دائیں/بائیں سوائپ کر کے پچھلی یا اگلی آیت پر جائیں۔

#### 2. عمیق 604 صفحات والا مصحف ریڈر
- **دو پڑھائی موڈز**: 604 صفحات پر مشتمل مصحف طرز (Paged) یا مسلسل اسکرول (Continuous Scroll) موڈ۔
- **مکمل حسبِ منشا ترتیب**: چھ عربی فونٹس، فونٹ سائز، فی صفحہ سطریں، تجوید رنگ، تلفظ اور آڈیو ہائی لائٹ رنگ اپنی پسند کے مطابق محفوظ کریں۔
- **فہرست اور مقامِ مطالعہ**: سورہ، پارہ یا ذاتی/منتخب موضوعات کے ذریعے براہِ راست کسی بھی آیت پر جائیں اور اپنی موجودہ جگہ محفوظ کریں۔

#### 3. ذاتی تفسیر بلڈر (Personal Tafsir)
- ہر آیت پر تفصیلی نوٹس تحریر کریں جن میں **خودکار محفوظ (Auto-Save)** اور CRDT مطابقت موجود ہے۔
- `#Tadabbur`، `#Fiqh`، `#Dua`، `#Grammar` اور `#ActionItem` ٹیگ بٹن، آیت کا عربی اقتباس شامل کرنے کی سہولت، اور ون کلک ٹیگ فلٹر چپس۔
- اپنی پوری تفسیر نوٹ بک کو **Word (`.docx`)**، **Markdown (`.md`)** یا **PDF** فارمیٹ میں ایکسپورٹ کریں۔

#### 4. موضوعاتی لنکر (Thematic Linker Pro) اور جڑ لفظ تجزیہ کار
- ذیلی موضوعات (Parent/Child) کی درجہ بندی بنائیں، تفصیل شامل کریں، ان لائن ترمیم کریں، اور 40 منتخب قرآنی موضوعات فوراً شامل کریں۔
- `vis.js` انٹرایکٹو تھیم گراف اور پرنٹ/PDF کے قابل **Theme Synthesis** رپورٹ تیار کریں۔
- عربی جڑ (مثلاً `ق-و-ل` یا `ع ل م`) پورے قرآن میں تلاش کریں، 18 بنیادی جڑوں کی لغت سے فائدہ اٹھائیں، اور بصری **Root Node Graph** دیکھیں۔

#### 5. حفظ ہب (Hifz 2.0)، تقابلی قاری اسٹوڈیو، ختم پلانر اور ڈیجیٹل تسبیح
- **حفظ ٹریکنگ اور ایس آر ایس (SRS)**: آیات کو `Not Started`، `In Progress` یا `Memorized` قرار دیں، آج کے واجب دہراؤ (**Review Due**) فہرست دیکھیں، اور بلائنڈ فولڈ (Blindfold) خود آزمائشی موڈ استعمال کریں۔
- **تقابلی تلاوت اسٹوڈیو**: ایک ہی آیت پر دو قاریوں (Qari A اور Qari B) کی تلاوت سن کر موازنہ کریں اور ایک کلک میں تلاوت لاگ محفوظ کریں۔
- **ختم القرآن پلانر اور 11 قسم کے اہداف**: 3 سے 365 دن کا ختم شیڈول بنائیں، روزانہ ورد کا کوٹہ دیکھیں اور تلاوت مکمل ہونے پر خودکار آگے بڑھائیں۔
- **📿 ڈیجیٹل تسبیح 2.0**: گھومنے والا پروگریس رنگ، تسبیح کے اذکار (33 / 34 / 100)، آواز آن/آف ٹوگل، حسبِ منشا ذکر اور ہدف کی تعداد (1–10000) کے ساتھ۔

#### 6. 81 مستند قرآنی دعائیں، رپورٹنگ ڈیش بورڈ اور سرچ
- **81 منتخب دعائیں**: تمام **42 ربنا دعائیں (`2:127` تا `66:8`)** اور **39 انبیائی و قرآنی دعائیں** عربی، انگریزی اور اردو ترجمے، کیٹیگری فلٹر، فوری تلاش، کاپی، آڈیو سماعت اور ویور لنک کے ساتھ۔
- **رپورٹنگ اور سرچ**: چارٹس، تاریخ و سورہ فلٹرز، کلیدی لفظ تلاش، اور سات دائروں پر مشتمل ہوشمند سرچ انجن۔

#### 7. مکتبہ جبریل تفسیر ہب (30 تفاسیر · 25 تراجم) اور حصن حصین
- **مکمل متوازی تفسیر کتب خانہ**: قرآن کریم کی تمام **6,348 آیات** کے ساتھ **30 تفاسیر** (ابن کثیر، معارف القرآن اردو و انگریزی، بیان القرآن، تفسیر عثمانی، آسان قرآن، اشرف التفاسیر، قرطبی، بغوی، مظہری، جلالین، مدارک التنزیل، در منثور، احکام القرآن، مفردات القرآن، معالم العرفان، ذخیرۃ الجنان، فوائد القرآن، سراج البیان، اسرار التنزیل، نکات القرآن وغیرہ) اور **25 تراجم** (اردو، انگریزی، سندھی) شامل ہیں۔
- **ضرورت کے مطابق ڈاؤن لوڈ**: یہ کتب خانہ **671 حصوں** میں تقسیم ہے؛ ایپ صرف اسی حصے کو ڈاؤن لوڈ کرتی ہے جس کی آپ کو ضرورت ہو اور اسے IndexedDB میں محفوظ کر لیتی ہے تاکہ آفلائن بھی پڑھا جا سکے۔
- **ایک ماخذ، تمام تفاسیر اور سورت کی تلاش**: کسی ایک تفسیر کو پڑھیں، یا ایک ہی آیت کی تمام تفاسیر و تراجم ایک ساتھ کھولیں، یا پوری سورت کی تفسیر میں الفاظ تلاش کریں اور نتیجے پر ایک کلک میں پہنچیں۔
- **حصن حصین**: مکمل کتاب **256 ابواب / 359 صفحات** کے ساتھ باب بہ باب پڑھیں، عربی دعائیں نمایاں انداز میں۔
- **انوار صبح و شام**: **76 مسنون اذکار** عربی متن، اردو ترجمہ، فضیلت و حوالہ، تکرار کی تعداد اور ایک کلک کاپی کے ساتھ۔

#### 8. حالیہ موبائل UX اپ گریڈ (v39)
- سورہ پروگریس سٹرپ اور **✨ Daily Ayah** بٹن، آڈیو سیک سلائیڈر، حالیہ سرچ چپس، **اوپر جانے والا بٹن** (Back-to-Top)، اور فون/ٹیبلٹ کے لیے نیا Material 3 ایڈاپٹو لے آؤٹ۔

#### 9. سات قرآنی گیمز، امتحانی نظام اور بغیر سرور ڈیوائس سنک
- تلاوت پریکٹس، آیت ٹائپنگ چیلنج (حرف اور اعراب موڈز کے ساتھ)، فلیش کارڈز و میموری میچ، تکمیل الآیۃ پزل (آسان/درمیانہ/مشکل)، نظم الآیۃ، ترجمہ میچ اور لغۃ النور گیمز۔
- وقت کی پابندی کے ساتھ ملٹی کوئسچن امتحانی نظام اور سرٹیفکیٹ ویو۔
- روم کوڈ یا QR اسکین کے ذریعے **Gun.js / MQTT**، **WebRTC / LAN** اور **Bluetooth / Sync Code** کی مدد سے تمام آلات پر CRDT سنک۔

---

### شروعات اور انسٹالیشن (Getting Started)

1. **آن لائن براہِ راست استعمال کریں**: جدید براؤزر میں [ہوسٹ شدہ ویب ایپ](https://yasinullah.github.io/Al-Furqan-Studio/) کھولیں۔
2. **مقامی کمپیوٹر پر چلائیں**: پروجیکٹ فولڈر میں HTTP سرور چلائیں (کیونکہ IndexedDB اور سروس ورکر کے لیے `file://` کی بجائے HTTP ضروری ہے):
   - کمانڈ چلائیں: `python -m http.server 8080` اور براؤزر میں `http://localhost:8080` کھولیں۔
3. **PWA، اینڈرائیڈ اور ونڈوز**: براؤزر سے بطور PWA انسٹال کریں یا GitHub Releases سے `Al-Furqan-Studio-live.apk` (اینڈرائیڈ)، `Al-Furqan-Studio-offline.apk` (مکمل آفلائن) اور `Al-Furqan-Studio-portable.exe` (ونڈوز) ڈاؤن لوڈ کریں۔

---

### کی بورڈ شارٹ کٹس

| شارٹ کٹ | کام |
| :--- | :--- |
| `Ctrl + K` | کمانڈ پیلیٹ اور فوری جمپ کھولیں |
| `Alt + S` | ڈیوائس سنک ہب کھولیں |
| `Alt + N` | موجودہ آیت کا فوری تفسیر نوٹ کھولیں |
| `Alt + H` | موجودہ آیت کی حفظ حیثیت تبدیل کریں |
| `Alt + Left / Right` | پچھلی یا اگلی آیت پر جائیں |
| `Alt + P` | موجودہ آیت کی تلاوت چلائیں یا روکیں |
| `Esc` | کھلا موڈل یا فل سکرین ریڈر بند کریں |

</div>

---

<a id="legacy-php-edition"></a>

<details>
<summary><strong>Legacy PHP + SQLite Edition (index9new.php) — Reference Documentation</strong></summary>

### Overview (English)

Earlier versions of Al-Furqan Studio were built as a single-file **PHP 7.4+ + SQLite3 (`quran4.db`)** web application with multi-role user accounts (`Public`, `Registered`, `Ulama`, `Admin`), server-side Arabic search, community moderation, and study tools. The current repository runs cleanly as a serverless HTML/IndexedDB PWA; the PHP files remain archived under `archive/php-versions/` for historical reference.

#### Quick Setup (PHP Variant)
1. Clone the repository: `git clone https://github.com/yasinULLAH/Al-Furqan-Studio.git`
2. Place `index9new.php` and `quran4.db` on your Apache/Nginx PHP server (`chmod 644 index9new.php`, `chmod 666 quran4.db`).
3. Navigate to `http://yourserver/index9new.php` (legacy default admin credentials: `admin` / `admin`).

#### Legacy Core Tables
- **Core**: `ayahs`, `words`, `word_meta`, `users`
- **Content**: `tafsir`, `themes`, `bookmarks`, `root_analysis`
- **Activity**: `recitation_log`, `hifz_progress`, `contributions`

#### Demo Video
<video src="docs/media/videos/Quran-Study-App in php index9new.php file.mp4" style="width: 100%; height: auto; min-height: 360px;" controls></video>

<div dir="rtl" align="right">

### پرانا PHP اور SQLite ورژن (تاریخی حوالہ)

الفرقان اسٹوڈیو کے ابتدائی ورژن ایک سنگل فائل **PHP 7.4+ اور SQLite (`quran4.db`)** پر مبنی تھے جن میں صارفین کے چار کردار (عوامی، رجسٹرڈ، علماء، اور ایڈمن)، کمیونٹی شراکت کی منظوری، اور مطالعاتی ٹولز شامل تھے۔ موجودہ ریپازٹری اب مکمل طور پر بغیر سرور HTML/IndexedDB ایپ کے طور پر کام کرتی ہے، جبکہ پرانی PHP فائلیں `archive/php-versions/` میں حوالے کے لیے محفوظ ہیں۔

</div>

</details>

---

## License & Contributing

Released under the [MIT License](LICENSE) — free for personal, educational, and commercial use. Contributions, bug reports, and pull requests are always welcome via GitHub Issues and Discussions.

<div align="center">

### Made for the Muslim Ummah

*"And We have certainly made the Qur'an easy for remembrance, so is there any who will remember?" — Al-Qamar 54:17*

<p dir="rtl">«اور بے شک ہم نے قرآن کو نصیحت حاصل کرنے کے لیے آسان کر دیا ہے، پس کیا کوئی نصیحت قبول کرنے والا ہے؟» — القمر ۵۴:۱۷</p>

</div>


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
