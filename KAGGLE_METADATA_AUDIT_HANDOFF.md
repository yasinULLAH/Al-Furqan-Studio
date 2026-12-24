# Kaggle Metadata Audit — Handoff for Gemini

**Date:** 2026-12-23  
**Account:** `yasinullah`  
**Repo:** `C:\phpserver\www\Al-Furqan-Studio-new`  
**Status:** Work stopped on request. No Git commits or pushes were made.

---

## 1. Original Request / Prompt (reconstructed)

The user asked to:

1. Publish the `Al-Furqan-Studio-new` datasets via GitHub Actions to **Kaggle** and **Google Drive**.
2. After publishing, **audit all `yasinullah` Kaggle datasets** — not just the new ones — and fix incomplete or weak metadata.
3. Specifically fix:
   - Missing or broken **tags/keywords**
   - Missing or weak **descriptions**
   - Missing/broken **cover images / cover art**
   - Similar metadata gaps
4. Use the local Kaggle CLI/API.
5. Do **not** use browser/UI automation. Lightweight checks only.
6. Keep the existing publishing pipeline intact.
7. Do **not** change dataset privacy without approval.
8. Later instruction: **stop**, and put the prompt, completed work, and findings into an `.md` file for Gemini.

The existing publishing pipeline had already completed successfully before this metadata task:

- 3 themed Kaggle datasets:
  - `nur-al-quran-studio-core-corpus`
  - `maktaba-jibreel-quran-tafsirs-translations`
  - `nur-al-quran-studio-databases-tajweed`
- Google Drive mirror:
  - `gdrive:Al-Furqan-Studio-Datasets/`
- GitHub Actions run `51273327119` completed successfully.
- Google Drive mirror completed: 21 files, 170.84 MiB, 3 `data.zip` archives plus root/dataset docs/metadata.

---

## 2. All Tasks — Status

| Task | Status |
|---|---|
| Audit all `yasinullah` Kaggle datasets | ✅ Done — 35 datasets audited |
| Download current metadata JSON for all datasets | ✅ Done |
| Identify missing/weak metadata | ✅ Done |
| Generate/fix cover images | ✅ Done for affected public datasets |
| Fix missing keywords on existing fatwa dataset | ✅ Done — `fatwa-mathabah-org` |
| Fix truncated fatwa title | ✅ Done — Banuri Town dataset |
| Add valid tags to the 3 new Al-Furqan datasets | ✅ Done |
| Add valid tags to Hadith Studio dataset | ✅ Done |
| Add `expectedUpdateFrequency` | ✅ Done for affected datasets |
| Add `userSpecifiedSources` | ✅ Done for affected datasets |
| Upload custom covers to 4 public datasets | ✅ Upload accepted; authoritative API shows custom covers |
| Enrich private `all-online-darul-ifta-scrapped-data` | ✅ Done — subtitle, description, keywords, frequency, sources, cover upload accepted |
| Verify metadata via Kaggle API | ✅ Done |
| Verify public page `og:image` | ⚠️ Public HTML still shows cached default covers |
| Fix license mismatch on private dataset | ⏸ Not changed — needs user decision |
| Fix “Scrapped” → “Scraped” title typo | ⏸ Not changed — deliberately preserved |
| Update repo publishing scripts/docs | ⏸ Not done |
| Commit/push changes | ⏸ Not done |

---

## 3. Datasets Audited

All **35** `yasinullah` Kaggle datasets were audited.

Audit artifacts:

```text
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_meta_audit\<slug>\dataset-metadata.json
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_meta_audit\summary.json
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_meta_audit\parsed_summary.json
```

Summary of the audit:

- **30 fatwa datasets** already had:
  - Complete titles
  - Complete subtitles
  - Complete descriptions
  - Licenses
  - Update frequency
  - Source URLs
  - Keywords (except one)
  - Custom cover images
- Exceptions found:
  - `fatwa-mathabah-org` — missing keywords
  - `fatwa-jamia-uloom-islamia-banuri-town-karachi` — title truncated at 50 chars
  - 4 newer datasets — default Kaggle covers, no sources, `not specified` update frequency
  - `all-online-darul-ifta-scrapped-data` — private dataset with empty subtitle/description, no keywords, no custom cover, `not specified` frequency

---

## 4. Metadata Changes Applied

### 4.1 `fatwa-mathabah-org`

**Before:** no `keywords`.  
**After:** keywords added:

```json
[
  "religion and belief systems",
  "education",
  "nlp",
  "text",
  "json",
  "question answering",
  "english"
]
```

Kept:

- Title
- Subtitle
- Description
- License `CC-BY-NC-SA-4.0`
- `annually`
- Existing source URLs
- Existing cover image

**Cover preservation test:** the public cover URL and SHA-256 were identical before and after the metadata update. This proved that updating metadata without an `image` field preserves the existing cover.

Before/after cover snapshot:

```text
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_meta_fix\mathabah_before.json
```

- SHA-256: `fde9000acf13958f353385702f2cf81aa6c37234347bb9674e7018f546aa437a`
- Size: `189940` bytes
- Cover preserved: **yes**

---

### 4.2 `fatwa-jamia-uloom-islamia-banuri-town-karachi`

**Before:** title was truncated by the old publisher:

```text
Jamia Uloom-ul-Islamia Allama Muhammad Yousuf B...
```

**After:**

```text
Jamia Uloom-ul-Islamia Banuri Town
```

Everything else was preserved:

- Subtitle
- Description
- License
- Frequency
- Sources
- Keywords
- Cover

The full institution name remains intact in the description:

```text
Jamia Uloom-ul-Islamia Allama Muhammad Yousuf Banuri Town
```

---

### 4.3 `nur-al-quran-studio-core-corpus`

Added valid keywords:

```json
[
  "nlp",
  "text",
  "json",
  "languages",
  "religion and belief systems",
  "education",
  "question answering",
  "translation",
  "arabic",
  "urdu",
  "english",
  "bengali"
]
```

Added:

```json
{
  "expectedUpdateFrequency": "annually",
  "userSpecifiedSources": "https://github.com/yasinULLAH/Al-Furqan-Studio\nhttps://yasinullah.github.io/Al-Furqan-Studio/",
  "image": "dataset-cover-image.png"
}
```

Cover source used:

```text
C:\phpserver\www\Al-Furqan-Studio-new\docs\media\screenshots\01-quran-viewer-desktop.png
```

---

### 4.4 `maktaba-jibreel-quran-tafsirs-translations`

Added valid keywords:

```json
[
  "nlp",
  "text",
  "json",
  "languages",
  "religion and belief systems",
  "education",
  "question answering",
  "translation",
  "arabic",
  "urdu",
  "english",
  "multilingual"
]
```

Added the same `annually` frequency, Al-Furqan source URLs, and custom cover.

Cover source used:

```text
C:\phpserver\www\Al-Furqan-Studio-new\docs\media\screenshots\09-curated-quranic-duas.png
```

---

### 4.5 `nur-al-quran-studio-databases-tajweed`

Added valid keywords:

```json
[
  "nlp",
  "text",
  "json",
  "sql",
  "languages",
  "religion and belief systems",
  "education",
  "question answering",
  "translation",
  "arabic",
  "urdu",
  "english"
]
```

Added the same `annually` frequency, Al-Furqan source URLs, and custom cover.

Cover source used:

```text
C:\phpserver\www\Al-Furqan-Studio-new\docs\media\screenshots\02-mushaf-reader-holo-dark.png
```

---

### 4.6 `islamic-hadith-corpus-urdu-arabic-english`

Added valid keywords:

```json
[
  "nlp",
  "text",
  "json",
  "languages",
  "religion and belief systems",
  "education",
  "question answering",
  "translation",
  "arabic",
  "urdu",
  "english",
  "multilingual"
]
```

Added:

```json
{
  "expectedUpdateFrequency": "annually",
  "userSpecifiedSources": "https://github.com/yasinULLAH/Hadith-Studio\nhttps://yasinullah.github.io/Hadith-Studio/",
  "image": "dataset-cover-image.png"
}
```

Cover was generated from Hadith Studio metrics:

- 337,440 hadith
- 58 books
- 3,490 chapters
- 34,142 narrators
- 275,422 isnad trees
- AR / UR / EN
- JSONL / SQLite
- CC BY-NC-SA

---

### 4.7 `all-online-darul-ifta-scrapped-data`

This is a **private** dataset. Privacy was preserved:

```json
"isPrivate": true
```

New subtitle:

```text
41 Institutions · 887,874 Q&A records · JSON/JSONL + scrapers
```

New description includes:

- Dataset overview
- 41 institutions
- 887,874 completed Q&A/fatwa records
- 6.02 GB JSON + JSONL
- ~9.98 GB total archive / ~1,798 files
- Language breakdown
- Sect/fiqh breakdown
- Included scraper/status/log files
- Licensing/attribution/non-commercial terms
- Du'a request / salawat line

New keywords:

```json
[
  "nlp",
  "text",
  "json",
  "languages",
  "religion and belief systems",
  "education",
  "question answering",
  "research",
  "arabic",
  "urdu",
  "english",
  "hindi",
  "french",
  "indonesian",
  "turkish",
  "multilingual"
]
```

Added:

```json
{
  "expectedUpdateFrequency": "annually",
  "userSpecifiedSources": "https://github.com/yasinULLAH/Islamic-Fatwa-Corpus",
  "image": "dataset-cover-image.png"
}
```

Cover generated with:

- `887,874 Q&A RECORDS`
- `41 Institutions`
- `JSON / JSONL`
- `Scrapers & Status Files`
- Language badges

**Important unresolved point:** the dataset license still says `CC0-1.0`, while the README/description say the compilation is `CC BY-NC-SA 4.0` and the code is MIT. This was not changed because it is a legal metadata decision.

**Also preserved:** title still contains the original typo:

```text
All Online Darul Ifta Scrapped Data
```

The expected spelling would be “Scraped,” but it was left unchanged deliberately.

---

## 5. Cover Images and Generated Files

All generated covers are here:

```text
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_meta_fix\covers\
```

Files:

| File | Used For | Size |
|---|---|---|
| `core.png` | Core Quran corpus | 560×280 |
| `maktaba.png` | Maktaba Jibreel tafsirs/translations | 560×280 |
| `tajweed.png` | Databases & Tajweed pack | 560×280 |
| `hadith.png` | Hadith Studio corpus | 560×280 |
| `all_online.png` | Private all-online fatwa archive | 560×280 |

Cover generator:

```text
C:\Users\Yasin\AppData\Local\Temp\opencode\make_dataset_covers.py
```

It uses PIL and Windows fonts (`C:\Windows\Fonts\segoeui*.ttf`).

The three Al-Furqan screenshot covers were cropped from 1440×900 screenshots to a 2:1 ratio and resized to 560×280.

The Hadith and All-Online covers were generated in the same branded style as `C:\phpserver\www\Islamic-Fatwa-Corpus\scripts\kaggle_covers.py`:

- Gradient background
- Gold eight-point star pattern
- Central title card
- Metric pill
- Metadata lines
- Badge row

---

## 6. Metadata Update Script

Created at:

```text
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_meta_fix\apply_metadata.py
```

What it does:

1. Reads audited metadata from `%TEMP%\opencode\kaggle_meta_audit\<slug>\dataset-metadata.json`.
2. Keeps only fields accepted by Kaggle metadata update:
   - `title`
   - `subtitle`
   - `description`
   - `isPrivate`
   - `licenses`
   - `keywords`
   - `collaborators`
   - `data`
   - `resources`
   - `userSpecifiedSources`
   - `expectedUpdateFrequency`
3. Applies per-slug changes.
4. Copies the cover to the staging folder as `dataset-cover-image.png`.
5. Writes ASCII-escaped JSON.
6. Calls:

```powershell
kaggle datasets metadata --update -p <stage_dir> yasinullah/<slug>
```

7. Re-downloads metadata and verifies changed fields.

### Why ASCII-escaped JSON was necessary

The first update failed with:

```text
'charmap' codec can't decode byte 0x90 in position 1662: character maps to <undefined>
```

Cause: the Kaggle CLI on Windows opens `dataset-metadata.json` without an explicit encoding, so it uses cp1252 and fails on UTF-8 Arabic/em-dash content.

Fix used:

```python
json.dumps({"info": info}, ensure_ascii=True, indent=1)
```

This keeps the file ASCII-only while preserving Unicode values through `\uXXXX` escapes.

### Script usage

```powershell
python "$env:TEMP\opencode\kaggle_meta_fix\apply_metadata.py" --dry-run

python "$env:TEMP\opencode\kaggle_meta_fix\apply_metadata.py" `
  --only fatwa-mathabah-org
```

Then the remaining datasets were run one by one.

### Final command used for the remaining batch

```powershell
python "$env:TEMP\opencode\kaggle_meta_fix\apply_metadata.py" `
  --only fatwa-jamia-uloom-islamia-banuri-town-karachi `
  --only nur-al-quran-studio-core-corpus `
  --only maktaba-jibreel-quran-tafsirs-translations `
  --only nur-al-quran-studio-databases-tajweed `
  --only islamic-hadith-corpus-urdu-arabic-english `
  --only all-online-darul-ifta-scrapped-data
```

`nur-al-quran-studio-core-corpus` initially failed because of:

```text
The following keywords are invalid: "pashto"
```

The `pashto` tag was removed. The dataset was re-run and accepted. The language is still described in the subtitle/description.

---

## 7. Verification Results

### 7.1 Metadata API verification

Re-downloaded metadata confirms the new fields for all affected datasets.

Example verified values:

**Core corpus**

```text
keywords = languages, religion and belief systems, education, nlp, text, json,
           question answering, translation, arabic, bengali, english, urdu
expectedUpdateFrequency = annually
userSpecifiedSources = Al-Furqan repo + live app
```

**Maktaba**

```text
keywords = languages, religion and belief systems, education, nlp, text, json,
           question answering, translation, arabic, english, urdu, multilingual
expectedUpdateFrequency = annually
```

**Databases/Tajweed**

```text
keywords = languages, religion and belief systems, education, nlp, text, json,
           sql, question answering, translation, arabic, english, urdu
expectedUpdateFrequency = annually
```

**Hadith Studio**

```text
keywords = languages, religion and belief systems, education, nlp, text, json,
           question answering, translation, arabic, english, urdu, multilingual
expectedUpdateFrequency = annually
```

**Banuri Town**

```text
title = Jamia Uloom-ul-Islamia Banuri Town
```

**Mathabah**

```text
keywords = religion and belief systems, education, nlp, text, json,
           question answering, english
```

**All-online private**

```text
isPrivate = true
subtitle = 41 Institutions · 887,874 Q&A records · JSON/JSONL + scrapers
description length = 2360
keywords = 16 valid tags
expectedUpdateFrequency = annually
```

Verification metadata snapshots are here:

```text
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_meta_fix\verify_final\<slug>\dataset-metadata.json
```

### 7.2 Public page `og:image` check

Public Kaggle HTML still showed cached default covers at the time of stopping:

```text
.../default-backgrounds-90.png-26803815/dataset-card.png
.../default-backgrounds-18.png-26803815/dataset-card.png
.../default-backgrounds-5.png-26803815/dataset-card.png
.../default-backgrounds-22.png-26803815/dataset-card.png
```

However, the **authoritative Kaggle dataset-view API** shows custom thumbnails:

```text
https://www.kaggle.com/api/v1/datasets/view/yasinullah/nur-al-quran-studio-core-corpus
https://www.kaggle.com/api/v1/datasets/view/yasinullah/maktaba-jibreel-quran-tafsirs-translations
https://www.kaggle.com/api/v1/datasets/view/yasinullah/nur-al-quran-studio-databases-tajweed
https://www.kaggle.com/api/v1/datasets/view/yasinullah/islamic-hadith-corpus-urdu-arabic-english
```

Each now returns a custom `thumbnailImageUrl`, for example:

```text
https://storage.googleapis.com/kaggle-datasets-images/14711924/24828154/99d63e98baa1fe0545a0a133f6d6526a/dataset-thumbnail.png?t=2026-12-23-07-38-58
```

The URL path is the custom dataset image path, not a `default-backgrounds` path.

The card images were downloaded and confirmed to be **1200×1200**:

```text
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_meta_fix\cards\
```

Conclusion:

- The cover upload **worked**.
- Public HTML `og:image` is likely a **cache** issue.
- The card/thumbnail may take time to appear everywhere.

### 7.3 Tags shown by the dataset-view API

The view API shows the new tags even though the older list endpoint/page cache still showed old tags at first:

**Core corpus**

```text
education, text, nlp, religion and belief systems, english, languages, json,
question answering, arabic, translation, bengali, urdu
```

**Maktaba**

```text
education, text, nlp, religion and belief systems, english, languages, json,
question answering, arabic, translation, multilingual, urdu
```

**Databases/Tajweed**

```text
education, text, nlp, religion and belief systems, english, languages, sql,
json, question answering, arabic, translation, urdu
```

**Hadith Studio**

```text
education, text, nlp, religion and belief systems, english, languages, json,
question answering, arabic, translation, multilingual, urdu
```

---

## 8. Private Dataset Verification Limitation

`all-online-darul-ifta-scrapped-data` is private.

- Public URL returns **404**.
- Public `og:image` cannot be checked.
- `kaggle datasets metadata` works with the authenticated CLI.
- The metadata update was accepted and verified.
- The cover upload output showed `Upload successful`.
- The cover should be checked in the Kaggle UI while logged in as `yasinullah`.

---

## 9. Kaggle Tag Findings

Kaggle silently filters many keyword guesses. Valid tags observed and accepted include:

```text
nlp
text
json
sql
languages
religion and belief systems
education
question answering
translation
research
multilingual
arabic
urdu
english
bengali
hindi
french
indonesian
turkish
persian
punjabi
sindhi
malayalam
tamil
somali
swahili
spanish
german
```

Invalid or rejected tags encountered:

```text
pashto
quran
islam
islamic
tafsir
hadith
duas
fiqh
fatwa
adhkar
tajweed
sqlite
mysql
database
databases
csv
html
web scraping
scraping
```

Notes:

- `pashto` appeared in some search-derived tag lists but was rejected by the metadata-update API.
- `pushto` also appeared in a tag list but was not used after the `pashto` rejection.
- The Pashto language remains mentioned in the Core Quran dataset subtitle/description.
- Tags like `quran`, `tafsir`, `hadith`, etc. are **not** valid Kaggle taxonomy tags. Do not add them in future scripts.

---

## 10. Important Files / Paths

### Audit

```text
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_audit.py
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_summarize.py
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_meta_audit\
```

### Metadata fix

```text
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_meta_fix\apply_metadata.py
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_meta_fix\covers\
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_meta_fix\stage\
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_meta_fix\verify_final\
C:\Users\Yasin\AppData\Local\Temp\opencode\kaggle_meta_fix\cards\
C:\Users\Yasin\AppData\Local\Temp\opencode\make_dataset_covers.py
```

### Project

```text
C:\phpserver\www\Al-Furqan-Studio-new\scripts\publish_datasets.py
C:\phpserver\www\Al-Furqan-Studio-new\scripts\kaggle_manifest.json
C:\phpserver\www\Al-Furqan-Studio-new\docs\datasets\PUBLISHING.md
C:\phpserver\www\Al-Furqan-Studio-new\docs\datasets\DATA_TERMS.md
C:\phpserver\www\Al-Furqan-Studio-new\.github\workflows\publish-datasets.yml
C:\phpserver\www\Al-Furqan-Studio-new\docs\media\screenshots\
```

### Reference projects

```text
C:\phpserver\www\Islamic-Fatwa-Corpus\scripts\sync_kaggle.py
C:\phpserver\www\Islamic-Fatwa-Corpus\scripts\kaggle_covers.py
C:\phpserver\www\Islamic-Fatwa-Corpus\scripts\kaggle_manifest.json
```

---

## 11. Repo State

- Repo: `C:\phpserver\www\Al-Furqan-Studio-new`
- Remote: `https://github.com/yasinULLAH/Al-Furqan-Studio.git`
- Branch: `main`
- Remote HEAD before this task: `22786d1` (`perf: compress Drive dataset packages and show rclone progress`)
- Worktree was clean before the metadata task.
- **No repo files were modified for the metadata fix.**
- All metadata work was done through the Kaggle API and temporary scripts under `%TEMP%`.
- No commits and no pushes were made.

---

## 12. Open Issues / Decisions for Gemini

### 12.1 Public cover cache

The upload succeeded, and the API reports custom covers, but the public HTML `og:image` still pointed at default covers when work stopped.

Recommended next check:

1. Re-fetch the public dataset pages after some time.
2. If `og:image` still shows `default-backgrounds-*`, try:
   - Re-running `dataset_metadata_update` with the cover image.
   - Checking the Kaggle UI while logged in.
   - Waiting for Kaggle’s image/CDN cache.
3. Do **not** immediately create a new dataset version just to force the cover; verify the API/UI first.

### 12.2 Private dataset license mismatch

Current license:

```text
CC0-1.0
```

Description/README says:

```text
Code: MIT
Compilation: CC BY-NC-SA 4.0
Fatwa texts: respective institution copyright, non-commercial use
```

Recommendation:

- Ask the user before changing the Kaggle license field.
- If approved, change to `CC-BY-NC-SA-4.0` to match the rest of the corpus.

### 12.3 “Scrapped” typo

Current title:

```text
All Online Darul Ifta Scrapped Data
```

Possible correction:

```text
All Online Darul Ifta Scraped Data
```

Not changed without user approval because dataset titles can affect discoverability/links.

### 12.4 Future publishing pipeline improvements

`scripts/publish_datasets.py` currently sets metadata during create/version. It should be updated so future CI runs include:

- Valid Kaggle taxonomy keywords only
- `expectedUpdateFrequency`
- `userSpecifiedSources`
- Cover image upload via metadata update
- ASCII-safe metadata writing on Windows
- Tag validation before upload

Relevant code:

```text
C:\phpserver\www\Al-Furqan-Studio-new\scripts\publish_datasets.py
```

The current pipeline does **not** reliably set the cover image during `kaggle datasets create`/`version`. Kaggle ignores the image in create/version; only `dataset_metadata_update` forwarded `update_settings.image` successfully.

Recommended architecture:

1. Create/version the dataset as before.
2. Then run a second step:

```powershell
kaggle datasets metadata --update -p <stage_dir> yasinullah/<slug>
```

with `dataset-cover-image.png` and the desired metadata.

### 12.5 `sync_kaggle.py` Windows encoding

The Islamic-Fatwa-Corpus sync script also uses `kaggle` subprocesses. If it ever needs metadata updates on Windows, it should:

- Write metadata JSON with `ensure_ascii=True`, or
- Set `PYTHONUTF8=1` for the child process, or
- Avoid the CLI metadata reader and call the API with explicit UTF-8 file reading.

The failure observed:

```text
'charmap' codec can't decode byte 0x90 in position 1662
```

---

## 13. Suggested Next Steps for Gemini

1. Confirm the new custom covers appear in the Kaggle UI for the 4 public datasets.
2. Confirm the private dataset cover in the UI while logged in.
3. Decide whether to change the private dataset license to `CC-BY-NC-SA-4.0`.
4. Decide whether to fix the “Scrapped” typo.
5. Update `scripts/publish_datasets.py` and its metadata generation to include:
   - Valid tags
   - `expectedUpdateFrequency`
   - `userSpecifiedSources`
   - Cover upload via metadata update
6. Add a small validation function that checks tags against the known-valid set before publishing.
7. If repo changes are made, commit and push according to the user's Git rules.
8. Re-run the audit script after any pipeline change to ensure all 35 datasets still have complete metadata.

---

## 14. Quick Commands

### Re-download one dataset’s metadata

```powershell
kaggle datasets metadata -p "$env:TEMP\opencode\check" yasinullah/<slug>
```

### Update metadata from a prepared folder

```powershell
kaggle datasets metadata --update -p "$env:TEMP\opencode\kaggle_meta_fix\stage\<slug>" yasinullah/<slug>
```

### Check authoritative dataset view

```powershell
Invoke-RestMethod "https://www.kaggle.com/api/v1/datasets/view/yasinullah/nur-al-quran-studio-core-corpus"
```

### Run the full prepared fix again

```powershell
python "$env:TEMP\opencode\kaggle_meta_fix\apply_metadata.py"
```

Use `--dry-run` first.

---

## 15. Bottom Line

- The metadata audit covered **all 35 datasets**.
- **30 fatwa datasets** were already complete and only needed no changes.
- **7 datasets** were changed:
  - `fatwa-mathabah-org`
  - `fatwa-jamia-uloom-islamia-banuri-town-karachi`
  - `nur-al-quran-studio-core-corpus`
  - `maktaba-jibreel-quran-tafsirs-translations`
  - `nur-al-quran-studio-databases-tajweed`
  - `islamic-hadith-corpus-urdu-arabic-english`
  - `all-online-darul-ifta-scrapped-data`
- New keywords, descriptions, sources, update frequencies, and covers were accepted by Kaggle.
- Private status of the all-online dataset was preserved.
- Public HTML cover cache was the only verification lag at stop time.
- No repo changes, commits, or pushes were made.
