"""
Test New Modules - Тестування нових функцій clipManager

Перевіряє:
- Sentiment Analysis
- Music Manager
- Language Config
- Thumbnail Generator (базово, без відео)
"""

import sys


def test_sentiment_analyzer():
    """Тестує sentiment analyzer"""
    print("\n" + "="*60)
    print("🧠 Testing Sentiment Analyzer")
    print("="*60)

    try:
        from sentiment_analyzer import get_analyzer, analyze_virality

        # Тестові тексти
        test_texts = [
            {
                'text': "This is absolutely mind-blowing! You won't believe this secret!",
                'expected': 'excitement'
            },
            {
                'text': "I made $10,000 with this incredible money hack",
                'expected': 'excitement'
            },
            {
                'text': "Warning: Don't make this terrible mistake!",
                'expected': 'anger/fear'
            },
            {
                'text': "Це неймовірно круто! Супер результат!",
                'expected': 'excitement'
            }
        ]

        analyzer = get_analyzer()
        passed = 0
        total = len(test_texts)

        for i, test in enumerate(test_texts, 1):
            print(f"\n  Test {i}/{total}: '{test['text'][:50]}...'")

            # Аналізуємо
            result = analyze_virality(test['text'])

            # Виводимо результати
            print(f"    Emotion: {result['emotion']}")
            print(f"    Emojis: {' '.join(result['emojis'])}")
            print(f"    Virality Score: {result['virality_score']}/10")
            print(f"    Keywords: {', '.join(result['keyword_matches'][:3]) if result['keyword_matches'] else 'None'}")

            # Перевірка
            if result['virality_score'] >= 5:
                print(f"    ✅ PASS")
                passed += 1
            else:
                print(f"    ⚠️  Low virality score")

        print(f"\n  Summary: {passed}/{total} tests passed")
        return passed == total

    except ImportError as e:
        print(f"  ❌ Import Error: {e}")
        print(f"  💡 Install: pip install vaderSentiment")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def test_music_manager():
    """Тестує music manager"""
    print("\n" + "="*60)
    print("🎵 Testing Music Manager")
    print("="*60)

    try:
        from music_manager import MusicManager

        manager = MusicManager()

        # Показуємо доступні треки
        print("\n  Available tracks:")
        manager.list_all_tracks(show_details=False)

        # Тестуємо mood mapping
        print("\n  Testing mood-based selection:")

        test_moods = [
            {'dominant_emotion': 'excitement', 'avg_virality_score': 9.0, 'top_keywords': []},
            {'dominant_emotion': 'joy', 'avg_virality_score': 6.0, 'top_keywords': ['funny']},
            {'dominant_emotion': 'neutral', 'avg_virality_score': 5.0, 'top_keywords': []}
        ]

        for mood in test_moods:
            category = manager._mood_to_category(mood)
            print(f"    Mood {mood['dominant_emotion']} → Category: {category}")

        # Перевірка наявності структури
        has_structure = manager.library_path.exists()
        print(f"\n  Library structure: {'✅ Exists' if has_structure else '❌ Not found'}")

        return has_structure

    except ImportError as e:
        print(f"  ❌ Import Error: {e}")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def test_language_config():
    """Тестує language config"""
    print("\n" + "="*60)
    print("🌍 Testing Language Configuration")
    print("="*60)

    try:
        from language_config import (
            SUPPORTED_LANGUAGES,
            get_hashtags,
            get_cta,
            get_power_words,
            detect_language
        )

        # Показуємо підтримувані мови
        print(f"\n  Supported languages: {len(SUPPORTED_LANGUAGES)}")
        for code, info in list(SUPPORTED_LANGUAGES.items())[:3]:
            print(f"    {info['flag']} {code}: {info['name']}")

        # Тестуємо hashtags
        print("\n  Hashtags test:")
        for lang in ['uk', 'en']:
            hashtags = get_hashtags(lang, 3)
            flag = SUPPORTED_LANGUAGES[lang]['flag']
            print(f"    {flag} {lang}: {' '.join(hashtags)}")

        # Тестуємо CTAs
        print("\n  CTA test:")
        for lang in ['uk', 'en', 'es']:
            cta = get_cta(lang, 'follow')
            flag = SUPPORTED_LANGUAGES[lang]['flag']
            print(f"    {flag} {lang}: {cta}")

        # Тестуємо language detection
        print("\n  Language detection test:")
        test_texts = [
            ("Це український текст", 'uk'),
            ("This is English", 'en')
        ]

        detected_correct = 0
        for text, expected in test_texts:
            detected = detect_language(text)
            match = "✅" if detected == expected else "⚠️"
            print(f"    {match} '{text}' → {detected} (expected: {expected})")
            if detected == expected:
                detected_correct += 1

        print(f"\n  Detection accuracy: {detected_correct}/{len(test_texts)}")

        return True

    except ImportError as e:
        print(f"  ❌ Import Error: {e}")
        print(f"  💡 Install: pip install langdetect")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def test_thumbnail_generator():
    """Тестує thumbnail generator (без реального відео)"""
    print("\n" + "="*60)
    print("🖼️  Testing Thumbnail Generator")
    print("="*60)

    try:
        from thumbnail_generator import ThumbnailGenerator
        from PIL import Image

        generator = ThumbnailGenerator()

        # Показуємо платформи
        print("\n  Supported platforms:")
        for platform, size in generator.platform_sizes.items():
            print(f"    - {platform}: {size[0]}x{size[1]}")

        # Показуємо шаблони
        print("\n  Available templates:")
        for template in generator.templates.keys():
            print(f"    - {template}")

        # Створюємо тестове зображення
        print("\n  Creating test thumbnail...")
        test_image = Image.new('RGB', (1920, 1080), color=(100, 150, 200))

        # Генеруємо thumbnail
        thumbnail = generator.create_thumbnail(
            image=test_image,
            text="TEST THUMBNAIL",
            platform='youtube',
            template='bold'
        )

        print(f"    ✅ Thumbnail created: {thumbnail.size}")

        # Зберігаємо (опціонально)
        # generator.save_thumbnail(thumbnail, "test_thumbnail.jpg")

        return True

    except ImportError as e:
        print(f"  ❌ Import Error: {e}")
        print(f"  💡 Install: pip install Pillow")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Запускає всі тести"""
    print("\n" + "="*60)
    print("🧪 TESTING NEW MODULES")
    print("="*60)

    results = {}

    # Тест 1: Sentiment Analyzer
    results['sentiment'] = test_sentiment_analyzer()

    # Тест 2: Music Manager
    results['music'] = test_music_manager()

    # Тест 3: Language Config
    results['language'] = test_language_config()

    # Тест 4: Thumbnail Generator
    results['thumbnail'] = test_thumbnail_generator()

    # Підсумок
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)

    passed = sum(1 for result in results.values() if result)
    total = len(results)

    for module, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {module.capitalize()}: {status}")

    print(f"\n  Total: {passed}/{total} modules passed")

    if passed == total:
        print("\n  🎉 All tests passed!")
    else:
        print("\n  ⚠️  Some tests failed. Check errors above.")
        print("  💡 Make sure to install dependencies:")
        print("     pip install vaderSentiment Pillow langdetect")

    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
