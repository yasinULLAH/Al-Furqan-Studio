#!/usr/bin/env python3
"""
Build the Nur Al-Quran Studio "Maktaba Duas" bundle (Hisn al-Hasin + adhkar).

Source : ../Maktaba Jibreel Andriod Version With Books and info/duas_dataset/duas_books.jsonl
Output : data/maktaba/duas/duas.json

Collections produced:
  * adhkar — structured morning/evening masnoon adhkar from book 5199
             ("Anwar-e-Subah-o-Sham"), parsed from its "(1)―" numbered entries,
             <hd> Arabic blocks, "ترجمہ:" translations and "فائدہ" virtues.
  * hisn   — Hisn al-Hasin Urdu translation (book 3959) as a chaptered book,
             with its 256-entry TOC and all 359 pages.

Arabic segments are wrapped in [[AR]]…[[/AR]] markers and headings in
[[H]]…[[/H]] so the front-end can render them safely (escape first, then
convert markers) without trusting raw markup.

Usage:
    python tools/scripts/build_maktaba_duas_data.py
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
APP_ROOT = os.path.dirname(os.path.dirname(HERE))
DEFAULT_SOURCE = os.path.join(
    os.path.dirname(APP_ROOT),
    "Maktaba Jibreel Andriod Version With Books and info",
    "duas_dataset",
    "duas_books.jsonl",
)
DEFAULT_OUT = os.path.join(APP_ROOT, "data", "maktaba", "duas")

AR_BLOCK = re.compile(r"<(hd|qr|qd|ad|quran)>(.*?)</\1>", re.S)
HEAD_BLOCK = re.compile(r"<(urh1|urh2)>(.*?)</\1>", re.S)
SHORT_AR = re.compile(r"<arh1>(.*?)</arh1>", re.S)
REF_BLOCK = re.compile(r"<arref>(.*?)</arref>", re.S)
OTHER_TAG = re.compile(r"</?(?!\[\[)[a-zA-Z][^>]*>")
ENTRY_MARK = re.compile(r"\((\d{1,3})\)\s*[—–―‒-]")
PAGE_MARK = "\x01P\x01"
SECTION_MAX = 90

VIRTUE_HEAD = re.compile(r"^(?:فائدہ|فضیلت|فضىلت|فوائد|نوٹ|فائده)\s*[:：۔]?\s*")


def tidy(text: str) -> str:
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t\u00a0]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def tidy_urdu(text: str) -> str:
    text = tidy(text)
    text = re.sub(r"^[\s\"'”“‘’«»:：.,،;؛\-–—]+", "", text)
    text = re.sub(r"^ترجمہ\s*[:：]?\s*", "", text)
    text = re.sub(r"^[\s\"'”“‘’«»:：.,،;؛\-–—]+", "", text)
    return text.strip()


def tidy_virtue(text: str) -> str:
    text = tidy(text)
    text = VIRTUE_HEAD.sub("", text)
    text = re.sub(r"^[\s:：.،;؛\-–—]+", "", text)
    return text.strip()


def tidy_section(text: str) -> str:
    text = tidy(text)
    text = re.sub(r"^[\s\"'”“‘’«»:：.،;؛\-–—]+", "", text)
    text = re.sub(r"[\s\"'”“‘’«»:：.,،;؛\-–—]+$", "", text)
    return text.strip()


def tokenise(text: str) -> str:
    """Replace markup with \x01 markers we can split on later."""
    text = SHORT_AR.sub(" ", text)  # short duplicate form of the dua
    text = AR_BLOCK.sub(lambda m: "\x01A\x01" + m.group(2).strip() + "\x01/A\x01", text)
    text = HEAD_BLOCK.sub(lambda m: "\x01H\x01" + m.group(2).strip() + "\x01/H\x01", text)
    text = REF_BLOCK.sub(lambda m: " (" + m.group(1).strip() + ") ", text)
    return OTHER_TAG.sub(" ", text)


MARK = re.compile(r"\x01(/?)([AH])\x01")


def split_marked(text: str) -> list[dict]:
    """Flatten markup into ordered segments: text / ar / head."""
    out: list[dict] = []
    pos = 0
    while True:
        m = MARK.search(text, pos)
        if not m:
            tail = text[pos:]
            if tail.strip():
                out.append({"type": "text", "text": tidy(tail)})
            return out
        if m.group(1) == "":
            chunk = text[pos:m.start()]
            if chunk.strip():
                out.append({"type": "text", "text": tidy(chunk)})
            state = m.group(2)
            start = m.end()
            close = re.search(r"\x01/" + state + r"\x01", text[start:])
            if not close:
                return out
            body = text[start:start + close.start()]
            if body.strip():
                out.append({"type": "ar" if state == "A" else "head", "text": tidy(body)})
            pos = start + close.end()
        else:
            pos = m.end()


def pages_of(book: dict) -> list[dict]:
    return sorted(book.get("pages") or [], key=lambda p: int(p.get("page") or 0))


def first_sentence(text: str, limit: int = 96) -> str:
    text = tidy_urdu(text)
    cut = re.split(r"(?<=۔)", text, maxsplit=1)[0]
    cut = cut.strip() or text
    if len(cut) > limit:
        cut = cut[:limit].rsplit(" ", 1)[0].rstrip("، ,؛;") + "…"
    return cut


def parse_adhkar(book: dict) -> list[dict]:
    """Parse book 5199 — duas are introduced by '(N)―' markers."""
    stream_parts: list[str] = []
    for pg in pages_of(book):
        stream_parts.append(PAGE_MARK + str(pg.get("page")))
        stream_parts.append(tokenise(pg.get("text") or ""))
    stream = "\n".join(stream_parts)

    entries: list[dict] = []
    section = ""
    current: dict | None = None
    started = False
    page = 0

    def push() -> None:
        nonlocal current
        if not current:
            return
        ar = tidy("\n".join(current["ar"]))
        ur_raw = tidy("\n".join(current["text"]))
        virtue = tidy_virtue("\n".join(current["virtue"]))

        repeat = ""
        for _ in range(2):
            ur_raw = tidy_urdu(ur_raw)
            m = re.match(r"^\(([^)]{1,24})\)\s*", ur_raw)
            if m and ("مرتبہ" in m.group(1) or "بار" in m.group(1)):
                repeat = m.group(1).strip()
                ur_raw = ur_raw[m.end():]
                continue
            break
        ur_raw = tidy_urdu(ur_raw)

        junk = not ur_raw or not re.search(r"[\u0600-\u06FFa-zA-Z]{3,}", ur_raw)
        if junk and not virtue and len(ar) < 30:
            current = None
            return
        if ar and (not junk or virtue):
            entries.append({
                "n": current["n"],
                "section": current["section"],
                "ar": ar,
                "ur": "" if junk else ur_raw,
                "virtue": virtue,
                "repeat": repeat,
                "page": current["page"],
            })
        current = None

    for block in stream.split(PAGE_MARK):
        if not block.strip():
            continue
        head, _, rest = block.partition("\n")
        if head.strip().isdigit():
            page = int(head.strip())
            block = rest
        for seg in split_marked(block):
            if seg["type"] == "head":
                heading = tidy_section(seg["text"])
                if VIRTUE_HEAD.match(heading) or "حقوق" in heading:
                    if current is not None:
                        current["phase"] = "virtue"
                    continue
                if (heading and len(heading) <= SECTION_MAX
                        and "\x01" not in heading and "[" not in heading):
                    section = heading
                continue

            if seg["type"] == "ar":
                if not started:
                    continue
                if current is None:
                    current = {"n": 0, "section": section, "ar": [], "text": [],
                               "virtue": [], "phase": "ur", "page": page}
                current["ar"].append(seg["text"])
                continue

            text = seg["text"]
            pieces = ENTRY_MARK.split(text)
            if len(pieces) == 1:
                if started and current is not None:
                    target = current["virtue"] if current["phase"] == "virtue" else current["text"]
                    target.append(text)
                continue

            before = pieces[0]
            if started and current is not None and before.strip():
                target = current["virtue"] if current["phase"] == "virtue" else current["text"]
                target.append(before)

            idx = 1
            while idx < len(pieces):
                num = int(pieces[idx])
                body = pieces[idx + 1] if idx + 1 < len(pieces) else ""
                push()
                started = True
                current = {"n": num, "section": section, "ar": [], "text": [],
                           "virtue": [], "phase": "ur", "page": page}
                if body.strip():
                    current["text"].append(body)
                idx += 2

    push()

    # de-duplicate repeated duas (page boundaries repeat a heading)
    unique: list[dict] = []
    seen = set()
    for e in entries:
        key = (e["section"], e["ar"][:120], e["ur"][:80])
        if key in seen:
            continue
        seen.add(key)
        e["title"] = first_sentence(e["ur"]) or first_sentence(e["ar"]) or "مسنون دعا"
        unique.append(e)
    return unique


def build_hisn_book(book: dict) -> dict:
    pages = []
    for pg in pages_of(book):
        raw = pg.get("text") or ""
        raw = AR_BLOCK.sub(lambda m: "[[AR]]" + tidy(m.group(2)) + "[[/AR]]", raw)
        raw = HEAD_BLOCK.sub(lambda m: "[[H]]" + tidy(m.group(2)) + "[[/H]]", raw)
        raw = REF_BLOCK.sub(lambda m: " (" + tidy(m.group(1)) + ") ", raw)
        raw = OTHER_TAG.sub(" ", raw)
        pages.append({"p": int(pg.get("page") or 0), "t": tidy(raw)})

    toc = []
    seen = set()
    for item in book.get("toc") or []:
        heading = tidy(HEAD_BLOCK.sub(r"\2", item.get("heading") or ""))
        raw_page = str(item.get("page") or "")
        page = int(raw_page) if raw_page.isdigit() else 0
        key = (heading, page)
        if not heading or key in seen:
            continue
        seen.add(key)
        toc.append({"h": heading, "p": page})

    return {
        "id": "hisn",
        "kind": "book",
        "bookId": book["id"],
        "title": "حصن حصین (Hisn al-Hasin)",
        "subtitle": "Hisn al-Hasin — Urdu translation, chapter by chapter",
        "author": book.get("author") or "",
        "publisher": book.get("publisher") or "",
        "pageCount": book.get("page_count") or 0,
        "toc": toc,
        "pages": pages,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=DEFAULT_SOURCE)
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()

    if not os.path.exists(args.source):
        print(f"ERROR: source not found: {args.source}", file=sys.stderr)
        return 1

    wanted = {"5199", "3959"}
    books: dict[str, dict] = {}
    with open(args.source, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            book = json.loads(line)
            if book["id"] in wanted:
                books[book["id"]] = book
                if len(books) == len(wanted):
                    break

    missing = wanted - set(books)
    if missing:
        print(f"WARNING: missing books: {sorted(missing)}", file=sys.stderr)

    collections = []

    if "5199" in books:
        entries = parse_adhkar(books["5199"])
        sections = []
        for e in entries:
            if e["section"] and e["section"] not in sections:
                sections.append(e["section"])
        collections.append({
            "id": "adhkar",
            "kind": "entries",
            "bookId": "5199",
            "title": "Masnoon Adhkar — Morning & Evening",
            "subtitle": "انوار صبح و شام — صبح و شام کی مسنون دعائیں",
            "author": books["5199"].get("author") or "",
            "sections": sections,
            "entries": entries,
        })

    if "3959" in books:
        collections.append(build_hisn_book(books["3959"]))

    payload = {
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source": "Maktaba Jibreel — duas_dataset",
        "collections": collections,
    }

    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, "duas.json")
    with open(path, "w", encoding="utf-8") as out:
        json.dump(payload, out, ensure_ascii=False, separators=(",", ":"))

    for col in collections:
        if col["kind"] == "entries":
            print(f"{col['id']:8s} entries={len(col['entries']):4d} "
                  f"sections={len(col['sections']):2d} {col['title']}")
            for s in col["sections"]:
                print(f"          · {s}")
        else:
            print(f"{col['id']:8s} pages={len(col['pages']):4d} "
                  f"toc={len(col['toc']):3d} {col['title']}")
    print(f"Written: {path} ({os.path.getsize(path) / 1e6:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
