# Publishing Datasets (Kaggle & Google Drive)

Datasets are packaged and published from **GitHub Actions** so uploads use fast cloud runners instead of the local PC connection.

Workflow: [`.github/workflows/publish-datasets.yml`](../../.github/workflows/publish-datasets.yml)  
Script: [`scripts/publish_datasets.py`](../../scripts/publish_datasets.py)

## Published Kaggle Datasets

| Package | Kaggle URL |
| --- | --- |
| Core Quran corpus, translations, word-by-word data & research files | <https://www.kaggle.com/datasets/yasinullah/nur-al-quran-studio-core-corpus> |
| Maktaba Jibreel 25 translations + 30 tafsirs + Duas & Adhkar | <https://www.kaggle.com/datasets/yasinullah/maktaba-jibreel-quran-tafsirs-translations> |
| Legacy SQLite/MySQL databases, SQL backups & Tajweed HTML | <https://www.kaggle.com/datasets/yasinullah/nur-al-quran-studio-databases-tajweed> |

**Google Drive mirror:** `gdrive:Al-Furqan-Studio-Datasets/` (same package folders plus root `README.md`, `LICENSE`, `DATA_TERMS.md`).

For Google Drive, each package's `data/` tree is compressed into a single `data.zip` before upload so the job transfers only three archives plus docs instead of ~7,000 small files (6,200 Tajweed HTML files, 671 chunks, etc.). The Drive job mirrors `_stage` with `rclone sync` and prints progress/percentage every 10 seconds.

## What Gets Published

The script builds three clean packages under `_stage/<slug>/`, each containing:

- `README.md` — dataset documentation and file formats
- `dataset-metadata.json` — Kaggle metadata (title, subtitle, license, valid keywords, update frequency, source URLs, file descriptions, cover, ASCII-safe JSON)
- `dataset-cover-image.png` — branded 560×280 cover image used on Kaggle (applied via `kaggle datasets metadata --update` after upload)
- `LICENSE` (MIT — app code) and `DATA_TERMS.md` (attribution & non-commercial terms)
- `data/` — the dataset files (original formats and filenames preserved)

| Package | Main contents |
| --- | --- |
| `nur-al-quran-studio-core-corpus` | Root `.AM` corpus (Urdu/English/Bengali/Pashto), word meanings & positions, `info.csv`, all 31 files from `data/datasets/` |
| `maktaba-jibreel-quran-tafsirs-translations` | `data/maktaba/quran/manifest.json` + 671 chunks + `duas.json` (~404 MB) |
| `nur-al-quran-studio-databases-tajweed` | `data/databases/`, `data/sql-backups/`, `data/tajweed_data/`, `data/uploads/` |

> **Not yet included (v1.0.40):** the 40-language word-by-word packs (`data/wbw/`, 42 files, ~57 MB) and their
> source CSV (`word_by_word_full.csv`) are shipped in the app and native builds, but they are not staged by
> `scripts/publish_datasets.py` yet. Add them to the core corpus package if you want the public Kaggle/Drive
> datasets to include the 40-language word-by-word data.

## Required Repository Secrets

| Secret | Value |
| --- | --- |
| `KAGGLE_CREDENTIALS_JSON` | Full content of `~/.kaggle/credentials.json` (or `kaggle.json`) for the `yasinullah` account |
| `RCLONE_CONF_B64` | Base64 of `rclone.conf` containing the `[gdrive]` remote with Drive write access |

Set them with GitHub CLI:

```powershell
# Kaggle
Get-Content -Raw "$env:USERPROFILE\.kaggle\credentials.json" | gh secret set KAGGLE_CREDENTIALS_JSON --repo yasinULLAH/Al-Furqan-Studio

# rclone (base64)
$b64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes("$env:APPDATA\rclone\rclone.conf"))
$b64 | gh secret set RCLONE_CONF_B64 --repo yasinULLAH/Al-Furqan-Studio
```

## Triggers

- **Automatic:** push to `main` that touches `*.AM`, `info.csv`, `data/**`, `docs/datasets/**`, `scripts/publish_datasets.py`, or the workflow file.
- **Manual:** Actions → **Publish Datasets to Kaggle & Google Drive** → Run workflow:
  - `target`: `all`, `kaggle`, or `gdrive`
  - `dry_run`: preview only (stages files and dry-runs uploads; no manifest commit)
  - `force`: force a new Kaggle version even if fingerprints match

## Incremental Behavior

- `scripts/kaggle_manifest.json` records a SHA-256 fingerprint per dataset (computed from every staged file: data, README, metadata, terms, cover).
- Unchanged datasets are skipped on Kaggle; changed ones are uploaded as a **new version** of the same dataset slug (or created if missing).
- The workflow commits the updated manifest with `[skip ci]`; that manifest-only commit does not re-trigger the workflow.
- Google Drive uses `rclone sync --checksum` for an exact mirror of `_stage` (adds/updates changed files and removes stale extras in the dedicated destination folder). Packages are uploaded as `data.zip` archives so thousands of small files transfer quickly with visible rclone progress/percentage.

## Local Checks

```powershell
# Stage packages and preview Kaggle actions (no upload)
python scripts/publish_datasets.py --dry-run

# Stage only (what the Drive job does before rclone, compressed as data.zip)
python scripts/publish_datasets.py --stage-only _stage --zip-data

# Publish a single dataset package
python scripts/publish_datasets.py --dataset nur-al-quran-studio-core-corpus
```
