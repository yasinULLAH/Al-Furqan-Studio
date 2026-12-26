# Maktaba Jibreel Modules — User & Maintenance Manual

Two new research modules were added to **Nur Al-Quran Studio**, both fed by the
[Maktaba Jibreel](https://github.com/yasinULLAH/Maktaba-Jibreel-Andriod-Version-With-Books-and-info) archive.

| Module | What it adds | Source dataset | Generated pack |
| :--- | :--- | :--- | :--- |
| **Tafsir Hub** | 42 ayah-aligned tafsirs + 40 translations, surah-wide tafsir search, offline caching | `quran_dataset/quran_parallel.jsonl` | `data/maktaba/quran/` |
| **Dua Collections** | Hisn al-Hasin chaptered book (256 chapters / 359 pages) + 76 structured masnoon adhkar | `duas_dataset/duas_books.jsonl` (books 3959, 5199) | `data/maktaba/duas/duas.json` |

---

## Download the app (includes this whole Tafsir pack offline)

| Download | Link |
| :--- | :--- |
| Live APK (recommended, self-updating) | [`Al-Furqan-Studio-live.apk`](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest/download/Al-Furqan-Studio-live.apk) |
| Offline APK (whole pack inside the file) | [`Al-Furqan-Studio-offline.apk`](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest/download/Al-Furqan-Studio-offline.apk) |
| Portable Windows EXE | [`Al-Furqan-Studio-portable.exe`](https://github.com/yasinULLAH/Al-Furqan-Studio/releases/latest/download/Al-Furqan-Studio-portable.exe) |
| Web / PWA | <https://yasinullah.github.io/Al-Furqan-Studio/> |

The bundled APK/EXE carry all 671 `data/maktaba/` chunks and `duas.json`, so both modules work with no
internet at all. Install/update/troubleshooting notes: [`../DOWNLOAD_AND_INSTALL.md`](../DOWNLOAD_AND_INSTALL.md).

---

## 1. Where to find it in the app

**Tafsir Hub**
- Sidebar → *Study & Read* → **📚 Tafsir Hub**
- Quran Viewer header → **📚 Tafsir Hub** button
- Any ayah → ⚙️ actions → **📚** (opens the hub on that exact ayah)
- Command palette (`Ctrl + K`) → "Tafsir Hub (Maktaba Jibreel)"
- `data.json`-free deep link: the hub follows `#surah:ayah` on load

**Dua Collections**
- Quran Viewer header → **🤲 Duas** → tabs: `Quranic Duas (81)` · `Masnoon Adhkar` · `Hisn al-Hasin`
- Command palette → "Dua Collections (Hisn al-Hasin & Adhkar)"

---

## 2. Using the Tafsir Hub

1. Pick a **Surah** and **Ayah** (or use `← Prev` / `Next →`).
2. Pick a **Tafsir / Translation Source** — the list is grouped into *30 Tafsirs* and *25 Translations*.
3. The ayah card shows the Arabic, the viewer's current translation, and quick actions:
   - `📋 Copy All` — Arabic + translation + selected tafsir
   - `✍️ My Tafsir` — jumps into your Personal Tafsir builder for that ayah
   - `Open in Viewer →` — returns to the main reader
4. **🧾 All Tafsirs** expands every tafsir *and* translation aligned to that ayah in one scrollable page.
5. **Search Surah** searches the entire tafsir text of the current surah (all sources, or only the selected one) with highlighted snippets; click a result to jump straight to that ayah.
6. **⬇ Save Surah** caches every ayah range of that surah into IndexedDB so it works with no network.
7. **🧹 Clear Cache** (hub header or *Data Management → Maktaba Jibreel Library Cache*) frees the cached corpus.

### Using Maktaba translations as the main translation
Open the Quran Viewer's **Translation** dropdown — the last group is
**Maktaba Jibreel — 40 Translations**. Pick any of them and the normal single/continuous
viewer, copies, exports and games use that text. Your choice is saved.

---

## 3. Data layout

```text
data/maktaba/quran/
├── manifest.json          # sources + per-surah chunk index (29 KB, committed)
└── chunks/
    ├── 001_01.json        # {"s":1,"id":"001_01","from":1,"to":7,
    └── ...                #  "ay":{"1":{"t":{"t2990":"…"},"f":{"f3023":"…"}}}}
```

- 671 chunk files, ~403 MB, each ≤ ~450 k characters of ayah payload.
- `data/maktaba/quran_ext/` is an extension pack with the same 671 chunk ids (~65 MB) and its own `manifest.json`. It carries 27 extra sources (ids `tx_*` translations, `fx_*` tafsirs) built from `quran_mufti_taqi_usmani_multilingual_all_csvs/00_MASTER_…csv`. At runtime the app merges each extension chunk into the matching base chunk and caches it in `mj_quran` under the id `x<chunkId>`. If the extension pack is missing the hub simply shows the base sources.
- `t*` ids are translations, `f*` ids are tafsirs (same book id can exist as both).
- `ay["0"]` is the basmala record for surahs that have one.
- The app loads only the chunk containing the current ayah, keeps ~14 chunks in memory,
  and mirrors every chunk into IndexedDB store **`mj_quran`** (keyed by chunk id).

```text
data/maktaba/duas/duas.json   # ~0.9 MB, cached in IndexedDB store mj_duas
{
  "collections": [
    { "id":"adhkar", "kind":"entries", "sections":[…],
      "entries":[{"n":1,"section":"…","title":"…","ar":"…","ur":"…","virtue":"…","repeat":"…","page":10}] },
    { "id":"hisn", "kind":"book", "toc":[{"h":"…","p":77}], "pages":[{"p":77,"t":"…"}] }
  ]
}
```

Hisn al-Hasin pages use two markers that the app converts after escaping:
`[[AR]]…[[/AR]]` → Arabic block, `[[H]]…[[/H]]` → heading.

---

## 4. Regenerating the packs

The builder scripts read the Maktaba Jibreel repo, which is expected next to this
project (`../Maktaba Jibreel Andriod Version With Books and info`). Use `--source` otherwise.

```bash
# Tafsir Hub (30 tafsirs + 25 translations)
python tools/scripts/build_maktaba_tafsir_data.py
python tools/scripts/build_maktaba_tafsir_data.py --max-chars 300000   # smaller chunks

# Multilingual extension pack (12 tafsirs + 15 translations); re-run after every base rebuild
python tools/scripts/build_maktaba_ext_data.py

# Duas (Hisn al-Hasin + masnoon adhkar)
python tools/scripts/build_maktaba_duas_data.py
```

Both scripts are standard-library only, print a summary, and are safe to re-run
(the tafsir builder rewrites the whole pack; the duas builder rewrites one file).

---

## 5. Publishing note

`data/maktaba/quran/chunks/` is **committed to the repository** (671 files, ~403 MB) so the hosted
PWA and GitHub Pages have the complete Tafsir corpus without an extra host. `data/maktaba/quran/manifest.json`
(29 KB) stays next to it so the app always knows which sources exist.

If the repository size becomes a problem, you can still move the chunks elsewhere — choose one of these:

| Option | Notes |
| :--- | :--- |
| Git LFS | `git lfs track "data/maktaba/quran/chunks/*.json"`, mind LFS bandwidth quotas |
| GitHub Release asset | Zip the folder and attach it to a release; unzip next to `index.html` |
| Your own server | Serve `data/maktaba/` from the same origin — no CORS needed |
| Curated subset | Keep only the tafsirs you need by editing `TAFSIR_ORDER`/`TAFSIR_LABELS` in the builder |

The app degrades gracefully when the pack is absent: it shows a clear message and the
regeneration command instead of breaking. The Service Worker also skips `/data/maktaba/` so chunks
are cached only in IndexedDB (`mj_quran`) and not stored twice.

---

## 5b. Recent app additions that touch this pack (v1.0.40)

- The unified Duas modal now includes the **📿 Digital Tasbih 2.0** tab (progress ring, presets, sound toggle, custom phrase/target) alongside `Quranic Duas (81)`, `Masnoon Adhkar`, and `Hisn al-Hasin`.
- On phones the Duas modal tab bar scrolls horizontally and the modal uses a bottom-sheet layout; the Tafsir Hub toolbar has a dedicated phone/tablet grid.
- The Tafsir Hub toolbar and comparison tools are unchanged in behaviour; see [`../../README.md`](../../README.md) for the 40-language word-by-word packs and other v39 additions.

---

## 6. Verified locally

- All 114 surahs are fully covered by the chunk index (ayah 1 → last ayah, no gaps).
- 55 sources (25 translations + 30 tafsirs); every source id used inside a chunk
  exists in `manifest.json`.
- `manifest.json` + `duas.json` parse cleanly; the app's inline script passes
  `node --check`.
- Pre-existing data bug fixed: `surahAyahCounts` was short by 3 ayahs
  (Surah 95 / At-Tin reported 5 ayahs instead of 8). The table now sums to 6,236.
