#!/usr/bin/env python3
"""
AI генерація вірусних текстів для thumbnails
Використовує Gemini/Claude для створення clickbait заголовків
"""

import os
import re
from typing import Optional, List
from pathlib import Path


def remove_emojis(text: str) -> str:
    """
    Видаляє всі emoji з тексту, бо PIL не може їх відобразити

    Args:
        text: Текст з можливими emoji

    Returns:
        Текст без emoji
    """
    # Regex для видалення emoji
    emoji_pattern = re.compile(
        "["
        u"\U0001F600-\U0001F64F"  # emoticons
        u"\U0001F300-\U0001F5FF"  # symbols & pictographs
        u"\U0001F680-\U0001F6FF"  # transport & map symbols
        u"\U0001F1E0-\U0001F1FF"  # flags (iOS)
        u"\U00002702-\U000027B0"
        u"\U000024C2-\U0001F251"
        u"\U0001F900-\U0001F9FF"  # Supplemental Symbols and Pictographs
        u"\U0001FA00-\U0001FA6F"  # Chess Symbols
        u"\U00002600-\U000026FF"  # Miscellaneous Symbols
        "]+",
        flags=re.UNICODE
    )
    return emoji_pattern.sub('', text).strip()


def generate_viral_thumbnail_text(
    content: str,
    platform: str = 'youtube',
    style: str = 'shocking',
    lang: str = 'en',
    max_length: int = 40
) -> str:
    """
    Генерує вірусний текст для thumbnail за допомогою AI

    Args:
        content: Контент відео (transcript або опис)
        platform: youtube, tiktok, instagram
        style: shocking, question, number, exposed, secret
        lang: en, uk, es, etc.
        max_length: Максимальна довжина

    Returns:
        Вірусний clickbait текст
    """

    # Power words по мовах
    power_words = {
        'en': ['SHOCKING', 'EXPOSED', 'SECRET', 'REVEALED', 'INSANE', 'CRAZY',
               'UNBELIEVABLE', 'MIND-BLOWING', 'VIRAL', 'BANNED', 'FORBIDDEN'],
        'uk': ['ШОКУЮЧЕ', 'РОЗКРИТО', 'СЕКРЕТ', 'БОЖЕВІЛЬНЕ', 'ВІРУСНЕ',
               'НЕЙМОВІРНО', 'ЗАБОРОНЕНЕ', 'ПРИГОЛОМШЛИВО', 'ТАЄМНИЦЯ', 'РОЗСЕКРЕЧЕНО'],
        'pl': ['SZOKUJĄCE', 'UJAWNIONE', 'SEKRET', 'NIESAMOWITE', 'WIRUSOWE',
               'ZAKAZANE', 'NIEWIARYGODNE'],
        'ru': ['ШОКИРУЮЩЕЕ', 'РАСКРЫТО', 'СЕКРЕТ', 'НЕВЕРОЯТНО', 'ВИРУСНОЕ',
               'ЗАПРЕЩЕНО', 'БЕЗУМИЕ'],
        'es': ['IMPACTANTE', 'SECRETO', 'REVELADO', 'INCREÍBLE', 'VIRAL',
               'PROHIBIDO', 'LOCURA'],
        'de': ['SCHOCKIEREND', 'ENTHÜLLT', 'GEHEIM', 'UNGLAUBLICH', 'VIRAL',
               'VERBOTEN', 'WAHNSINN'],
        'fr': ['CHOQUANT', 'RÉVÉLÉ', 'SECRET', 'INCROYABLE', 'VIRAL',
               'INTERDIT', 'FOLIE']
    }

    # Шаблони по стилях
    templates = {
        'shocking': [
            "SHOCKING: {topic}!",
            "This {topic} Will SHOCK You!",
            "MIND-BLOWING {topic} REVEALED!",
            "You WON'T BELIEVE This {topic}!"
        ],
        'question': [
            "What Happened to {topic}?!",
            "Why Did {topic} FAIL?",
            "Is {topic} REAL?!",
            "Can {topic} Actually Work?"
        ],
        'number': [
            "7 {topic} That Changed Everything!",
            "{topic}: The $100K Secret!",
            "I Tried {topic} For 30 Days...",
            "1000 People Tried {topic}!"
        ],
        'exposed': [
            "EXPOSED: The Truth About {topic}!",
            "{topic} Industry SECRETS Revealed!",
            "They DON'T Want You To Know {topic}!",
            "The REAL Reason Behind {topic}!"
        ],
        'secret': [
            "The SECRET to {topic} Nobody Tells You!",
            "FORBIDDEN {topic} Technique!",
            "Hidden {topic} HACK!",
            "SECRET {topic} Method LEAKED!"
        ]
    }

    # Вибираємо examples на основі платформи та мови
    if platform == 'youtube':
        if lang == 'uk':
            examples = """
Examples:
- "ЦЕ ЗМІНИЛО ВСЕ!"
- "ВИ НЕ ПОВІРИТЕ ЩО СТАЛОСЯ!"
- "ШОКУЮЧА ПРАВДА!"
- "Я СПРОБУВАВ ЦЕ 30 ДНІВ!"
- "ТАЄМНИЦЯ РОЗКРИТА!"
"""
        else:
            examples = """
Examples:
- "I GAVE AWAY $100,000!"
- "This Changed EVERYTHING!"
- "You WON'T BELIEVE What Happened..."
- "SHOCKING TRUTH REVEALED!"
- "I Tried This For 30 Days..."
"""
    elif platform == 'tiktok':
        if lang == 'uk':
            examples = """
Examples:
- "ЗАЧЕКАЙТЕ ДО КІНЦЯ!"
- "ЦЕ БОЖЕВІЛЛЯ!"
- "НЕ ТЕ ЩО Я ОЧІКУВАВ!"
- "ПОДИВІТЬСЯ ДО КІНЦЯ!"
"""
        else:
            examples = """
Examples:
- "WAIT FOR IT..."
- "THIS IS INSANE!"
- "POV: You discover..."
- "NOT WHAT I EXPECTED!"
- "WATCH TILL THE END!"
"""
    elif platform == 'instagram':
        if lang == 'uk':
            examples = """
Examples:
- "СЕКРЕТ ПРО ЯКИЙ НЕ ГОВОРЯТЬ!"
- "ОДИН ТРЮК ЗМІНИВ ВСЕ!"
- "ВАМ ТРЕБА ЦЕ ПОБАЧИТИ!"
- "ВІРУСНЕ НЕ ВИПАДКОВО!"
"""
        else:
            examples = """
Examples:
- "THE SECRET NOBODY TELLS YOU!"
- "This ONE Trick..."
- "GAME CHANGER!"
- "You NEED to see this!"
- "VIRAL FOR A REASON!"
"""
    else:
        examples = ""

    # Mapping мов для промпту
    lang_names = {
        'en': 'English',
        'uk': 'Ukrainian (Українська)',
        'pl': 'Polish (Polski)',
        'ru': 'Russian (Русский)',
        'es': 'Spanish (Español)',
        'de': 'German (Deutsch)',
        'fr': 'French (Français)'
    }

    lang_full = lang_names.get(lang, lang)

    prompt = f"""Create a SUPER VIRAL thumbnail text for {platform.upper()}.

Content summary: {content[:300]}

Style: {style}
Max length: {max_length} characters

CRITICAL REQUIREMENTS:
1. MUST write in {lang_full} language (lang code: {lang})
2. MUST be {max_length} characters or less
3. Use ALL CAPS for emphasis
4. Must be attention-grabbing and clickbaity
5. Use power words: {', '.join(power_words.get(lang, power_words['en'])[:5])}
6. Make it sound VIRAL like MrBeast, MKBHD, or trending TikToks
7. Keep it SHORT and PUNCHY
8. NO EMOJIS - use only text and punctuation (!?)

{examples}

Generate ONLY ONE line of text in {lang_full}, no quotes, no explanation:"""

    # Спробуємо з AI (пріоритет: Claude → Gemini → Fallback)
    text = None

    # Пріоритет 1: Claude (Anthropic)
    try:
        anthropic_key = os.getenv('ANTHROPIC_API_KEY')
        if anthropic_key:
            from anthropic import Anthropic

            client = Anthropic(api_key=anthropic_key)
            response = client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=100,
                temperature=0.9,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            text = response.content[0].text.strip()
            text = text.strip('"').strip("'").strip()

            # Видаляємо emoji (PIL не може їх відобразити)
            text = remove_emojis(text)

            if len(text) > max_length:
                text = text[:max_length-3] + "..."

            print(f"✨ Claude generated: {text}")
            return text
    except Exception as e:
        print(f"⚠️  Claude failed: {e}, trying Gemini...")

    # Пріоритет 2: Gemini
    try:
        import google.generativeai as genai

        gemini_key = os.getenv('GOOGLE_GEMINI_API_KEY')
        if gemini_key:
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel('gemini-pro')

            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.9,
                    max_output_tokens=50
                )
            )

            text = response.text.strip()
            text = text.strip('"').strip("'").strip()

            # Видаляємо emoji (PIL не може їх відобразити)
            text = remove_emojis(text)

            if len(text) > max_length:
                text = text[:max_length-3] + "..."

            print(f"✨ Gemini generated: {text}")
            return text
    except Exception as e:
        print(f"⚠️  Gemini failed: {e}, using fallback templates...")

    # Fallback - якщо всі AI провалилися, використовуємо шаблони
    import random
    import re

    # Витягуємо ключові слова з контенту (пропускаємо короткі та пунктуацію)
    words = content.split()
    # Очищаємо від пунктуації та фільтруємо короткі слова
    meaningful_words = [
        re.sub(r'[^\w\s]', '', word)
        for word in words
        if len(re.sub(r'[^\w\s]', '', word)) > 2
    ]

    # Беремо перші 2-3 значущі слова
    if len(meaningful_words) >= 3:
        topic = ' '.join(meaningful_words[:3])
    elif len(meaningful_words) >= 2:
        topic = ' '.join(meaningful_words[:2])
    elif len(meaningful_words) >= 1:
        topic = meaningful_words[0]
    else:
        topic = "THIS"

    # Вибираємо випадковий шаблон
    style_templates = templates.get(style, templates['shocking'])
    template = random.choice(style_templates)

    text = template.format(topic=topic.upper())

    # Обрізаємо
    if len(text) > max_length:
        text = text[:max_length-3] + "..."

    print(f"📝 Fallback template: {text}")
    return text


def generate_multiple_options(content: str, platform: str = 'youtube', count: int = 5) -> List[str]:
    """
    Генерує кілька варіантів тексту для вибору

    Args:
        content: Контент відео
        platform: Платформа
        count: Кількість варіантів

    Returns:
        Список варіантів тексту
    """
    styles = ['shocking', 'question', 'number', 'exposed', 'secret']
    options = []

    for i in range(count):
        style = styles[i % len(styles)]
        text = generate_viral_thumbnail_text(
            content=content,
            platform=platform,
            style=style,
            max_length=40
        )
        options.append(text)

    return options


def test_ai_generation():
    """Тестує AI генерацію"""
    print("\n" + "="*70)
    print("🤖 ТЕСТУВАННЯ AI ГЕНЕРАЦІЇ ВІРУСНИХ ТЕКСТІВ")
    print("="*70 + "\n")

    test_contents = [
        "Amazing new technology that changes everything about how we work",
        "Secret fitness hack that celebrities don't want you to know about",
        "I tried this viral trend for 30 days and here are the results",
        "The shocking truth about social media algorithms revealed"
    ]

    platforms = ['youtube', 'tiktok', 'instagram']

    for content in test_contents:
        print(f"\nContent: {content[:50]}...")
        print("-" * 70)

        for platform in platforms:
            text = generate_viral_thumbnail_text(
                content=content,
                platform=platform,
                style='shocking'
            )
            print(f"  {platform:12} → {text}")

        print()

    # Тест multiple options
    print("\n" + "="*70)
    print("📊 MULTIPLE OPTIONS TEST")
    print("="*70 + "\n")

    content = "Amazing productivity tips that will change your life"
    print(f"Content: {content}\n")

    options = generate_multiple_options(content, platform='youtube', count=5)

    for i, option in enumerate(options, 1):
        print(f"  Option {i}: {option}")


if __name__ == "__main__":
    test_ai_generation()
