import csv
import gzip
import json
import os
from datetime import datetime, timezone

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DEFAULT_CSV = os.path.join(ROOT_DIR, 'word_by_word_full.csv')
OUT_DIR = os.path.join(ROOT_DIR, 'data', 'wbw')

LANGUAGE_SPECS = [
    ('en_meaning', 'en', 'en', 'English', 'English', 'ltr', True, True),
    ('ur_meaning', 'ur', 'ur', 'Urdu', 'اردو', 'rtl', True, True),
    ('pashto_text', 'ps', 'ps', 'Pashto', 'پښتو', 'rtl', True, True),
    ('pashto_bannu', 'ps-bannu', 'ps', 'Pashto (Bannu)', 'پښتو (بنو)', 'rtl', False, True),
    ('id_meaning', 'id', 'id', 'Indonesian', 'Bahasa Indonesia', 'ltr', False, True),
    ('bn_meaning', 'bn', 'bn', 'Bengali', 'বাংলা', 'ltr', False, True),
    ('tr_meaning', 'tr', 'tr', 'Turkish', 'Türkçe', 'ltr', False, True),
    ('hi_meaning', 'hi', 'hi', 'Hindi', 'हिन्दी', 'ltr', False, True),
    ('fa_meaning', 'fa', 'fa', 'Persian', 'فارسی', 'rtl', False, True),
    ('ms_meaning', 'ms', 'ms', 'Malay', 'Bahasa Melayu', 'ltr', False, True),
    ('fr_meaning', 'fr', 'fr', 'French', 'Français', 'ltr', False, True),
    ('es_meaning', 'es', 'es', 'Spanish', 'Español', 'ltr', False, True),
    ('de_meaning', 'de', 'de', 'German', 'Deutsch', 'ltr', False, False),
    ('ru_meaning', 'ru', 'ru', 'Russian', 'Русский', 'ltr', False, False),
    ('zh_meaning', 'zh', 'zh', 'Chinese', '中文', 'ltr', False, False),
    ('pt_meaning', 'pt', 'pt', 'Portuguese', 'Português', 'ltr', False, False),
    ('ja_meaning', 'ja', 'ja', 'Japanese', '日本語', 'ltr', False, False),
    ('ko_meaning', 'ko', 'ko', 'Korean', '한국어', 'ltr', False, False),
    ('it_meaning', 'it', 'it', 'Italian', 'Italiano', 'ltr', False, False),
    ('nl_meaning', 'nl', 'nl', 'Dutch', 'Nederlands', 'ltr', False, False),
    ('ta_meaning', 'ta', 'ta', 'Tamil', 'தமிழ்', 'ltr', False, False),
    ('ml_meaning', 'ml', 'ml', 'Malayalam', 'മലയാളം', 'ltr', False, False),
    ('pa_meaning', 'pa', 'pa', 'Punjabi', 'ਪੰਜਾਬੀ', 'ltr', False, False),
    ('sd_meaning', 'sd', 'sd', 'Sindhi', 'سنڌي', 'rtl', False, False),
    ('ku_meaning', 'ku', 'ku', 'Kurdish', 'کوردی', 'rtl', False, False),
    ('bs_meaning', 'bs', 'bs', 'Bosnian', 'Bosanski', 'ltr', False, False),
    ('uz_meaning', 'uz', 'uz', 'Uzbek', 'Oʻzbekcha', 'ltr', False, False),
    ('az_meaning', 'az', 'az', 'Azerbaijani', 'Azərbaycan', 'ltr', False, False),
    ('kk_meaning', 'kk', 'kk', 'Kazakh', 'Қазақша', 'ltr', False, False),
    ('sw_meaning', 'sw', 'sw', 'Swahili', 'Kiswahili', 'ltr', False, False),
    ('ha_meaning', 'ha', 'ha', 'Hausa', 'Hausa', 'ltr', False, False),
    ('so_meaning', 'so', 'so', 'Somali', 'Soomaali', 'ltr', False, False),
    ('sq_meaning', 'sq', 'sq', 'Albanian', 'Shqip', 'ltr', False, False),
    ('pl_meaning', 'pl', 'pl', 'Polish', 'Polski', 'ltr', False, False),
    ('sv_meaning', 'sv', 'sv', 'Swedish', 'Svenska', 'ltr', False, False),
    ('th_meaning', 'th', 'th', 'Thai', 'ไทย', 'ltr', False, False),
    ('vi_meaning', 'vi', 'vi', 'Vietnamese', 'Tiếng Việt', 'ltr', False, False),
    ('tl_meaning', 'tl', 'tl', 'Filipino', 'Tagalog', 'ltr', False, False),
    ('uk_meaning', 'uk', 'uk', 'Ukrainian', 'Українська', 'ltr', False, False),
    ('am_meaning', 'am', 'am', 'Amharic', 'አማርኛ', 'ltr', False, False),
    ('roman_urdu_meaning', 'ur-roman', 'ur-Latn', 'Roman Urdu', 'اردو (رومن)', 'ltr', True, True),
]


def write_array_json(path, values):
    payload = json.dumps(values, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    with open(path, 'wb') as out:
        out.write(payload)
    gz_size = len(gzip.compress(payload, compresslevel=6))
    return len(payload), gz_size


def build():
    if not os.path.exists(DEFAULT_CSV):
        raise FileNotFoundError(f'Missing source CSV: {DEFAULT_CSV}')

    os.makedirs(OUT_DIR, exist_ok=True)

    with open(DEFAULT_CSV, 'r', encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        headers = next(reader)
        col_index = {h.strip(): i for i, h in enumerate(headers)}

        for col_name, *_ in LANGUAGE_SPECS:
            if col_name not in col_index:
                raise KeyError(f'Missing expected column: {col_name}')
        if 'word_transliteration' not in col_index:
            raise KeyError('Missing expected column: word_transliteration')

        trlit_idx = col_index['word_transliteration']
        wid_idx = col_index['word_id']

        trlit_values = []
        lang_values = {spec[1]: [] for spec in LANGUAGE_SPECS}
        expected_id = 1

        for row in reader:
            if not row:
                continue
            wid = int(row[wid_idx])
            if wid != expected_id:
                raise ValueError(f'Non-sequential word_id: got {wid}, expected {expected_id}')
            expected_id += 1
            trlit_values.append(row[trlit_idx].strip())
            for col_name, code, *_ in LANGUAGE_SPECS:
                lang_values[code].append(row[col_index[col_name]].strip())

    word_count = expected_id - 1
    trlit_bytes, trlit_gz = write_array_json(os.path.join(OUT_DIR, 'trlit.json'), trlit_values)

    languages_meta = []
    total_raw = trlit_bytes
    total_gz = trlit_gz

    for col_name, code, bcp47, label, native_label, direction, is_default, is_popular in LANGUAGE_SPECS:
        filename = f'{code}.json'
        raw_bytes, gz_bytes = write_array_json(os.path.join(OUT_DIR, filename), lang_values[code])
        total_raw += raw_bytes
        total_gz += gz_bytes
        languages_meta.append({
            'code': code,
            'lang': bcp47,
            'label': label,
            'nativeLabel': native_label,
            'dir': direction,
            'file': filename,
            'bytes': raw_bytes,
            'gzBytes': gz_bytes,
            'default': is_default,
            'popular': is_popular,
        })

    manifest = {
        'version': 1,
        'generatedAt': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'wordCount': word_count,
        'defaultLangs': ['en', 'ur', 'ps', 'ur-roman'],
        'translit': {
            'code': 'trlit',
            'file': 'trlit.json',
            'bytes': trlit_bytes,
            'gzBytes': trlit_gz,
        },
        'totalBytes': total_raw,
        'totalGzBytes': total_gz,
        'languages': languages_meta,
    }

    manifest_path = os.path.join(OUT_DIR, 'manifest.json')
    with open(manifest_path, 'w', encoding='utf-8') as out:
        json.dump(manifest, out, ensure_ascii=False, separators=(',', ':'))

    print(
        f'Generated data/wbw: {len(languages_meta)} languages + trlit.json + manifest.json '
        f'({word_count} words, {total_raw / (1024 * 1024):.2f} MB raw, {total_gz / (1024 * 1024):.2f} MB gzip).'
    )


if __name__ == '__main__':
    build()
