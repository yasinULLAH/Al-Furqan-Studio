#!/usr/bin/env python3

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
APP_ROOT = os.path.dirname(os.path.dirname(HERE))
DEFAULT_SOURCE = os.path.join(
    APP_ROOT,
    "quran_mufti_taqi_usmani_multilingual_all_csvs",
    "00_MASTER_quran_mufti_taqi_usmani_complete_multilingual.csv",
)
BASE_DIR = os.path.join(APP_ROOT, "data", "maktaba", "quran")
OUT_DIR = os.path.join(APP_ROOT, "data", "maktaba", "quran_ext")

COLLECTION = "Multilingual Quran Collection (Asan Quran dataset)"
MUKHTASAR = "Al-Mukhtasar fi Tafsir al-Quran al-Karim (translated edition)"

SOURCES = [
    ("tx_ps", "translation", "pashto_tarjuma", "ps", "rtl", "Pashto Translation", "Pashto Translation", COLLECTION),
    ("tx_hi", "translation", "hindi_tarjuma", "hi", "ltr", "Hindi Translation", "Hindi Translation", COLLECTION),
    ("tx_fr", "translation", "french_tarjuma", "fr", "ltr", "French Translation", "French Translation", COLLECTION),
    ("tx_tr", "translation", "turkish_tarjuma", "tr", "ltr", "Turkish Translation", "Turkish Translation", COLLECTION),
    ("tx_id", "translation", "indonesian_tarjuma", "id", "ltr", "Indonesian Translation", "Indonesian Translation", COLLECTION),
    ("tx_fa", "translation", "persian_tarjuma", "fa", "rtl", "Persian Translation", "Persian Translation", COLLECTION),
    ("tx_ms", "translation", "malay_tarjuma", "ms", "ltr", "Malay Translation", "Malay Translation", COLLECTION),
    ("tx_de", "translation", "german_tarjuma", "de", "ltr", "German Translation", "German Translation", COLLECTION),
    ("tx_es", "translation", "spanish_tarjuma", "es", "ltr", "Spanish Translation", "Spanish Translation (with footnote markers)", COLLECTION),
    ("tx_ru", "translation", "russian_tarjuma", "ru", "ltr", "Russian Translation", "Russian Translation", COLLECTION),
    ("tx_zh", "translation", "chinese_tarjuma", "zh", "ltr", "Chinese Translation", "Chinese Translation", COLLECTION),
    ("tx_pa", "translation", "punjabi_tarjuma", "pa", "ltr", "Punjabi (Gurmukhi) Translation", "Punjabi Translation (Gurmukhi script)", COLLECTION),
    ("tx_ks", "translation", "kashmiri_tarjuma", "ks", "rtl", "Kashmiri Translation", "Kashmiri Translation (with inline commentary)", COLLECTION),
    ("tx_ur_latn", "translation", "roman_urdu_tarjuma", "ur-Latn", "ltr", "Roman Urdu — Taqi Usmani", "Asan Quran Tarjuma — Roman Urdu", "Mufti Muhammad Taqi Usmani (Roman Urdu)"),
    ("tx_ar_latn", "translation", "arabic_transliteration", "ar-Latn", "ltr", "Arabic Transliteration", "Arabic Text in Latin Transliteration", "Latin transliteration"),
    ("fx_en", "tafsir", "english_tafsir", "en", "ltr", "Mukhtasar Tafsir (English)", "Al-Mukhtasar Tafsir — English", MUKHTASAR),
    ("fx_ps", "tafsir", "pashto_tafsir", "ps", "rtl", "Mukhtasar Tafsir (Pashto)", "Al-Mukhtasar Tafsir — Pashto", MUKHTASAR),
    ("fx_hi", "tafsir", "hindi_tafsir", "hi", "ltr", "Mukhtasar Tafsir (Hindi)", "Al-Mukhtasar Tafsir — Hindi", MUKHTASAR),
    ("fx_fr", "tafsir", "french_tafsir", "fr", "ltr", "Mukhtasar Tafsir (French)", "Al-Mukhtasar Tafsir — French", MUKHTASAR),
    ("fx_tr", "tafsir", "turkish_tafsir", "tr", "ltr", "Mukhtasar Tafsir (Turkish)", "Al-Mukhtasar Tafsir — Turkish", MUKHTASAR),
    ("fx_id", "tafsir", "indonesian_tafsir", "id", "ltr", "Mukhtasar Tafsir (Indonesian)", "Al-Mukhtasar Tafsir — Indonesian", MUKHTASAR),
    ("fx_bn", "tafsir", "bengali_tafsir", "bn", "ltr", "Mukhtasar Tafsir (Bengali)", "Al-Mukhtasar Tafsir — Bengali", MUKHTASAR),
    ("fx_fa", "tafsir", "persian_tafsir", "fa", "rtl", "Mukhtasar Tafsir (Persian)", "Al-Mukhtasar Tafsir — Persian", MUKHTASAR),
    ("fx_es", "tafsir", "spanish_tafsir", "es", "ltr", "Mukhtasar Tafsir (Spanish)", "Al-Mukhtasar Tafsir — Spanish", MUKHTASAR),
    ("fx_ru", "tafsir", "russian_tafsir", "ru", "ltr", "Mukhtasar Tafsir (Russian)", "Al-Mukhtasar Tafsir — Russian", MUKHTASAR),
    ("fx_zh", "tafsir", "chinese_tafsir", "zh", "ltr", "Mukhtasar Tafsir (Chinese)", "Al-Mukhtasar Tafsir — Chinese", MUKHTASAR),
    ("fx_ur_latn", "tafsir", "roman_urdu_tafsir", "ur-Latn", "ltr", "Asan Quran (Roman Urdu)", "Asan Quran Tafsir — Roman Urdu", "Mufti Muhammad Taqi Usmani (Roman Urdu)"),
]

ORDER_START = 100


def clean(text: str) -> str:
    if not text:
        return ""
    return (
        text.replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\u0000", "")
        .strip()
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=DEFAULT_SOURCE)
    ap.add_argument("--base", default=BASE_DIR)
    ap.add_argument("--out", default=OUT_DIR)
    args = ap.parse_args()

    base_manifest_path = os.path.join(args.base, "manifest.json")
    if not os.path.exists(args.source):
        print(f"ERROR: source not found: {args.source}", file=sys.stderr)
        return 1
    if not os.path.exists(base_manifest_path):
        print(f"ERROR: base manifest not found: {base_manifest_path}", file=sys.stderr)
        return 1

    with open(base_manifest_path, encoding="utf-8") as fh:
        base = json.load(fh)

    csv.field_size_limit(10 ** 9)
    started = time.time()
    data: dict[tuple[int, int], dict[str, str]] = {}
    with open(args.source, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        missing = [s[2] for s in SOURCES if s[2] not in (reader.fieldnames or [])]
        if missing:
            print(f"ERROR: missing CSV columns: {missing}", file=sys.stderr)
            return 1
        for row in reader:
            key = (int(row["surah_no"]), int(row["ayah_no"]))
            data[key] = {col: clean(row[col]) for _, _, col, *_ in SOURCES}

    chunks_dir = os.path.join(args.out, "chunks")
    os.makedirs(chunks_dir, exist_ok=True)
    for name in os.listdir(chunks_dir):
        if name.endswith(".json"):
            os.remove(os.path.join(chunks_dir, name))

    kind_key = {"translation": "t", "tafsir": "f"}
    stats = {s[0]: {"chars": 0, "ayahs": 0} for s in SOURCES}
    chunk_count = 0
    unmatched = 0
    for surah_str, rows in base["surahs"].items():
        surah = int(surah_str)
        for frm, to, chunk_id in rows:
            ay = {}
            for ayah in range(frm, to + 1):
                rec = data.get((surah, ayah))
                if not rec:
                    if ayah != 0:
                        unmatched += 1
                    continue
                entry: dict[str, dict[str, str]] = {}
                for sid, kind, col, *_ in SOURCES:
                    text = rec[col]
                    if not text:
                        continue
                    entry.setdefault(kind_key[kind], {})[sid] = text
                    stats[sid]["chars"] += len(text)
                    stats[sid]["ayahs"] += 1
                if entry:
                    ay[str(ayah)] = entry
            payload = {"s": surah, "id": chunk_id, "from": frm, "to": to, "ay": ay}
            with open(os.path.join(chunks_dir, chunk_id + ".json"), "w", encoding="utf-8") as out:
                json.dump(payload, out, ensure_ascii=False, separators=(",", ":"))
            chunk_count += 1

    sources = []
    for index, (sid, kind, col, lang, direction, label, title, author) in enumerate(SOURCES):
        sources.append({
            "id": sid,
            "kind": kind,
            "bookId": sid[3:] if sid[2] == "_" else sid,
            "label": label,
            "title": title,
            "originalTitle": col,
            "author": author,
            "language": lang,
            "dir": direction,
            "chars": stats[sid]["chars"],
            "ayahs": stats[sid]["ayahs"],
            "order": ORDER_START + index,
            "ext": True,
        })

    manifest = {
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source": "quran_mufti_taqi_usmani_multilingual_all_csvs/00_MASTER_quran_mufti_taqi_usmani_complete_multilingual.csv",
        "baseGeneratedAt": base.get("generatedAt", ""),
        "chunkIdPrefix": "x",
        "sources": sources,
    }
    manifest_path = os.path.join(args.out, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as out:
        json.dump(manifest, out, ensure_ascii=False, separators=(",", ":"))

    total_bytes = sum(os.path.getsize(os.path.join(chunks_dir, n)) for n in os.listdir(chunks_dir))
    print(f"Sources        : {len(sources)} "
          f"({sum(1 for s in sources if s['kind'] == 'translation')} translations, "
          f"{sum(1 for s in sources if s['kind'] == 'tafsir')} tafsirs)")
    for s in sources:
        print(f"  {s['id']:<11} {s['kind']:<11} {s['language']:<8} ayahs={s['ayahs']:<5} chars={s['chars']:,}")
    print(f"Chunk files    : {chunk_count}")
    print(f"Chunk payload  : {total_bytes / 1e6:.1f} MB")
    print(f"Unmatched ayahs: {unmatched}")
    print(f"Manifest       : {manifest_path}")
    print(f"Elapsed        : {time.time() - started:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
