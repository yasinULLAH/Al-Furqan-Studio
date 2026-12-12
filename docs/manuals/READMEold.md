<div align="center">

# Nur Al-Quran Studio — Archived Manual

**Offline-First Quranic Study, Annotation, Memorization & Analysis Suite**

[Main Documentation (README.md)](../../README.md) · [English Manual](#english-manual) · [اردو دستیاب دستاویز](#urdu-manual)

</div>

> **Archived Reference Note**
>
> This archived manual preserves the original standalone Nur Al-Quran Offline Guide alongside a summary of later modules. For the full current documentation, see the root [README.md](../../README.md).

<div dir="rtl" align="right">

> **محفوظ شدہ دستی دستاویز کا نوٹ**
>
> یہ فائل اصل نور القرآن آفلائن گائیڈ اور بعد میں شامل ہونے والی سہولیات کا ریکارڈ محفوظ رکھتی ہے۔ مکمل اور تازہ ترین دستاویز کے لیے مرکزی [README.md](../../README.md) ملاحظہ کریں۔

</div>

<div align="center">
<img src="../media/screenshots/pic (1).png" width="32%" alt="Screenshot 1" />
<img src="../media/screenshots/pic (2).png" width="32%" alt="Screenshot 2" />
<img src="../media/screenshots/pic (3).png" width="32%" alt="Screenshot 3" />
<img src="../media/screenshots/pic (4).png" width="32%" alt="Screenshot 4" />
<img src="../media/screenshots/pic (5).png" width="32%" alt="Screenshot 5" />
<img src="../media/screenshots/pic (6).png" width="32%" alt="Screenshot 6" />
<img src="../media/screenshots/pic (7).png" width="32%" alt="Screenshot 7" />
<img src="../media/screenshots/pic (8).png" width="32%" alt="Screenshot 8" />
<img src="../media/screenshots/pic (9).png" width="32%" alt="Screenshot 9" />
</div>

---

<a id="english-manual"></a>

## English Manual

### Core Capabilities
- **Offline Architecture**: Pure client-side HTML/JS/CSS app backed by IndexedDB and a PWA service worker.
- **Complete Quran Text & Translations**: Arabic corpus paired with Urdu, English, Bengali, Pashto, word-by-word meanings, optional transliteration, and client-side Tajweed coloring.
- **Personal Tafsir Builder**: Verse-level commentary authoring with annotation tags, verse quotations, search filters, auto-save, and DOCX/Markdown/PDF export.
- **Thematic Linker Pro & Root Word Analyzer**: Hierarchical themes, 40 curated starter topics, theme synthesis, interactive `vis.js` graphs, and normalized Arabic root search.
- **Memorization Hub (Hifz 2.0)**: Spaced repetition scheduling, active recall / blindfold modes, and bulk Surah controls.
- **Quranic Games & Exams**: Recitation Practice, Ayah Typing Challenge, Flashcard & Memory Match, Takmil al-Ayah Jigsaw, Nazm-ul-Ayah Jumble, Ayah-Translation Match, Lughat-ul-Nur Word Whiz, and a timed Assessment Studio (5, 8, or 12 questions).
- **Recitation, Goals, Reporting & Duas**: Comparative Qari studio, 3–365 day Khatam planner, 11 goal types, analytics dashboard, quick bookmarks, and **81 curated Qur'anic Duas** (all 42 Rabbana + 39 Prophetic & Qur'anic supplications).
- **Zero-Backend Sync & Platform**: Multi-tier Gun.js / MQTT / WebRTC / Bluetooth CRDT synchronization, portable Base64 Sync Codes, PWA (`v16` cache), plus Android APK and Windows portable EXE builds.

### Legacy PHP + SQLite Edition (`index9new.php`)
The repository also archives the legacy PHP 7.4+ and SQLite (`quran4.db`) multi-role edition under `archive/php-versions/`.

- **Core Tables**: `ayahs`, `words`, `word_meta`, `users`
- **Content Tables**: `tafsir`, `themes`, `bookmarks`, `root_analysis`
- **Activity Tables**: `recitation_log`, `hifz_progress`, `contributions`
- **User Roles**: Public access, Registered Users, Ulama moderation, and Admin panel.

<video src="../media/videos/Quran-Study-App in php index9new.php file.mp4" style="width: 100%; height: auto; min-height: 360px;" controls></video>

---

<a id="urdu-manual"></a>

<div dir="rtl" align="right">

## اردو دستاویز (محفوظ شدہ خلاصہ)

### بنیادی خصوصیات
- **مکمل آفلائن نظام**: خالص HTML، CSS، JavaScript اور IndexedDB پر مبنی سنگل فائل اسٹوڈیو مع PWA سروس ورکر (`v16`)۔
- **قرآنی متن اور تراجم**: عربی متن کے ساتھ اردو، انگریزی، بنگالی اور پشتو تراجم، لفظ بہ لفظ معانی، اختیاری لاطینی تلفظ اور تجوید کے رنگ۔
- **ذاتی تفسیر اور موضوعات**: ہر آیت پر ذاتی نوٹس، ٹیگ فلٹرز، DOCX/Markdown/PDF ایکسپورٹ، موضوعاتی درجہ بندی اور عربی جڑ (Root Word) کا گراف تجزیہ۔
- **حفظ، ختم پلانر اور تلاوت**: ایس آر ایس حفظ شیڈول، بلائنڈ فولڈ مشق، تقابلی قاری اسٹوڈیو، 3 تا 365 دن کا ختم پلانر، رپورٹنگ چارٹس اور **81 منتخب قرآنی دعائیں** (تمام 42 ربنا اور 39 انبیائی دعائیں)۔
- **گیمز، امتحان اور ڈیوائس سنک**: سات آفلائن قرآنی گیمز، ٹائمر والا امتحانی نظام، اور بغیر سرور کثیر سطحی CRDT سنک۔

### پرانا PHP اور SQLite ورژن
اس ریپازٹری میں `archive/php-versions/` کے تحت پرانا PHP 7.4+ اور SQLite (`quran4.db`) ورژن بھی حوالے کے لیے محفوظ ہے۔

</div>

---

<div align="center">

Released under the [MIT License](../../LICENSE) · **Nur Al-Quran Studio**

*"And We have certainly made the Qur'an easy for remembrance, so is there any who will remember?" — Al-Qamar 54:17*

<p dir="rtl">«اور بے شک ہم نے قرآن کو نصیحت حاصل کرنے کے لیے آسان کر دیا ہے، پس کیا کوئی نصیحت قبول کرنے والا ہے؟» — القمر ۵۴:۱۷</p>

</div>
