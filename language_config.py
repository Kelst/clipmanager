"""
Language Configuration - Мультимовна підтримка для clipManager

Підтримувані мови: 🇺🇦 🇬🇧 🇵🇱 🇨🇿 🇪🇸 🇩🇪 🇫🇷
Український, Англійська, Польська, Чеська, Іспанська, Німецька, Французька
"""

from typing import Dict, List, Optional


# ========================
# SUPPORTED LANGUAGES
# ========================

SUPPORTED_LANGUAGES = {
    'uk': {
        'name': 'Українська',
        'name_en': 'Ukrainian',
        'flag': '🇺🇦',
        'script': 'cyrillic',
        'font_family': 'Arial Unicode MS',  # Підтримує кирилицю
        'youtube_code': 'uk',
        'elevenlabs_code': 'uk'
    },
    'en': {
        'name': 'English',
        'name_en': 'English',
        'flag': '🇬🇧',
        'script': 'latin',
        'font_family': 'Impact',
        'youtube_code': 'en',
        'elevenlabs_code': 'en'
    },
    'pl': {
        'name': 'Polski',
        'name_en': 'Polish',
        'flag': '🇵🇱',
        'script': 'latin',
        'font_family': 'Arial',
        'youtube_code': 'pl',
        'elevenlabs_code': 'pl'
    },
    'cs': {
        'name': 'Čeština',
        'name_en': 'Czech',
        'flag': '🇨🇿',
        'script': 'latin',
        'font_family': 'Arial',
        'youtube_code': 'cs',
        'elevenlabs_code': 'cs'
    },
    'es': {
        'name': 'Español',
        'name_en': 'Spanish',
        'flag': '🇪🇸',
        'script': 'latin',
        'font_family': 'Arial',
        'youtube_code': 'es',
        'elevenlabs_code': 'es'
    },
    'de': {
        'name': 'Deutsch',
        'name_en': 'German',
        'flag': '🇩🇪',
        'script': 'latin',
        'font_family': 'Arial',
        'youtube_code': 'de',
        'elevenlabs_code': 'de'
    },
    'fr': {
        'name': 'Français',
        'name_en': 'French',
        'flag': '🇫🇷',
        'script': 'latin',
        'font_family': 'Arial',
        'youtube_code': 'fr',
        'elevenlabs_code': 'fr'
    }
}


# ========================
# HASHTAGS BY LANGUAGE
# ========================

POPULAR_HASHTAGS = {
    'uk': [
        '#вірусне', '#тренди', '#україна', '#shorts', '#tikток',
        '#лайфхаки', '#цікаве', '#новини', '#топ', '#viral'
    ],
    'en': [
        '#viral', '#trending', '#fyp', '#foryou', '#shorts',
        '#lifehack', '#amazing', '#mustwatch', '#top', '#new'
    ],
    'pl': [
        '#viral', '#polska', '#trending', '#ciekawe', '#shorts',
        '#lifehack', '#musisz', '#top', '#nowe', '#fyp'
    ],
    'cs': [
        '#viral', '#česko', '#trending', '#zajímavé', '#shorts',
        '#lifehack', '#musíš', '#top', '#nové', '#fyp'
    ],
    'es': [
        '#viral', '#españa', '#tendencia', '#interesante', '#shorts',
        '#lifehack', '#increíble', '#top', '#nuevo', '#fyp'
    ],
    'de': [
        '#viral', '#deutschland', '#trending', '#interessant', '#shorts',
        '#lifehack', '#unglaublich', '#top', '#neu', '#fyp'
    ],
    'fr': [
        '#viral', '#france', '#tendance', '#intéressant', '#shorts',
        '#lifehack', '#incroyable', '#top', '#nouveau', '#fyp'
    ]
}


# ========================
# CTA (CALL TO ACTION) PHRASES
# ========================

CTA_PHRASES = {
    'uk': {
        'follow': 'Підписуйся на більше!',
        'like': 'Лайк якщо подобається!',
        'share': 'Поділись з друзями!',
        'comment': 'Пиши в коментах!',
        'part2': 'Частина 2 скоро!',
        'wait': 'Зачекай до кінця!'
    },
    'en': {
        'follow': 'Follow for more!',
        'like': 'Like if you enjoyed!',
        'share': 'Share with friends!',
        'comment': 'Comment below!',
        'part2': 'Part 2 coming soon!',
        'wait': 'Wait till the end!'
    },
    'pl': {
        'follow': 'Obserwuj po więcej!',
        'like': 'Zostaw like!',
        'share': 'Udostępnij znajomym!',
        'comment': 'Napisz w komentarzu!',
        'part2': 'Część 2 wkrótce!',
        'wait': 'Czekaj do końca!'
    },
    'cs': {
        'follow': 'Sleduj pro více!',
        'like': 'Dej like!',
        'share': 'Sdílej s přáteli!',
        'comment': 'Napiš do komentářů!',
        'part2': 'Část 2 brzy!',
        'wait': 'Čekej do konce!'
    },
    'es': {
        'follow': '¡Sígueme para más!',
        'like': '¡Dale like!',
        'share': '¡Comparte con amigos!',
        'comment': '¡Comenta abajo!',
        'part2': '¡Parte 2 próximamente!',
        'wait': '¡Espera hasta el final!'
    },
    'de': {
        'follow': 'Folge für mehr!',
        'like': 'Like wenn es dir gefällt!',
        'share': 'Teile mit Freunden!',
        'comment': 'Kommentiere unten!',
        'part2': 'Teil 2 kommt bald!',
        'wait': 'Warte bis zum Ende!'
    },
    'fr': {
        'follow': 'Suivez pour plus!',
        'like': 'Like si vous aimez!',
        'share': 'Partagez avec des amis!',
        'comment': 'Commentez ci-dessous!',
        'part2': 'Partie 2 bientôt!',
        'wait': 'Attendez la fin!'
    }
}


# ========================
# POWER WORDS (Для titles/descriptions)
# ========================

POWER_WORDS = {
    'uk': [
        'ШОКУЮЧИЙ', 'НЕЙМОВІРНИЙ', 'СЕКРЕТ', 'УВАГА', 'ТОП',
        'ВАЖЛИВО', 'НОВИНКА', 'ЕКСКЛЮЗИВ', 'СЕНСАЦІЯ', 'ТРЕНД'
    ],
    'en': [
        'SHOCKING', 'INCREDIBLE', 'SECRET', 'MUST-SEE', 'TOP',
        'IMPORTANT', 'NEW', 'EXCLUSIVE', 'BREAKING', 'TRENDING'
    ],
    'pl': [
        'SZOKUJĄCE', 'NIESAMOWITE', 'SEKRET', 'MUSISZ', 'TOP',
        'WAŻNE', 'NOWE', 'EKSKLUZYWNE', 'SENSACJA', 'TRENDING'
    ],
    'cs': [
        'ŠOKUJÍCÍ', 'NEUVĚŘITELNÉ', 'TAJEMSTVÍ', 'MUSÍŠ', 'TOP',
        'DŮLEŽITÉ', 'NOVÉ', 'EXKLUZIVNÍ', 'SENZACE', 'TRENDING'
    ],
    'es': [
        'IMPACTANTE', 'INCREÍBLE', 'SECRETO', 'IMPERDIBLE', 'TOP',
        'IMPORTANTE', 'NUEVO', 'EXCLUSIVO', 'SENSACIÓN', 'TENDENCIA'
    ],
    'de': [
        'SCHOCKIEREND', 'UNGLAUBLICH', 'GEHEIMNIS', 'MUST-SEE', 'TOP',
        'WICHTIG', 'NEU', 'EXKLUSIV', 'SENSATION', 'TRENDING'
    ],
    'fr': [
        'CHOQUANT', 'INCROYABLE', 'SECRET', 'À VOIR', 'TOP',
        'IMPORTANT', 'NOUVEAU', 'EXCLUSIF', 'SENSATION', 'TENDANCE'
    ]
}


# ========================
# HELPER FUNCTIONS
# ========================

def get_language_info(lang_code: str) -> Optional[Dict]:
    """
    Повертає інформацію про мову

    Args:
        lang_code: Код мови ('uk', 'en', etc.)

    Returns:
        Dict з інформацією або None
    """
    return SUPPORTED_LANGUAGES.get(lang_code)


def get_hashtags(lang_code: str, count: int = 5) -> List[str]:
    """
    Повертає популярні hashtags для мови

    Args:
        lang_code: Код мови
        count: Кількість hashtags

    Returns:
        Список hashtags
    """
    hashtags = POPULAR_HASHTAGS.get(lang_code, POPULAR_HASHTAGS['en'])
    return hashtags[:count]


def get_cta(lang_code: str, cta_type: str = 'follow') -> str:
    """
    Повертає CTA фразу на потрібній мові

    Args:
        lang_code: Код мови
        cta_type: Тип CTA ('follow', 'like', 'share', 'comment', 'part2', 'wait')

    Returns:
        CTA фраза
    """
    language_ctas = CTA_PHRASES.get(lang_code, CTA_PHRASES['en'])
    return language_ctas.get(cta_type, language_ctas['follow'])


def get_power_words(lang_code: str, count: int = 3) -> List[str]:
    """
    Повертає power words для мови

    Args:
        lang_code: Код мови
        count: Кількість слів

    Returns:
        Список power words
    """
    words = POWER_WORDS.get(lang_code, POWER_WORDS['en'])
    return words[:count]


def detect_language(text: str) -> str:
    """
    Визначає мову тексту (базовий detection)

    Args:
        text: Текст для аналізу

    Returns:
        Код мови
    """
    # Спробуємо використати langdetect якщо доступний
    try:
        from langdetect import detect
        detected = detect(text)
        # Мапінг langdetect codes
        if detected in SUPPORTED_LANGUAGES:
            return detected
        return 'en'  # Fallback
    except ImportError:
        pass

    # Простий fallback - шукаємо кириличні символи
    cyrillic_count = sum(1 for char in text if '\u0400' <= char <= '\u04FF')
    if cyrillic_count > len(text) * 0.3:  # >30% кирилиці
        return 'uk'

    return 'en'  # Default


def get_font_for_language(lang_code: str) -> str:
    """
    Повертає найкращий шрифт для мови

    Args:
        lang_code: Код мови

    Returns:
        Назва шрифту
    """
    lang_info = get_language_info(lang_code)
    if lang_info:
        return lang_info['font_family']
    return 'Arial'  # Default fallback


def list_supported_languages():
    """Виводить список підтримуваних мов"""
    print("\n🌍 Supported Languages:")
    print("=" * 60)

    for code, info in SUPPORTED_LANGUAGES.items():
        print(f"{info['flag']} {code.upper()}: {info['name']} ({info['name_en']})")

    print(f"\n{'='*60}")
    print(f"Total: {len(SUPPORTED_LANGUAGES)} languages")


if __name__ == "__main__":
    print("🌍 Language Configuration")
    print("=" * 60)

    # Показуємо всі мови
    list_supported_languages()

    # Приклади використання
    print("\n\n📝 Usage Examples:")
    print("-" * 60)

    # Hashtags
    print("\nHashtags:")
    for lang in ['uk', 'en', 'es']:
        hashtags = get_hashtags(lang, 3)
        flag = SUPPORTED_LANGUAGES[lang]['flag']
        print(f"  {flag} {lang}: {' '.join(hashtags)}")

    # CTAs
    print("\nCTAs:")
    for lang in ['uk', 'en', 'pl']:
        cta = get_cta(lang, 'follow')
        flag = SUPPORTED_LANGUAGES[lang]['flag']
        print(f"  {flag} {lang}: {cta}")

    # Power Words
    print("\nPower Words:")
    for lang in ['uk', 'en', 'de']:
        words = get_power_words(lang, 2)
        flag = SUPPORTED_LANGUAGES[lang]['flag']
        print(f"  {flag} {lang}: {', '.join(words)}")

    # Language detection
    print("\nLanguage Detection:")
    test_texts = [
        "Це український текст",
        "This is English text",
        "To jest polski tekst"
    ]
    for text in test_texts:
        detected = detect_language(text)
        print(f"  '{text}' → {detected}")
