#!/usr/bin/env python3
"""
Build the Nur Al-Quran Studio "Maktaba Tafsir Hub" data bundle.

Source : ../Maktaba Jibreel Andriod Version With Books and info/quran_dataset/quran_parallel.jsonl
Output : data/maktaba/quran/manifest.json
         data/maktaba/quran/chunks/sXXX_NN.json

Each parallel record in the source holds the Arabic ayah plus per-book
translations and tafsirs (25 translation books + 30 tafsir books, ayah-aligned
across all 6,348 ayah records).

Some books are aligned twice (once as a tarjuma, once as a tafsir), so every
source is keyed by kind + book id:  "t2990" = translation, "f3023" = tafsir.
That keeps both payloads for the same book id without collisions.

Output is split into size-bounded chunks so the PWA fetches only the ayah range
being read, then caches it in IndexedDB for offline use.

Usage:
    python tools/scripts/build_maktaba_tafsir_data.py
    python tools/scripts/build_maktaba_tafsir_data.py --max-chars 400000
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
APP_ROOT = os.path.dirname(os.path.dirname(HERE))
DEFAULT_SOURCE = os.path.join(
    os.path.dirname(APP_ROOT),
    "Maktaba Jibreel Andriod Version With Books and info",
    "quran_dataset",
    "quran_parallel.jsonl",
)
DEFAULT_OUT = os.path.join(APP_ROOT, "data", "maktaba", "quran")

# Curated short labels, book id -> (short label, full title)
TRANS_LABELS = {
    "2757": ("Sindhi Tarjuma", "Sindhi Translation (Unicode)"),
    "2990": ("Fateh Muhammad Jalandhari", "Fateh Muhammad Jalandhari (Urdu)"),
    "2992": ("Ahmed Ali Lahori", "Ahmed Ali Lahori (Urdu)"),
    "2993": ("Muhammad Ali", "Muhammad Ali (English)"),
    "2996": ("Shah Abdul Qadir", "Shah Abdul Qadir (Urdu)"),
    "2998": ("Abdul Majid Daryabadi", "Abdul Majid Daryabadi (English)"),
    "3000": ("Pickthall", "Mohammed Marmaduke Pickthall (English)"),
    "3019": ("Nazr Ahmed (Literal)", "Nazr Ahmed word-for-word (Urdu)"),
    "3021": ("Ma'arif al-Quran Tarjuma", "Ma'arif al-Quran — Tarjuma (Urdu)"),
    "3022": ("Ma'arif al-Quran (EN)", "Ma'arif al-Quran (English)"),
    "3025": ("Taqi Usmani (EN)", "Mufti Taqi Usmani (English)"),
    "3030": ("Tafsir Uthmani Tarjuma", "Tafsir Uthmani — Tarjuma (Urdu)"),
    "3031": ("Bayan al-Quran Tarjuma", "Bayan al-Quran — Tarjuma (Urdu)"),
    "3037": ("Dar Manthur Tarjuma", "Dar Manthur — Tarjuma (Urdu)"),
    "3039": ("Anwar al-Bayan Tarjuma", "Anwar al-Bayan — Tarjuma (Urdu)"),
    "3047": ("Majidi Tarjuma", "Tafsir Majidi — Tarjuma (Urdu)"),
    "3048": ("Asan Quran Tarjuma", "Asan Quran — Tarjuma (Urdu)"),
    "3049": ("Haqqani Tarjuma", "Tafsir Haqqani — Tarjuma (Urdu)"),
    "3052": ("Quran Grammar (Anwar al-Bayan)", "Quran Grammar — Anwar al-Bayan (Urdu)"),
    "3072": ("Jawahir al-Quran Tarjuma", "Jawahir al-Quran — Tarjuma (Urdu)"),
    "4166": ("Dhakhirat al-Jinan Tarjuma", "Dhakhirat al-Jinan — Tarjuma (Urdu)"),
    "4170": ("Ma'alim al-Irfan Tarjuma", "Ma'alim al-Irfan — Tarjuma (Urdu)"),
    "4174": ("Fawaid al-Quran Tarjuma", "Fawaid al-Quran — Tarjuma (Urdu)"),
    "4175": ("Siraj al-Bayan Tarjuma", "Siraj al-Bayan — Tarjuma (Urdu)"),
    "4179": ("Asrar al-Tanzil Tarjuma", "Asrar al-Tanzil — Tarjuma (Urdu)"),
}

TAFSIR_LABELS = {
    "3021": ("Ma'arif al-Quran", "Ma'arif al-Quran — Mufti Muhammad Shafi (Urdu)"),
    "3022": ("Ma'arif al-Quran (EN)", "Ma'arif al-Quran (English)"),
    "3023": ("Ibn Kathir", "Tafsir Ibn Kathir — Urdu translation"),
    "3024": ("Mazhari", "Tafsir Mazhari — Qazi Sanaullah Panipati (Urdu)"),
    "3030": ("Tafsir Uthmani", "Tafsir Uthmani — Shabbir Ahmed Usmani (Urdu)"),
    "3031": ("Bayan al-Quran", "Bayan al-Quran — Ashraf Ali Thanwi (Urdu)"),
    "3037": ("Dar Manthur", "Tafsir Dar Manthur — Suyuti (Urdu)"),
    "3039": ("Anwar al-Bayan", "Anwar al-Bayan — Ashique Ilahi Bulandshahri (Urdu)"),
    "3047": ("Tafsir Majidi", "Tafsir Majidi — Abdul Majid Daryabadi (Urdu)"),
    "3048": ("Asan Quran", "Asan Quran — Mufti Taqi Usmani (Urdu)"),
    "3049": ("Tafsir Haqqani", "Tafsir Haqqani — Abdul Haq Haqqani (Urdu)"),
    "3050": ("Ma'arif al-Quran (Idris K.)", "Ma'arif al-Quran — Idris Kandhlawi (Urdu)"),
    "3051": ("Tafsir Ibn Abbas", "Tafsir Ibn Abbas (Urdu)"),
    "3063": ("Ashraf al-Tafasir", "Ashraf al-Tafasir — Mufti Taqi Usmani (Urdu)"),
    "3065": ("Jalalayn", "Tafsir Jalalayn (Urdu)"),
    "3066": ("Madarik al-Tanzil", "Madarik al-Tanzil / Nasafi (Urdu)"),
    "3067": ("Qurtubi", "Tafsir Qurtubi — Pir Karam Shah (Urdu)"),
    "3072": ("Jawahir al-Quran", "Jawahir al-Quran — Ghulamullah Khan (Urdu)"),
    "4166": ("Dhakhirat al-Jinan", "Dhakhirat al-Jinan — Sarfraz Khan Safdar (Urdu)"),
    "4167": ("Ahkam al-Quran", "Ahkam al-Quran — Imam Jassas (Urdu)"),
    "4168": ("Nukat al-Quran", "Nukat al-Quran — Abdur Rahman Ashrafi (Urdu)"),
    "4169": ("Mufradat al-Quran", "Mufradat al-Quran — Raghib Isfahani (Urdu)"),
    "4170": ("Ma'alim al-Irfan", "Ma'alim al-Irfan — Sufi Abdul Hameed Sawati (Urdu)"),
    "4171": ("Tafsir Mahmud", "Tafsir Mahmud — Mufti Mahmud (Urdu)"),
    "4172": ("Mukhtasar Atiq", "Mukhtasar Tafsir Atiq (Urdu)"),
    "4174": ("Fawaid al-Quran", "Fawaid al-Quran — Abdul Qayyum Mahajir Madani (Urdu)"),
    "4175": ("Siraj al-Bayan", "Siraj al-Bayan — Haneef Nadwi (Urdu)"),
    "4176": ("Tafsirat Ahmadiyya", "Tafsirat Ahmadiyya — Mulla Jiwan (Urdu)"),
    "4177": ("Baghawi", "Tafsir Baghawi — Urdu translation"),
    "4179": ("Asrar al-Tanzil", "Asrar al-Tanzil — Muhammad Akram Awan (Urdu)"),
}

# Preferred reading order in the UI (most used first).
TAFSIR_ORDER = [
    "3023", "3021", "3048", "3031", "3030", "3024", "3067", "4177", "3037",
    "3049", "3050", "3047", "3039", "4166", "4170", "3066", "3065", "3051",
    "4167", "4169", "4171", "4172", "4174", "4175", "4176", "4168", "3063",
    "3072", "3022",
]
TRANSLATION_ORDER = [
    "2990", "2992", "3019", "2996", "2757", "2993", "3000", "2998", "3025", "3022",
    "3021", "3030", "3031", "3037", "3039", "3047", "3048", "3049", "3052", "3072",
    "4166", "4170", "4174", "4175", "4179",
]

DEFAULT_TAFSIR = "f3023"
DEFAULT_TRANSLATION = "t2990"


def clean(text: str) -> str:
    if not text:
        return ""
    return (
        text.replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\u0000", "")
        .strip()
    )


def derive_label(title: str) -> str:
    for sep in ("( یونیکوڈ", "(یونیکوڈ", "یونیکوڈ", "-"):
        if sep in title:
            title = title.split(sep, 1)[0]
    out = " ".join(title.replace("ترجمہ", "").replace("تفسیر", "").split()).strip()
    return out or title


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=DEFAULT_SOURCE)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--max-chars", type=int, default=450_000,
                    help="maximum characters of ayah payload per chunk file")
    args = ap.parse_args()

    if not os.path.exists(args.source):
        print(f"ERROR: source not found: {args.source}", file=sys.stderr)
        return 1

    chunks_dir = os.path.join(args.out, "chunks")
    os.makedirs(chunks_dir, exist_ok=True)

    collected: dict[int, list[dict]] = {}
    meta: dict[str, dict] = {}
    ayah_total = 0

    started = time.time()
    with open(args.source, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            surah = int(rec["surah"])
            ayah = int(rec["ayah"])
            ayah_total += 1

            trans: dict[str, str] = {}
            tafs: dict[str, str] = {}
            for bid, val in (rec.get("translations") or {}).items():
                txt = clean((val or {}).get("text") or "")
                key = "t" + bid
                if txt:
                    trans[key] = txt
                info = meta.setdefault(key, {"kind": "translation", "bookId": bid,
                                             "title": "", "author": "", "language": "ur"})
                info["title"] = clean((val or {}).get("book_title") or "") or info["title"]
                info["author"] = clean((val or {}).get("author") or "") or info["author"]
                info["language"] = (val or {}).get("language") or info["language"]
                info["chars"] = info.get("chars", 0) + len(txt)

            for bid, val in (rec.get("tafsirs") or {}).items():
                txt = clean((val or {}).get("text") or "")
                key = "f" + bid
                if txt:
                    tafs[key] = txt
                info = meta.setdefault(key, {"kind": "tafsir", "bookId": bid,
                                             "title": "", "author": "", "language": "ur"})
                info["title"] = clean((val or {}).get("book_title") or "") or info["title"]
                info["author"] = clean((val or {}).get("author") or "") or info["author"]
                info["language"] = (val or {}).get("language") or info["language"]
                info["chars"] = info.get("chars", 0) + len(txt)

            entry = {"a": ayah}
            if trans:
                entry["t"] = trans
            if tafs:
                entry["f"] = tafs
            collected.setdefault(surah, []).append(entry)

    # ---- create size-bounded chunks -------------------------------------
    surah_map: dict[str, list] = {}
    chunk_count = 0
    for surah in sorted(collected):
        entries = sorted(collected[surah], key=lambda e: e["a"])
        current: list[dict] = []
        size = 0
        bounds: list[list] = []

        def flush() -> None:
            nonlocal current, size, chunk_count
            if not current:
                return
            chunk_count += 1
            chunk_id = f"{surah:03d}_{len(bounds) + 1:02d}"
            payload = {
                "s": surah,
                "id": chunk_id,
                "from": current[0]["a"],
                "to": current[-1]["a"],
                "ay": {str(e["a"]): {k: v for k, v in e.items() if k != "a"} for e in current},
            }
            with open(os.path.join(chunks_dir, chunk_id + ".json"), "w", encoding="utf-8") as out:
                json.dump(payload, out, ensure_ascii=False, separators=(",", ":"))
            bounds.append([current[0]["a"], current[-1]["a"], chunk_id])
            current, size = [], 0

        for entry in entries:
            weight = len(json.dumps(entry, ensure_ascii=False))
            if current and size + weight > args.max_chars:
                flush()
            current.append(entry)
            size += weight
        flush()
        surah_map[str(surah)] = bounds

    # ---- manifest --------------------------------------------------------
    sources = []
    for key, info in meta.items():
        table = TRANS_LABELS if info["kind"] == "translation" else TAFSIR_LABELS
        order_list = TRANSLATION_ORDER if info["kind"] == "translation" else TAFSIR_ORDER
        pair = table.get(info["bookId"])
        short = pair[0] if pair else derive_label(info["title"])
        full = pair[1] if pair else (info["title"] or short)
        sources.append({
            "id": key,
            "kind": info["kind"],
            "bookId": info["bookId"],
            "label": short,
            "title": full,
            "originalTitle": info["title"],
            "author": info["author"],
            "language": info["language"],
            "chars": info.get("chars", 0),
            "order": order_list.index(info["bookId"]) if info["bookId"] in order_list else 900,
        })
    sources.sort(key=lambda s: (s["kind"] != "translation", s["order"], s["label"]))

    manifest = {
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source": "Maktaba Jibreel — quran_dataset/quran_parallel.jsonl",
        "ayahRecords": ayah_total,
        "maxChunkChars": args.max_chars,
        "defaultTranslation": DEFAULT_TRANSLATION,
        "defaultTafsir": DEFAULT_TAFSIR,
        "sources": sources,
        "surahs": surah_map,
    }
    manifest_path = os.path.join(args.out, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as out:
        json.dump(manifest, out, ensure_ascii=False, separators=(",", ":"))

    total_bytes = sum(
        os.path.getsize(os.path.join(chunks_dir, n)) for n in os.listdir(chunks_dir)
    )
    print(f"Ayah records   : {ayah_total:,}")
    print(f"Sources        : {len(sources)} "
          f"({sum(1 for s in sources if s['kind'] == 'translation')} translations, "
          f"{sum(1 for s in sources if s['kind'] == 'tafsir')} tafsirs)")
    print(f"Chunk files    : {chunk_count}")
    print(f"Chunk payload  : {total_bytes / 1e6:.1f} MB")
    print(f"Manifest       : {manifest_path} "
          f"({os.path.getsize(manifest_path) / 1024:.0f} KB)")
    print(f"Surahs covered : {len(surah_map)}/114")
    print(f"Elapsed        : {time.time() - started:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
