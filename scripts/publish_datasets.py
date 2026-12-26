#!/usr/bin/env python3
"""Stage and incrementally publish Nur Al-Quran Studio datasets.

The script builds three clean, public-facing dataset packages from the
repository data:

  * nur-al-quran-studio-core-corpus
  * maktaba-jibreel-quran-tafsirs-translations
  * nur-al-quran-studio-databases-tajweed

It tracks SHA-256 fingerprints in ``scripts/kaggle_manifest.json`` so repeated
GitHub Actions runs only upload datasets whose contents (data, docs, metadata,
or cover image) actually changed.

Usage:
    python scripts/publish_datasets.py --dry-run
    python scripts/publish_datasets.py --force
    python scripts/publish_datasets.py --dataset nur-al-quran-studio-core-corpus
    python scripts/publish_datasets.py --stage-only _stage
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST_PATH = os.path.join(ROOT, "scripts", "kaggle_manifest.json")
TERMS_PATH = os.path.join(ROOT, "docs", "datasets", "DATA_TERMS.md")
LICENSE_PATH = os.path.join(ROOT, "LICENSE")
STAGE_ROOT = os.path.join(ROOT, "_stage")
HASH_CHUNK = 4 * 1024 * 1024
REPO_URL = "https://github.com/yasinULLAH/Al-Furqan-Studio"
APP_URL = "https://yasinullah.github.io/Al-Furqan-Studio/"

CORE_DESCRIPTION = """# Nur Al-Quran Studio — Core Quran Corpus

Complete 114-surah Quran corpus used by the offline-first **Nur Al-Quran Studio (Al-Furqan Studio)** study application: **6,236 ayah records** with Arabic text paired with **Urdu, English, Bengali and Pashto** translations, a **77,429-row multilingual word-by-word dataset**, word position metadata, and a curated folder of 31 research/raw datasets.

## Contents (`data/`)

### `quran-corpus/` — Root application corpus

| File | Format | Lines / Size | Description |
| --- | --- | ---: | --- |
| `info.csv` | CSV manifest | 7 lines | Maps corpus keys to `.AM` files, languages and text direction |
| `data new.AM` | UTF-8 text | 6,236 ayahs · ~2.75 MB | Arabic + Urdu translation |
| `dataENG.AM` | UTF-8 text | 6,236 ayahs · ~2.40 MB | Arabic + English translation |
| `dataBNG.AM` | UTF-8 text | 6,236 ayahs · ~3.63 MB | Arabic + Bengali translation |
| `dataPS.AM` | UTF-8 text | 6,236 ayahs · ~2.62 MB | Arabic + Pashto translation |
| `data5 new.AM` | CSV | 77,430 lines · ~5.08 MB | Word-by-word meanings: `word_id, quran_text, ur_meaning, en_meaning, pashto_text` |
| `word2.AM` | CSV | 77,430 lines · ~1.16 MB | Word positions: `word_id, surah, ayah, word_position` (0-indexed) |

**Translation `.AM` line format (one ayah per line):**

```text
[ARABIC_AYAH] ترجمہ: [TRANSLATION][br/]س 001 آ 001
```

Each line uses ` ترجمہ: ` between the Arabic ayah and the translation, followed by a literal HTML line-break marker (`br/` tag) and the `س XXX آ YYY` surah/ayah reference. The `word_id` column links `data5 new.AM` and `word2.AM` to the ayah words.

### `research-datasets/` — 31 auxiliary & research files

Raw/intermediate datasets used during corpus construction, including:

- **Linguistic:** `quranic-corpus-morphology-0.4.txt` (Quranic Arabic Corpus morphology, ~6.3 MB)
- **Tanzil metadata:** `quran-data.xml`, `quran-data.js`
- **Urdu translations:** `ur.kanzuliman.txt` (Kanzul Iman), `ur.qadri.txt` (Tahir-ul-Qadri)
- **Tabular exports:** `holy_quran_dataset.csv/.xlsx`, `quran_words.csv`, `data4.csv/.xlsx`, `data5*.csv`, `data7.csv`, `dataps.csv/.xlsx`, `word2.csv`
- **Legacy `.AM` snapshots:** `data.AM`, `data2.AM`, `data3.AM`, `data4.AM`, `data5.AM`, `data6.AM`, `word.AM`, and other intermediate variants

## Intended Uses

- Quranic NLP, text alignment, word-by-word translation and morphology research
- Search / RAG pipelines, educational applications and offline Quran readers
- Multilingual translation studies (Arabic to Urdu / English / Bengali / Pashto)

## Compatibility

The `quran-corpus/` files keep their original names and formats so they can be imported directly into the **Nur Al-Quran Studio** offline study suite (Data Management to offline `.AM` corpus importer).

- **Live application:** https://yasinullah.github.io/Al-Furqan-Studio/
- **Source repository:** https://github.com/yasinULLAH/Al-Furqan-Studio
"""

MAKTABA_DESCRIPTION = """# Maktaba Jibreel — Quran Tafsirs, Translations & Duas Pack

A ready-to-use Quranic research pack generated from the **Maktaba Jibreel** collection for **Nur Al-Quran Studio (Al-Furqan Studio)**. It contains **25 complete Quran translations**, **30 classical and modern tafsirs**, ayah-aligned into **671 JSON chunk files**, plus a curated **Duas & Adhkar** collection.

## Key Numbers

| Metric | Value |
| --- | ---: |
| Ayah records | 6,348 (6,236 ayahs + 112 basmala records) |
| Sources | 55 (25 translations `t*` + 30 tafsirs `f*`) |
| Chunk files | 671 JSON files (`001_01.json` … `114_01.json`) |
| Chunk pack size | ~403 MB |
| Duas & Adhkar entries | 76 masnoon adhkar + 256 chapter TOC / 359 pages (Hisn al-Hasin) |
| Default translation | `t2990` — Fateh Muhammad Jalandhari (Urdu) |
| Default tafsir | `f3023` — Tafsir Ibn Kathir (Urdu) |

## Contents (`data/`)

### `maktaba/quran/manifest.json`

Source catalog and per-surah chunk map:

- `sources`: 25 translations (`t2990`, `t2993`, `t3000`, `t2992`, `t3025`, `t3022`, `t3030`, …) and 30 tafsirs (`f3023` Ibn Kathir, `f3021` Ma'arif al-Quran, `f3048` Asan Quran, `f3031` Bayan al-Quran, `f3024` Mazhari, `f3067` Qurtubi, `f4177` Baghawi, `f4169` Mufradat al-Quran, …) with labels, languages and source book IDs
- `surahs`: maps each surah (`1`–`114`) to `[fromAyah, toAyah, chunkId]` entries
- `maxChunkChars`: `450000`

### `maktaba/quran/chunks/`

671 UTF-8 JSON files (`001_01.json` … `114_01.json`) with this schema:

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

- `s`: surah number, `from` / `to`: ayah range
- `ay`: object keyed by ayah number; each ayah has `t` (translations keyed by `t*` source ID) and `f` (tafsirs keyed by `f*` source ID)

### `maktaba/duas/duas.json`

- **Masnoon Adhkar** (book `5199`): 76 entries with `section`, `title`, `ar`, `ur`, `virtue`, `repeat`, `page`
- **Hisn al-Hasin** (book `3959`): 256 chapter table-of-contents entries and 359 page records

## Intended Uses

- Multi-tafsir Quran study apps, parallel translation viewers, comparative exegesis research
- Islamic RAG / question-answering systems, search indexing and corpus analysis
- Offline-first PWA / mobile datasets (chunked layout keeps individual files small)

## Attribution

Tafsir and translation texts originate from [Maktaba Jibreel](https://github.com/yasinULLAH/Maktaba-Jibreel-Andriod-Version-With-Books-and-info) and remain the property of their respective authors, translators and publishers. Compilation and packaging by **Nur Al-Quran Studio** is provided for non-commercial educational and research use.

- **Live application:** https://yasinullah.github.io/Al-Furqan-Studio/
- **Source repository:** https://github.com/yasinULLAH/Al-Furqan-Studio
"""

LEGACY_DESCRIPTION = """# Nur Al-Quran Studio — Legacy Databases, SQL Backups & Tajweed Pack

Historical database exports, raw scraped Tajweed HTML and archive snapshots from the **Nur Al-Quran Studio (Al-Furqan Studio)** project. Useful for data archaeology, schema comparison, migration studies and offline Quran tooling.

## Contents (`data/`)

### `databases/` — 17 SQLite / DB Browser files (~70 MB)

Fourteen SQLite databases (plus DB Browser `.sqbpro` project files and one journal file) from earlier iterations of the suite, including:

| File | Tables / Records (selected) |
| --- | --- |
| `quran4.db` | `ayahs(12472)`, `hifz_progress(10)`, `quran_word_text(77429)`, `word_meta(77430)`, `words(77430)`, `tafsir(4)`, `users(3)` |
| `quran_study_hub.sqlite` | `ayah_word_mapping(77429)`, `word_dictionary(77429)`, `surahs(114)`, `users(1)` |
| `database.sqlite` | `quran_ayahs(6236)`, `word_translations(20998)`, `users(1)` |
| `quran_study.sqlite` | `ayahs(6236)`, `translations(18708)`, `word_metadata(77429)`, `users(1)` |
| `quran_studio.db` | `ayahs(6236)`, `word_meanings(77430)`, `word_metadata(77430)`, `users(1)` |
| `quran_study_hub9.db` | `ayah_word_mapping(77429)`, `word_dictionary(77430)`, `users(2)` |
| `quran_study5.sqlite` | `ayah_word_mapping(77429)`, `word_dictionary(77430)`, `users(2)` |
| `quran_hub2.db` | `word_dictionary(9214)`, `users(1)` |
| plus `quran_study_hub3.sqlite`, `quran_study_backup*.sqlite`, `quran_study2.sqlite`, `quran_study_hub2.sqlite`, `quran_app.sqlite`, `quran_hub.db` | Empty / small legacy schemas |

### `sql-backups/` — 2 MySQL SQL dumps (~45 MB)

- `nur_ul_quran_studio_db-db_2025-08-24 for index.php.sql` — 13-table schema with goals, hifz, quran_ayahs, recitations, root_words, settings, tafsir, theme_ayahs, themes, users, word_metadata, word_translations
- `quran_study_hub_backup_2025-05-25_11-27-54 for index5.php pre populated with all data.sql` — pre-populated backup with ayah themes, word mapping, hifz tracking, notes, tafsirs, themes and word dictionary

### `tajweed-html/` — 6,200 Tajweed HTML files (~3.5 MB)

Files named `{surah}/{ayah}.html` (114 surah folders) scraped from `api.quran.com/api/v4/quran/verses/uthmani_tajweed`, using `tajweed` span elements (`class="..."`) and an `end` span ayah marker. 6,200 of 6,236 ayahs are present (36 ayahs missing across 9 surahs: 96, 98, 100, 104, 107, 109, 111, 113, 114).

### `archive-uploads/` — 2 legacy `.AM` snapshots (~5.1 MB)

- `data2.AM`, `data5.AM` — earlier corpus snapshots retained from legacy upload folders

## Intended Uses

- Schema migration, data lineage and comparative database research
- Building or testing Quran study applications with SQLite / MySQL
- Tajweed markup parsing experiments and HTML/JSON conversion pipelines

## Notes

- These are **legacy** datasets. The current **Nur Al-Quran Studio** app (`index.html`) is 100% client-side (IndexedDB) and does not require MySQL or SQLite.
- Column names, table sets and data completeness vary between database files; inspect each schema before use.

- **Live application:** https://yasinullah.github.io/Al-Furqan-Studio/
- **Source repository:** https://github.com/yasinULLAH/Al-Furqan-Studio
"""

DATASETS = [
    {
        "slug": "nur-al-quran-studio-core-corpus",
        "title": "Nur Al-Quran Studio Core Quran Corpus",
        "subtitle": "6,236 Ayahs, 4 Translations & 77,429 Word-by-Word Records (AR/UR/EN/BN/PS)",
        "description": CORE_DESCRIPTION,
        "keywords": [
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
            "bengali",
            "multilingual",
        ],
        "expectedUpdateFrequency": "annually",
        "userSpecifiedSources": "%s\n%s" % (REPO_URL, APP_URL),
        "cover": "docs/media/dataset-covers/nur-al-quran-studio-core-corpus.png",
        "resources": [
            {
                "path": "data/quran-corpus/info.csv",
                "description": "Manifest mapping corpus keys to .AM files, languages, and text directions.",
            },
            {
                "path": "data/quran-corpus/data new.AM",
                "description": "6,236 Quran ayahs in Arabic paired with Urdu translation.",
            },
            {
                "path": "data/quran-corpus/dataENG.AM",
                "description": "6,236 Quran ayahs in Arabic paired with English translation.",
            },
            {
                "path": "data/quran-corpus/dataBNG.AM",
                "description": "6,236 Quran ayahs in Arabic paired with Bengali translation.",
            },
            {
                "path": "data/quran-corpus/dataPS.AM",
                "description": "6,236 Quran ayahs in Arabic paired with Pashto translation.",
            },
            {
                "path": "data/quran-corpus/data5 new.AM",
                "description": "77,429 word-by-word Quran records with Arabic, Urdu, English, and Pashto meanings.",
            },
            {
                "path": "data/quran-corpus/word2.AM",
                "description": "77,429 word position records mapping word_id to surah, ayah, and 0-indexed position.",
            },
        ],
        "includes": [
            ("info.csv", "data/quran-corpus/info.csv"),
            ("data new.AM", "data/quran-corpus/data new.AM"),
            ("dataENG.AM", "data/quran-corpus/dataENG.AM"),
            ("dataBNG.AM", "data/quran-corpus/dataBNG.AM"),
            ("dataPS.AM", "data/quran-corpus/dataPS.AM"),
            ("data5 new.AM", "data/quran-corpus/data5 new.AM"),
            ("word2.AM", "data/quran-corpus/word2.AM"),
            ("data/datasets", "data/research-datasets"),
        ],
    },
    {
        "slug": "maktaba-jibreel-quran-tafsirs-translations",
        "title": "Maktaba Jibreel Quran Tafsirs & Translations",
        "subtitle": "25 Translations, 30 Tafsirs, 6,348 Ayah Records, 671 JSON Chunks & Duas",
        "description": MAKTABA_DESCRIPTION,
        "keywords": [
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
            "multilingual",
        ],
        "expectedUpdateFrequency": "annually",
        "userSpecifiedSources": "%s\n%s" % (REPO_URL, APP_URL),
        "cover": "docs/media/dataset-covers/maktaba-jibreel-quran-tafsirs-translations.png",
        "resources": [
            {
                "path": "data/maktaba/quran/manifest.json",
                "description": "Catalog of 25 translations, 30 tafsirs, and per-surah chunk mappings.",
            },
            {
                "path": "data/maktaba/duas/duas.json",
                "description": "76 Masnoon Adhkar entries plus Hisn al-Hasin chapter TOC and pages.",
            },
            {
                "path": "README.md",
                "description": "Dataset schema, source catalog summary, and attribution details.",
            },
        ],
        "includes": [
            ("data/maktaba/quran/manifest.json", "data/maktaba/quran/manifest.json"),
            ("data/maktaba/quran/chunks", "data/maktaba/quran/chunks"),
            ("data/maktaba/quran_ext", "data/maktaba/quran_ext"),
            ("data/maktaba/duas/duas.json", "data/maktaba/duas/duas.json"),
        ],
    },
    {
        "slug": "nur-al-quran-studio-databases-tajweed",
        "title": "Nur Al-Quran Studio Databases & Tajweed Pack",
        "subtitle": "17 SQLite DBs, 2 MySQL Dumps, 6,200 Tajweed HTML Files & Archive Uploads",
        "description": LEGACY_DESCRIPTION,
        "keywords": [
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
            "english",
        ],
        "expectedUpdateFrequency": "annually",
        "userSpecifiedSources": "%s\n%s" % (REPO_URL, APP_URL),
        "cover": "docs/media/dataset-covers/nur-al-quran-studio-databases-tajweed.png",
        "resources": [
            {
                "path": "README.md",
                "description": "Inventory of legacy SQLite databases, MySQL dumps, Tajweed HTML files, and .AM snapshots.",
            },
            {
                "path": "DATA_TERMS.md",
                "description": "Attribution, licensing, and non-commercial research usage terms.",
            },
        ],
        "includes": [
            ("data/databases", "data/databases"),
            ("data/sql-backups", "data/sql-backups"),
            ("data/tajweed_data", "data/tajweed-html"),
            ("data/uploads", "data/archive-uploads"),
        ],
    },
]


def say(message):
    print(message, flush=True)


def human_size(num):
    value = float(num)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return ("%d %s" % (value, unit)) if unit == "B" else ("%.2f %s" % (value, unit))
        value /= 1024.0
    return "%.2f GB" % value


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(HASH_CHUNK)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def load_json(path, default):
    if not os.path.isfile(path):
        return default
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def save_json_atomic(path, payload, ensure_ascii=False):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=ensure_ascii)
        handle.write("\n")
    os.replace(tmp, path)


def link_or_copy(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
        os.remove(dst)
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def walk_files(path):
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames.sort()
        for name in sorted(filenames):
            yield os.path.join(dirpath, name)


def resolve_username(explicit):
    if explicit:
        return explicit.strip()
    env_user = os.environ.get("KAGGLE_USERNAME", "").strip()
    if env_user:
        return env_user
    for fname in ("credentials.json", "kaggle.json"):
        cfg = os.path.join(os.path.expanduser("~"), ".kaggle", fname)
        if os.path.isfile(cfg):
            data = load_json(cfg, {})
            user = str(data.get("username", "")).strip()
            if user:
                return user
    return ""


def selected_datasets(args):
    selected = DATASETS
    if args.dataset:
        wanted = set()
        for value in args.dataset:
            for part in value.split(","):
                part = part.strip()
                if part:
                    wanted.add(part)
        by_slug = {ds["slug"]: ds for ds in DATASETS}
        missing = sorted(wanted - set(by_slug))
        if missing:
            raise SystemExit("Unknown dataset slug(s): %s\nAvailable: %s" % (", ".join(missing), ", ".join(by_slug)))
        selected = [ds for ds in DATASETS if ds["slug"] in wanted]
    return selected


def data_stats(stage_dir):
    data_dir = os.path.join(stage_dir, "data")
    count = 0
    total = 0
    if os.path.isdir(data_dir):
        for path in walk_files(data_dir):
            count += 1
            total += os.path.getsize(path)
    return count, total


def append_package_stats(readme, file_count, total_bytes):
    return (
        readme.rstrip()
        + "\n\n---\n\n"
        + "## Package Statistics\n\n"
        + "- **Data files in this package:** %s\n" % f"{file_count:,}"
        + "- **Uncompressed data size:** %s\n" % human_size(total_bytes)
        + "- **Generated by:** `scripts/publish_datasets.py` on GitHub Actions\n"
        + "- **Live application:** https://yasinullah.github.io/Al-Furqan-Studio/\n"
        + "- **Source repository:** https://github.com/yasinULLAH/Al-Furqan-Studio\n"
        + "- **Terms & attribution:** see `DATA_TERMS.md`\n"
    )


def stage_dataset(ds, out_root, username):
    stage_dir = os.path.join(out_root, ds["slug"])
    if os.path.exists(stage_dir):
        shutil.rmtree(stage_dir)
    os.makedirs(stage_dir, exist_ok=True)

    for src_rel, dst_rel in ds["includes"]:
        src = os.path.join(ROOT, src_rel)
        dst = os.path.join(stage_dir, dst_rel)
        if not os.path.exists(src):
            raise FileNotFoundError("Missing dataset source: %s" % src_rel)
        if os.path.isdir(src):
            for file_path in walk_files(src):
                rel = os.path.relpath(file_path, src)
                link_or_copy(file_path, os.path.join(dst, rel))
        else:
            link_or_copy(src, dst)

    for doc_path, dst_name in ((LICENSE_PATH, "LICENSE"), (TERMS_PATH, "DATA_TERMS.md")):
        if not os.path.isfile(doc_path):
            raise FileNotFoundError("Missing documentation file: %s" % os.path.relpath(doc_path, ROOT))
        shutil.copy2(doc_path, os.path.join(stage_dir, dst_name))

    cover_src = os.path.join(ROOT, ds["cover"])
    if not os.path.isfile(cover_src):
        raise FileNotFoundError("Missing cover image: %s" % ds["cover"])
    shutil.copy2(cover_src, os.path.join(stage_dir, "dataset-cover-image.png"))

    file_count, total_bytes = data_stats(stage_dir)
    description = append_package_stats(ds["description"], file_count, total_bytes)
    with open(os.path.join(stage_dir, "README.md"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write(description)

    metadata = {
        "title": ds["title"],
        "id": "%s/%s" % (username, ds["slug"]),
        "subtitle": ds["subtitle"],
        "description": description,
        "isPrivate": False,
        "licenses": [{"name": "CC-BY-NC-SA-4.0"}],
        "keywords": ds["keywords"],
        "expectedUpdateFrequency": ds.get("expectedUpdateFrequency", "annually"),
        "userSpecifiedSources": ds.get("userSpecifiedSources", "%s\n%s" % (REPO_URL, APP_URL)),
        "image": "dataset-cover-image.png",
    }
    if ds.get("resources"):
        metadata["resources"] = ds["resources"]
    save_json_atomic(os.path.join(stage_dir, "dataset-metadata.json"), metadata, ensure_ascii=True)
    return stage_dir, file_count, total_bytes


def stage_state(stage_dir):
    entries = {}
    total_bytes = 0
    for path in walk_files(stage_dir):
        rel = os.path.relpath(path, stage_dir).replace("\\", "/")
        size = os.path.getsize(path)
        entries[rel] = sha256_file(path)
        total_bytes += size
    digest = hashlib.sha256()
    for rel in sorted(entries):
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        digest.update(entries[rel].encode("ascii"))
        digest.update(b"\n")
    return {
        "fingerprint": digest.hexdigest(),
        "staged_files": len(entries),
        "staged_bytes": total_bytes,
    }


def zip_stage_data(stage_dir):
    """Compress the package's data/ tree into data.zip for fast Drive uploads."""
    data_dir = os.path.join(stage_dir, "data")
    zip_path = os.path.join(stage_dir, "data.zip")
    if os.path.exists(zip_path):
        os.remove(zip_path)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as zf:
        for path in walk_files(data_dir):
            arcname = "data/" + os.path.relpath(path, data_dir).replace("\\", "/")
            zf.write(path, arcname)
    shutil.rmtree(data_dir)
    return zip_path


def write_index(out_root, staged, zipped=False):
    lines = [
        "# Nur Al-Quran Studio — Public Dataset Packages",
        "",
        "Mirror of the dataset packages published to Kaggle from",
        "[yasinULLAH/Al-Furqan-Studio](%s) via GitHub Actions." % REPO_URL,
        "",
        "| Dataset | Kaggle | Data files | Uncompressed size |",
        "| --- | --- | ---: | ---: |",
    ]
    for ds, info in staged:
        lines.append(
            "| `%s` | https://www.kaggle.com/datasets/yasinullah/%s | %s | %s |"
            % (ds["slug"], ds["slug"], f"{info['file_count']:,}", human_size(info["total_bytes"]))
        )
    lines.extend(
        [
            "",
            "Each folder contains the same staged files uploaded to Kaggle:",
            "`README.md`, `DATA_TERMS.md`, `LICENSE`, `dataset-metadata.json`,",
            "`dataset-cover-image.png` and the `data/` directory." if not zipped else
            "`dataset-cover-image.png`, plus the complete dataset tree compressed as `data.zip` (unzip to get the same `data/` folder uploaded to Kaggle).",
            "",
            "- **Live application:** %s" % APP_URL,
            "- **Source repository:** %s" % REPO_URL,
            "",
        ]
    )
    with open(os.path.join(out_root, "README.md"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines))
    shutil.copy2(LICENSE_PATH, os.path.join(out_root, "LICENSE"))
    shutil.copy2(TERMS_PATH, os.path.join(out_root, "DATA_TERMS.md"))


def dataset_exists(dataset_ref):
    status = subprocess.run(
        ["kaggle", "datasets", "status", dataset_ref],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if status.returncode == 0:
        return True
    slug = dataset_ref.split("/", 1)[-1]
    listing = subprocess.run(
        ["kaggle", "datasets", "list", "--mine", "-s", slug],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return listing.returncode == 0 and dataset_ref.lower() in listing.stdout.lower()


def run_kaggle_upload(action, stage_dir, version_note, max_retries=4):
    if action == "create":
        cmd = ["kaggle", "datasets", "create", "-p", stage_dir, "-u", "-t", "-r", "zip"]
    else:
        cmd = ["kaggle", "datasets", "version", "-p", stage_dir, "-m", version_note, "-t", "-r", "zip"]

    for attempt in range(1, max_retries + 1):
        say("Running: %s" % " ".join(cmd))
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        output = (proc.stdout or "").strip()
        if output:
            say(output)
        if proc.returncode == 0:
            final_action = "created" if action == "create" else "versioned"
            return final_action, True, output

        lowered = output.lower()
        if action == "create" and any(
            token in lowered for token in ("409", "already exists", "duplicate", "conflict")
        ):
            say("Dataset already exists on Kaggle; switching to a new version upload...")
            cmd = ["kaggle", "datasets", "version", "-p", stage_dir, "-m", version_note, "-t", "-r", "zip"]
            action = "version"
            continue
        if any(token in lowered for token in ("429", "too many requests", "rate limit", "slow down")) and attempt < max_retries:
            wait_seconds = 30 * attempt
            say("Rate limited by Kaggle (attempt %d/%d); retrying in %ds..." % (attempt, max_retries, wait_seconds))
            time.sleep(wait_seconds)
            continue
        return action, False, output

    return action, False, "Exceeded retry attempts"


def run_kaggle_metadata_update(dataset_ref, stage_dir, max_retries=3):
    cmd = ["kaggle", "datasets", "metadata", "--update", "-p", stage_dir, dataset_ref]
    for attempt in range(1, max_retries + 1):
        say("Running: %s" % " ".join(cmd))
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        output = (proc.stdout or "").strip()
        if output:
            say(output)
        if proc.returncode == 0:
            return True, output
        lowered = output.lower()
        if any(token in lowered for token in ("429", "too many requests", "rate limit", "slow down")) and attempt < max_retries:
            wait_seconds = 15 * attempt
            say("Rate limited by Kaggle (attempt %d/%d); retrying in %ds..." % (attempt, max_retries, wait_seconds))
            time.sleep(wait_seconds)
            continue
        return False, output
    return False, "Exceeded retry attempts"


def append_summary(markdown):
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary_path:
        return
    try:
        with open(summary_path, "a", encoding="utf-8") as handle:
            handle.write(markdown.rstrip() + "\n")
    except OSError:
        pass


def prepare_stage(out_root, datasets, username):
    os.makedirs(out_root, exist_ok=True)
    staged = []
    for ds in datasets:
        stage_dir, file_count, total_bytes = stage_dataset(ds, out_root, username)
        staged.append((ds, stage_dir, file_count, total_bytes))
    return staged


def stage_only_mode(out_root, datasets, username, zip_data=False):
    staged = prepare_stage(out_root, datasets, username or resolve_username("") or "yasinullah")
    if zip_data:
        for ds, stage_dir, _, _ in staged:
            zip_path = zip_stage_data(stage_dir)
            say("Compressed %s -> %s (%s)" % (os.path.join(stage_dir, "data"), zip_path, human_size(os.path.getsize(zip_path))))
    write_index(out_root, [(ds, {"file_count": count, "total_bytes": total}) for ds, _, count, total in staged], zipped=zip_data)
    for ds, stage_dir, file_count, total_bytes in staged:
        say("%-48s %5d data files  %8s  -> %s" % (ds["slug"], file_count, human_size(total_bytes), stage_dir))
    say("Staged %d dataset package(s) in %s" % (len(staged), out_root))
    return 0


def kaggle_mode(args, datasets):
    username = resolve_username(args.username)
    if args.dry_run and not username:
        username = "your-kaggle-username"
    if not username:
        say("ERROR: Could not determine Kaggle username (set KAGGLE_USERNAME or --username).")
        return 1

    manifest = load_json(MANIFEST_PATH, {"username": username, "datasets": {}})
    manifest.setdefault("username", username)
    manifest.setdefault("datasets", {})
    manifest["username"] = username

    staged = prepare_stage(STAGE_ROOT, datasets, username)
    failures = []
    summary_rows = []

    for ds, stage_dir, file_count, total_bytes in staged:
        slug = ds["slug"]
        ref = "%s/%s" % (username, slug)
        state = stage_state(stage_dir)
        prev = manifest["datasets"].get(slug, {})
        changed = args.force or prev.get("fingerprint") != state["fingerprint"] or not prev.get("created")
        say("")
        say("=== %s ===" % ref)
        say(
            "data files=%d (%s), staged fingerprint=%s, previously synced=%s, changed=%s"
            % (file_count, human_size(total_bytes), state["fingerprint"][:12], prev.get("fingerprint", "none")[:12] or "none", changed)
        )

        if not changed:
            say("Up to date; skipping Kaggle upload.")
            summary_rows.append("| `%s` | unchanged | [View dataset](https://www.kaggle.com/datasets/%s) |" % (slug, ref))
            continue

        if args.dry_run:
            exists = dataset_exists(ref)
            say("DRY RUN: would %s %s" % ("upload a new version of" if exists else "create", ref))
            summary_rows.append("| `%s` | dry-run (%s) | [View dataset](https://www.kaggle.com/datasets/%s) |" % (slug, "version" if exists else "create", ref))
            continue

        exists = dataset_exists(ref)
        action = "version" if exists else "create"
        digest = os.environ.get("GITHUB_SHA", "")[:7] or "local"
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        note = "Automated dataset sync %s (%s)" % (digest, now)
        final_action, ok, output = run_kaggle_upload(action, stage_dir, note)
        if not ok:
            say("ERROR: Kaggle upload failed for %s" % ref)
            failures.append(slug)
            summary_rows.append("| `%s` | FAILED | — |" % slug)
            continue

        meta_ok, meta_output = run_kaggle_metadata_update(ref, stage_dir)
        if not meta_ok:
            say("WARNING: Kaggle metadata/cover update failed for %s: %s" % (ref, meta_output))

        manifest["datasets"][slug] = {
            "slug": ref,
            "title": ds["title"],
            "fingerprint": state["fingerprint"],
            "data_files": file_count,
            "total_bytes": total_bytes,
            "staged_files": state["staged_files"],
            "created": True,
            "last_synced_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "commit": os.environ.get("GITHUB_SHA", "")[:7] or "local",
            "action": "created" if final_action == "created" else "versioned",
        }
        save_json_atomic(MANIFEST_PATH, manifest)
        say("Kaggle sync complete: https://www.kaggle.com/datasets/%s" % ref)
        summary_rows.append("| `%s` | %s | [View dataset](https://www.kaggle.com/datasets/%s) |" % (slug, "created" if final_action == "created" else "new version", ref))

    shutil.rmtree(STAGE_ROOT, ignore_errors=True)

    if summary_rows:
        append_summary(
            "### Kaggle datasets\n\n| Dataset | Result | Link |\n| --- | --- | --- |\n" + "\n".join(summary_rows)
        )

    if failures:
        say("")
        say("Failed datasets: %s" % ", ".join(failures))
        return 1
    return 0


def main():
    parser = argparse.ArgumentParser(description="Stage and publish Nur Al-Quran Studio datasets to Kaggle.")
    parser.add_argument("--dataset", action="append", default=None, help="Dataset slug(s) to process (can be repeated or comma-separated).")
    parser.add_argument("--username", default="", help="Kaggle username (defaults to KAGGLE_USERNAME or ~/.kaggle credentials).")
    parser.add_argument("--stage-only", metavar="DIR", default="", help="Only stage packages into DIR (used for the Google Drive rclone job).")
    parser.add_argument("--zip-data", action="store_true", help="With --stage-only, compress each package's data/ folder into data.zip for fast Drive uploads.")
    parser.add_argument("--dry-run", action="store_true", help="Stage packages and preview Kaggle actions without uploading.")
    parser.add_argument("--force", action="store_true", help="Upload a new Kaggle version even when the fingerprint is unchanged.")
    args = parser.parse_args()

    datasets = selected_datasets(args)

    if args.stage_only:
        out_root = os.path.abspath(args.stage_only)
        return stage_only_mode(out_root, datasets, args.username, zip_data=args.zip_data)

    return kaggle_mode(args, datasets)


if __name__ == "__main__":
    sys.exit(main())
