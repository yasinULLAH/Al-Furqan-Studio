# Nur Al-Quran Studio (Al-Furqan Studio) — Future Plan & Dataset Research

> Snapshot date: 2026-12-24
> Last progress update: 2026-12-25 (v1.0.40 / PWA cache v39)
> Scope: dataset sourcing, image optimization, production-readiness upgrades.
> All download/scrape speeds below were measured live from the dev machine
> (base first-byte latency here ≈ 1–2.5 s).

---

## 0. Progress Update — Shipped Since This Plan (2026-12-25)

Completed and documented in [`AUDIT_AND_CHANGELOG.md`](../AUDIT_AND_CHANGELOG.md):

- **40-language word-by-word packs + transliteration** (`data/wbw/`, 42 files, IndexedDB `wbw_langs`, searchable language picker) — the “More languages (word-by-word)” item is now done for 40 languages.
- **Maktaba Jibreel Tafsir Hub** (30 tafsirs + 25 translations, 671 chunks) and **Dua Collections** (81 Quranic Duas, 76 Masnoon Adhkar, Hisn al-Hasin 256 chapters / 359 pages).
- **Digital Tasbih 2.0** — SVG progress ring, WebAudio click sound toggle, custom dhikr phrase and target count.
- **Quran Viewer UX** — Surah Progress & Daily Ayah ribbon, audio seek scrubber with time labels, touch swipe navigation, recent search history chips, floating Back-to-Top button.
- **Material 3 phone & tablet layouts** — adaptive grids, bottom-sheet modals, larger Arabic text, accessible focus outlines.
- **Distribution** — signed dual Android APKs (bundled + live) + portable Windows EXE from one CI pipeline, permanent release keystore, generated release notes and `SHA256SUMS.txt`.
- **Dataset publishing** — automatic Kaggle + Google Drive mirroring with compressed archives and incremental manifests.
- **Offline builds** — both native wrappers bundle the `.AM` corpus, Maktaba pack, WBW packs, local JS libraries, and Google Fonts.

Still open from the P0 list below: self-hosted CDN assets with SRI for the web PWA, end-to-end sync encryption, CSP/security hardening, data QA automation, and a per-dataset license/attribution screen inside the app.

---

## 1. Completed: 604-Page Mushaf Images Optimization

Location: `docs/media/quran-images/`

| | Before (PNG) | After (WebP lossless) |
|---|---|---|
| Files | 604 | 604 |
| Total size | **71.76 MB** | **51.58 MB** |
| Saved | — | **28.1% (−20.2 MB)** |
| Avg / file | 121.7 KB | 87.4 KB |
| Resolution | 1024×1656 (page 1: 957×749) | identical (verified 604/604) |

- Converted to **lossless WebP** (`quality=80, method=6`) so Arabic text stays razor sharp.
- PNG originals removed (recoverable from git history).
- These pages use only 9–11 colors each, which is why lossy codecs behaved poorly.

**Codec test results (rejected options):**

| Option | Avg size | Encode time (est. 604) | Verdict |
|---|---|---|---|
| Lossless WebP m6 | 84.3 KB | 5.8 min | ✅ Chosen |
| Lossy WebP q92 m6 | 219.6 KB | 11.9 min | ❌ Bigger than PNG |
| Lossy WebP q75 m4 | 152.8 KB | 7.7 min | ❌ Still bigger, lossy |
| Lossy AVIF q50 s6 | 85.0 KB | 22.8 min | ❌ Blurs text, only 10% smaller |
| Lossless AVIF s6 | 97.7 KB | 18.0 min | ❌ Worse than WebP, 3× slower |
| PNG optimize | 147.1 KB | 8.2 min | ❌ Worse |

Note: `docs/media/quran-images/` is not referenced by the active `index.html`; if it is ever wired in, use `.webp`.

---

## 2. Dataset Sources — Live Test Results

### 2.1 Ranking (free + fastest + easiest)

| Rank | Source | What was measured | Verdict |
|---|---|---|---|
| 1 | **Tanzil.net** (`tanzil.net/trans/...`) | 230 translation/tafsir files, no login/key; files 0.85–1.4 MB; 5 files fetched in ~5–10 s (130–460 KB/s) | Best for translations — plain text, zero friction |
| 2 | **Quran.com API v4 translations** | 126 translations / 69 languages; whole Quran in 1 call: 1.09 MB in 1.25 s (~870 KB/s), 1.56 MB in 1.17 s (~1.3 MB/s) | Fastest bulk text source |
| 3 | **Hadith API** (`fawazahmed0/hadith-api` via jsDelivr) | 2.8–6.8 MB/s; Arabic Bukhari 1.33 MB in 1.8 s, English Bukhari 1.06 MB in 0.7 s; **Unlicense** | Fastest overall; great bonus dataset |
| 4 | **mp3quran.net API** | 246 reciters list (~163 KB, ~3 s); sample audio 818 KB in 3.2 s (~250 KB/s); no auth | Good for audio / per-surah downloads |
| 5 | **IslamicNetwork CDN / EveryAyah** | Both working, no auth, ~100–250 KB/s; Surah 2 (119 MB) ≈ 8 min | Already integrated — keep for recitation audio |
| 6 | **QUL** (`qul.tarteel.ai`) | Richest catalogue but downloads require free sign-in (direct link → 302 login). JSON/SQLite zips (e.g. Ibn Kathir EN 3.7 MB JSON / 3.86 MB SQLite); repo MIT | Best catalogue; needs account |
| 7 | **Quranic Arabic Corpus** | Download needs email form; GPL, “verbatim only” + attribution | Already in repo — just integrate |
| 8 | **KFQPC / Quran Complex** | Site reachable (~157 KB/s), no quick API endpoint found | Skip for now |

### 2.2 Blocked / not worth scraping (tested)

| Source | Test result |
|---|---|
| QuranWBW API | `403` without API key; no open bulk endpoint found |
| Sunnah.com API | `403` (needs approved API key) |
| Quran.com public tafsir endpoints | `200` but empty arrays; likely moved to Quran Foundation OAuth |
| Quran.com chapter audio | Works (`download.quranicaudio.com`), ~170 KB/s |
| OpenITI | Repo reachable, but release API returned 0 releases; bulk not quick |
| Lane's Lexicon site | SSL error |

### 2.3 Endpoint notes (verified)

- Quran.com full translation:
  `GET https://api.quran.com/api/v4/quran/translations/{translation_id}?chapter_number={n}`
  (or omit `chapter_number` for the whole Quran in one response).
- Quran.com resource lists:
  `/resources/translations`, `/resources/tafsirs`, `/resources/chapter_reciters`.
- Quran.com chapter audio: `/chapter_reciters/{id}/{chapter}` → returns `audio_url`.
- Tanzil direct text: `https://tanzil.net/trans/{edition}` (e.g. `en.sahih`, `ur.jalandhry`).
- Hadith: `https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/{edition}.json`.
- mp3quran: `https://mp3quran.net/api/v3/reciters?language=eng`.
- QUL: download link is `…/resources/{category}/{slug}/download/{fileId}` but redirects to sign-in.

### 2.4 Licensing checklist (before bundling)

- **Tanzil**: attribution required; check per-translation license.
- **QUL**: repo MIT, but **each resource may have its own license** — record it.
- **Quran.com API**: follow Quran Foundation API terms; translations/tafsirs may be copyrighted.
- **Quranic Arabic Corpus**: GPL, verbatim only, must credit + link `corpus.quran.com`.
- **hadith-api**: Unlicense (public domain).
- **mp3quran / recitations**: verify reciter distribution terms for offline bundling.

---

## 3. Datasets To Add (Priority Order)

| Priority | Dataset | Adds | How to get |
|---|---|---|---|
| ⭐ High | **Quranic Arabic Corpus morphology** | Word → root, POS, grammar, syntax on tap | Already local: `data/datasets/quranic-corpus-morphology-0.4.txt` |
| ⭐ High | **Scraped Tajweed HTML** | Real Tajweed coloring instead of regex guessing | Already local: `data/tajweed_data/` (6,200 files) |
| ⭐ High | **Quran.com translations (126) or Tanzil (230)** | Hindi, Indonesian, Turkish, French, more English/Urdu etc. | API / direct text |
| ⭐ High | **QUL tafsirs** (English: Ibn Kathir, Maarif, Tazkirul Quran; Arabic: Tabari, Qurtubi, Jalalayn, Sa'di) | Fill English/Arabic tafsir gap | QUL (free account), JSON/SQLite zip |
| High | **Hadith API editions** | Link tafsir/ayah to hadith | jsDelivr JSON |
| Medium | **Tanzil metadata** (`quran-data.xml`) | Juz/hizb/page/manzil metadata, sajdah | Already local |
| Medium | **99 Names of Allah + adhkar** | Expand Duas module | QUL / public collections |
| Medium | **Audio + ayah timings** | Offline surah audio + accurate highlight/auto-scroll | QUL timings, mp3quran, EveryAyah, IslamicNetwork |
| Medium | **Asbab al-Nuzul / Seerah / Quran dictionary** | Study context, full root lexicon (~1,600 roots) | QUL, OpenITI, public-domain texts |
| Low | **More languages (word-by-word)** | Word-by-word for Hindi/Bengali/Indonesian etc. | ✅ Done in v35–v38: 40 languages + transliteration in `data/wbw/` (see Progress Update above) |

**Zero-download wins already sitting in the repo:**
- `data/datasets/quranic-corpus-morphology-0.4.txt`
- `data/tajweed_data/` (6,200 HTML files)
- `docs/media/quran-images/` (now 604 WebP)
- `data/datasets/quran-data.xml`, `ur.kanzuliman.txt`, `ur.qadri.txt`

---

## 4. Production-Readiness Plan

### 🔴 P0 — Must fix before calling it production

- [ ] **True offline**: self-host/vendor all CDN assets (`vis-network`, `gun`, `mqtt`, `peerjs`, `qrcode`, `html5-qrcode`, `html2pdf`, Google Fonts, onlinewebfonts); add SRI hashes; precache in Service Worker.
- [ ] **Sync privacy**: end-to-end encrypt sync payloads (WebCrypto AES-GCM from room passphrase); remove dead Gun relay (`gun-manhattan.herokuapp.com`); never rely on room code alone for privacy.
- [ ] **Security**: add CSP meta, sanitize all imported JSON, audit `innerHTML`, no `eval`, strict backup schema validation.
- [ ] **Data QA automation**: script verifying 114 surahs, 6,236 ayahs, 30 juz, 604 pages, per-ayah source coverage, no duplicates/missing.
- [ ] **Fix known metadata bugs**: e.g. Sindhi `t2757` is tagged `ur` in the Maktaba manifest.
- [ ] **License & attribution file**: per-dataset license, source link, shown in app “Data Sources” screen.

### 🟠 P1 — Engineering quality

- [ ] **Split the monolith**: 17.6k-line `index.html` → source modules + build step (esbuild/Vite) to single-file output.
- [ ] **Tests + CI**: Vitest for Arabic normalization, SRS dates, Khatam/goal math, CRDT merge/tombstones, import/export; CI lint + data validation + Lighthouse PWA audit.
- [ ] **IndexedDB migrations** + storage quota handling (`navigator.storage.persist()`, estimate, eviction warning).
- [ ] **Performance**: Web Worker for normalization/search; virtualize long lists; gzip/brotli JSON chunks; lazy-load Maktaba per book/surah; 403 MB Maktaba on GitHub Pages is too heavy.
- [ ] **Repo hygiene**: move `archive/`, ~600 MB `data/`, DB dumps, screenshots out of git (Releases / Git LFS / separate data repo).

### 🟢 P2 — Product upgrades

- [ ] **Offline audio**: download surah per Qari into Cache Storage; ayah timing JSON for exact highlight + auto-scroll.
- [ ] **Hifz 3.0**: FSRS algorithm instead of fixed intervals; range repeat; on-device recitation check (vosk already present in `tools/vosk`).
- [ ] **Study engine**: tap word → morphology (root/POS/grammar); related ayat by root/theme; asbab al-nuzul; tafsir ↔ hadith cross-refs; shareable deep links.
- [ ] **More languages**: add Hindi, Indonesian, Turkish, French translations + word-by-word; fix language labels.
- [ ] **Accessibility & UX**: ARIA labels, modal focus trap, contrast, reduced-motion, mobile touch targets.
- [ ] **Distribution**: keep signed APK/EXE pipeline; optional Play Store TWA; privacy policy; in-app “What’s new”; opt-in diagnostics export.

---

## 5. Suggested Execution Order

1. P0: self-host assets, sync encryption, security hardening, data QA script.
2. Integrate existing local data: morphology on-tap, real Tajweed, `quran-data.xml`.
3. Build dataset importer scripts (`tools/scripts/build_*.py`) using existing manifest+chunks pattern:
   - translations from Quran.com API / Tanzil
   - tafsirs from QUL (free account)
   - hadiths from hadith-api
4. Split monolith + add tests/CI.
5. Offline audio with timings.
6. Product upgrades (Hifz 3.0, study engine, languages, accessibility).

---

## 6. Quick Reference: Don’t Waste Time On

- ❌ Scraping **Sunnah.com** (403 / API key approval).
- ❌ **QuranWBW API** (403 without key, no open bulk path found).
- ❌ **Quran.com public tafsir endpoints** (return empty; use QUL or OAuth).
- ❌ **OpenITI / Lane’s Lexicon** for quick wins (slow / SSL error).
- ❌ **Lossy AVIF/WebP** for the Mushaf page images (palette-light pages; hurts text and often larger).
- ❌ Bundling full **Quran audio** (~1+ GB per reciter) — stream + optional per-surah offline download instead.
