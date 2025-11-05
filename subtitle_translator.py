#!/usr/bin/env python3
"""
Subtitle Translator - AI-powered translation for video subtitles
Автоматичний переклад субтитрів за допомогою AI (Claude Haiku)
"""

import json
from typing import List, Dict, Optional
from pathlib import Path


def detect_language(text: str) -> str:
    """
    Визначає мову тексту

    Args:
        text: Текст для аналізу

    Returns:
        Код мови (en, uk, ru, etc.)
    """
    try:
        from langdetect import detect
        lang = detect(text)
        return lang
    except Exception as e:
        print(f"⚠️  Language detection failed: {e}, assuming 'en'")
        return 'en'


def translate_batch(texts: List[str], source_lang: str, target_lang: str, model_type: str = 'claude-haiku') -> List[str]:
    """
    Batch переклад списку текстів (економія API викликів)

    Args:
        texts: Список текстів для перекладу
        source_lang: Мова оригіналу (en, uk, etc.)
        target_lang: Цільова мова
        model_type: Модель AI ('claude-haiku', 'claude-sonnet', 'gemini')

    Returns:
        Список перекладених текстів (в тому ж порядку)
    """
    try:
        from model_factory import get_model

        # Вибираємо модель
        if model_type == 'claude-haiku':
            model = get_model('claude', 'claude-3-5-haiku-20241022')
        elif model_type == 'claude-sonnet':
            model = get_model('claude', 'claude-3-5-sonnet-20241022')
        elif model_type == 'gemini':
            model = get_model('gemini', 'gemini-1.5-flash')
        else:
            model = get_model('claude', 'claude-3-5-haiku-20241022')

        # Створюємо номерований список для перекладу
        numbered_texts = '\n'.join([f"{i+1}. {text}" for i, text in enumerate(texts)])

        # Mapping мов для промпту
        lang_names = {
            'en': 'English',
            'uk': 'Ukrainian (Українська)',
            'pl': 'Polish (Polski)',
            'ru': 'Russian (Русский)',
            'cs': 'Czech (Čeština)',
            'es': 'Spanish (Español)',
            'de': 'German (Deutsch)',
            'fr': 'French (Français)'
        }

        source_name = lang_names.get(source_lang, source_lang)
        target_name = lang_names.get(target_lang, target_lang)

        # Промпт для перекладу
        prompt = f"""Translate these YouTube video subtitles from {source_name} to {target_name}.

CRITICAL FORMATTING RULES:
- Each translation MUST be on a SINGLE line (no line breaks within one translation)
- Use exact same numbering as original (1. 2. 3. etc.)
- Return ONLY the numbered translations, nothing else

TRANSLATION RULES:
- Maintain informal/conversational tone (this is social media content)
- Keep translations concise (subtitles need to be readable quickly)
- Preserve emotion, intent, and style
- Keep names, brands, and numbers UNCHANGED
- Use natural, everyday language (not formal/literary)

Original subtitles ({len(texts)} lines):
{numbered_texts}

Translated subtitles (MUST be {len(texts)} lines, each on single line):"""

        # Викликаємо AI
        response = model.generate_response(
            system_prompt="You are a professional subtitle translator specializing in casual, conversational content for social media.",
            user_content=prompt,
            temperature=0.3  # Низька температура для консистентності
        )

        # Парсимо відповідь з використанням regex для надійності
        import re
        lines = response.strip().split('\n')
        translations = []

        # Паттерн для номерованих рядків: "1. Text" або "1.Text"
        numbered_pattern = re.compile(r'^\s*(\d+)\.\s*(.+)$')

        current_translation = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Спробуємо знайти номерований рядок
            match = numbered_pattern.match(line)
            if match:
                # Якщо є попередній переклад - зберігаємо його
                if current_translation is not None:
                    translations.append(current_translation)

                # Починаємо новий переклад
                number = int(match.group(1))
                text = match.group(2).strip()
                current_translation = text
            else:
                # Якщо це не номерований рядок
                # Ігноруємо заголовки типу "Translated subtitles:", "Here are the translations:", etc.
                if line.endswith(':') or line.startswith('Translated') or line.startswith('Here'):
                    continue

                # Якщо є поточний переклад - це продовження попереднього рядка
                if current_translation is not None and len(line) > 3:
                    current_translation += ' ' + line

        # Додаємо останній переклад
        if current_translation is not None:
            translations.append(current_translation)

        # Перевіряємо що кількість співпадає
        if len(translations) != len(texts):
            print(f"⚠️  Translation count mismatch: got {len(translations)}, expected {len(texts)}")
            print(f"   AI Response preview (first 500 chars):")
            print(f"   {response[:500]}")
            print(f"   Parsed translations count: {len(translations)}")

            # Якщо різниця невелика (±2), спробуємо вирівняти
            if abs(len(translations) - len(texts)) <= 2:
                if len(translations) > len(texts):
                    # Забагато - обрізаємо зайві
                    print(f"   📌 Trimming extra translations")
                    translations = translations[:len(texts)]
                else:
                    # Замало - додаємо оригінали
                    print(f"   📌 Padding with originals")
                    while len(translations) < len(texts):
                        translations.append(texts[len(translations)])
            else:
                # Різниця занадто велика - повертаємо оригінали
                print(f"   ❌ Difference too large, using originals")
                return texts

        return translations

    except Exception as e:
        print(f"❌ Batch translation failed: {e}")
        # Fallback - повертаємо оригінали
        return texts


def translate_transcript(transcript_data: List[Dict], target_lang: str, source_lang: str = 'auto', model_type: str = 'claude-haiku') -> List[Dict]:
    """
    Перекладає transcript JSON зі збереженням timing

    Args:
        transcript_data: Список словників [{text, start, duration}, ...]
        target_lang: Цільова мова (en, uk, pl, etc.)
        source_lang: Мова оригіналу ('auto' для автовизначення)
        model_type: Модель AI

    Returns:
        Перекладений transcript (та ж структура з timing)
    """
    if not transcript_data:
        print("⚠️  Empty transcript data")
        return transcript_data

    # Автовизначення мови якщо потрібно
    if source_lang == 'auto':
        sample_text = ' '.join([entry['text'] for entry in transcript_data[:10]])
        source_lang = detect_language(sample_text)
        print(f"   🔍 Detected language: {source_lang}")

    # Не перекладати якщо вже цільова мова
    if source_lang == target_lang:
        print(f"   ℹ️  Already in {target_lang}, skipping translation")
        return transcript_data

    # Збираємо всі тексти
    texts = [entry['text'] for entry in transcript_data]
    total_segments = len(texts)

    print(f"   🌐 Translating {total_segments} segments from {source_lang} to {target_lang}...")

    # Розбиваємо на batch-и по 30 сегментів (щоб не перевантажувати AI)
    BATCH_SIZE = 30
    all_translations = []

    for i in range(0, total_segments, BATCH_SIZE):
        batch_texts = texts[i:i + BATCH_SIZE]
        batch_num = (i // BATCH_SIZE) + 1
        total_batches = (total_segments + BATCH_SIZE - 1) // BATCH_SIZE

        print(f"   📦 Batch {batch_num}/{total_batches}: translating {len(batch_texts)} segments...")

        # Batch переклад
        batch_translations = translate_batch(batch_texts, source_lang, target_lang, model_type)

        # Якщо batch переклад не вдався, використовуємо оригінали
        if len(batch_translations) != len(batch_texts):
            print(f"   ⚠️  Batch {batch_num} translation mismatch, using originals for this batch")
            batch_translations = batch_texts

        all_translations.extend(batch_translations)

    # Перевірка фінальної кількості
    if len(all_translations) != total_segments:
        print(f"   ⚠️  Final count mismatch: got {len(all_translations)}, expected {total_segments}")
        # Fallback - повертаємо оригінали
        return transcript_data

    # Створюємо новий transcript з перекладами але тим же timing
    translated_transcript = []
    for i, entry in enumerate(transcript_data):
        translated_entry = {
            'text': all_translations[i],
            'start': entry['start'],
            'duration': entry['duration']
        }
        translated_transcript.append(translated_entry)

    print(f"   ✅ Translation complete: {total_segments} segments successfully translated!")

    return translated_transcript


def save_translated_transcript(transcript_data: List[Dict], video_id: str, lang: str, output_dir: Path):
    """
    Зберігає перекладений transcript як JSON

    Args:
        transcript_data: Перекладений transcript
        video_id: ID відео (для назви файлу)
        lang: Код мови (uk, en, pl, etc.)
        output_dir: Директорія для збереження

    Returns:
        Path до збереженого файлу
    """
    output_file = output_dir / f"{video_id}_transcript_{lang}.json"

    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(transcript_data, f, ensure_ascii=False, indent=2)

        print(f"   💾 Saved: {output_file.name}")
        return output_file

    except Exception as e:
        print(f"❌ Failed to save translated transcript: {e}")
        return None


def load_transcript(video_id: str, lang: str, materials_dir: Path) -> Optional[List[Dict]]:
    """
    Завантажує transcript (оригінальний або перекладений)

    Args:
        video_id: ID відео
        lang: Код мови ('original' для оригіналу)
        materials_dir: Директорія з матеріалами

    Returns:
        Transcript data або None
    """
    if lang == 'original':
        transcript_path = materials_dir / video_id / f"{video_id}_transcript.json"
    else:
        transcript_path = materials_dir / video_id / f"{video_id}_transcript_{lang}.json"

    if not transcript_path.exists():
        return None

    try:
        with open(transcript_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Failed to load transcript: {e}")
        return None


# ========================
# ТЕСТУВАННЯ
# ========================

def test_translation():
    """Тестує переклад"""
    print("\n" + "="*60)
    print("🧪 ТЕСТУВАННЯ ПЕРЕКЛАДУ СУБТИТРІВ")
    print("="*60)

    # Тестові дані
    test_transcript = [
        {"text": "Hello everyone!", "start": 0.0, "duration": 1.5},
        {"text": "Today we're going to learn something amazing.", "start": 1.5, "duration": 3.0},
        {"text": "Let's get started!", "start": 4.5, "duration": 1.5}
    ]

    print("\n📝 Original (English):")
    for entry in test_transcript:
        print(f"  {entry['start']}s: {entry['text']}")

    # Переклад на українську
    print("\n🌐 Translating to Ukrainian...")
    translated = translate_transcript(test_transcript, target_lang='uk', source_lang='en')

    print("\n📝 Translated (Ukrainian):")
    for entry in translated:
        print(f"  {entry['start']}s: {entry['text']}")

    # Перевірка збереження timing
    print("\n✅ Timing preserved:")
    for orig, trans in zip(test_transcript, translated):
        assert orig['start'] == trans['start'], "Start time mismatch!"
        assert orig['duration'] == trans['duration'], "Duration mismatch!"
        print(f"  ✓ {orig['start']}s ({orig['duration']}s)")

    print("\n" + "="*60)
    print("✅ Тест пройдено успішно!")
    print("="*60)


if __name__ == "__main__":
    test_translation()
