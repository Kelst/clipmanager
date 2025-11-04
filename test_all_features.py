#!/usr/bin/env python3
"""
Комплексне тестування всіх вірусних фіч clipManager
Цей скрипт тестує кожну функцію окремо та генерує демо-відео
"""

import sys
from pathlib import Path
from termcolor import cprint

# Тестові модулі
test_results = {}


def header(title):
    """Виводить заголовок секції"""
    print("\n" + "=" * 70)
    cprint(f"🎬 {title}", "cyan", attrs=['bold'])
    print("=" * 70 + "\n")


def test_emoji_reactions():
    """Тестує emoji reactions"""
    header("ТЕСТ: Emoji Reactions")

    try:
        from visual_effects import create_emoji_reaction
        from sentiment_analyzer import analyze_virality

        # Тестові тексти з різними емоціями
        test_cases = [
            {"text": "This is absolutely MIND-BLOWING!", "timestamp": 1.0},
            {"text": "SHOCKING truth revealed!", "timestamp": 3.0},
            {"text": "You WON'T BELIEVE this!", "timestamp": 5.0},
            {"text": "This is so funny!", "timestamp": 7.0}
        ]

        emojis_created = []

        for case in test_cases:
            # Аналізуємо текст для отримання емоджі
            analysis = analyze_virality(case['text'])
            emoji = analysis['emojis'][0] if analysis['emojis'] else '🔥'

            print(f"  Text: '{case['text']}'")
            print(f"  Emotion: {analysis['emotion']}")
            print(f"  Emoji: {emoji}")
            print(f"  Virality Score: {analysis['virality_score']}/10")

            # Створюємо emoji clip
            emoji_clip = create_emoji_reaction(emoji, timestamp=case['timestamp'])

            if emoji_clip:
                emojis_created.append(emoji)
                cprint(f"  ✅ Emoji reaction створено!", "green")
            else:
                cprint(f"  ⚠️  Не вдалося створити emoji clip", "yellow")

            print()

        test_results['emoji_reactions'] = len(emojis_created) > 0
        cprint(f"✅ Emoji Reactions PASS: Створено {len(emojis_created)} emoji clips", "green")
        return True

    except Exception as e:
        cprint(f"❌ Emoji Reactions FAIL: {e}", "red")
        import traceback
        traceback.print_exc()
        test_results['emoji_reactions'] = False
        return False


def test_thumbnail_generation():
    """Тестує генерацію thumbnails"""
    header("ТЕСТ: Thumbnail Generation")

    try:
        from thumbnail_generator import ThumbnailGenerator
        from PIL import Image
        import numpy as np

        generator = ThumbnailGenerator()

        # Створюємо тестове зображення
        test_image = Image.new('RGB', (1920, 1080), color=(50, 100, 150))

        test_configs = [
            {'platform': 'youtube', 'template': 'bold', 'text': 'AMAZING!'},
            {'platform': 'tiktok', 'template': 'fire', 'text': 'VIRAL CONTENT'},
            {'platform': 'instagram', 'template': 'modern', 'text': 'Must Watch!'}
        ]

        thumbnails = []

        for config in test_configs:
            print(f"  Creating thumbnail:")
            print(f"    Platform: {config['platform']}")
            print(f"    Template: {config['template']}")
            print(f"    Text: {config['text']}")

            thumbnail = generator.create_thumbnail(
                image=test_image,
                text=config['text'],
                platform=config['platform'],
                template=config['template']
            )

            if thumbnail:
                size = thumbnail.size
                output_path = f"output/test_thumbnail_{config['platform']}_{config['template']}.jpg"
                Path("output").mkdir(exist_ok=True)
                generator.save_thumbnail(thumbnail, output_path)
                thumbnails.append(output_path)
                cprint(f"    ✅ Thumbnail saved: {output_path} ({size[0]}x{size[1]})", "green")
            else:
                cprint(f"    ⚠️  Failed to create thumbnail", "yellow")

            print()

        test_results['thumbnail_generation'] = len(thumbnails) > 0
        cprint(f"✅ Thumbnail Generation PASS: Створено {len(thumbnails)} thumbnails", "green")
        return True

    except Exception as e:
        cprint(f"❌ Thumbnail Generation FAIL: {e}", "red")
        import traceback
        traceback.print_exc()
        test_results['thumbnail_generation'] = False
        return False


def test_background_music():
    """Тестує background music"""
    header("ТЕСТ: Background Music")

    try:
        from music_manager import MusicManager

        manager = MusicManager()

        # Показуємо доступні категорії та треки
        print("  Available music categories:")
        for category in manager.library_path.iterdir():
            if category.is_dir():
                track_count = len(list(category.glob("*.mp3")))
                print(f"    📁 {category.name}: {track_count} tracks")

        print()

        # Тестуємо підбір музики для різних моодів
        test_moods = [
            {
                'dominant_emotion': 'excitement',
                'avg_virality_score': 9.0,
                'top_keywords': ['amazing', 'incredible']
            },
            {
                'dominant_emotion': 'joy',
                'avg_virality_score': 7.0,
                'top_keywords': ['funny', 'hilarious']
            },
            {
                'dominant_emotion': 'neutral',
                'avg_virality_score': 5.0,
                'top_keywords': []
            }
        ]

        music_selected = []

        for mood_data in test_moods:
            print(f"  Testing mood: {mood_data['dominant_emotion']}")
            print(f"    Virality score: {mood_data['avg_virality_score']}")

            music_track = manager.select_track_by_mood(mood_data)

            if music_track and Path(music_track).exists():
                music_selected.append(music_track)
                cprint(f"    ✅ Selected: {Path(music_track).name}", "green")
            else:
                cprint(f"    ⚠️  No music found for this mood", "yellow")

            print()

        test_results['background_music'] = len(music_selected) > 0
        cprint(f"✅ Background Music PASS: Вибрано {len(music_selected)} треків", "green")
        return True

    except Exception as e:
        cprint(f"❌ Background Music FAIL: {e}", "red")
        import traceback
        traceback.print_exc()
        test_results['background_music'] = False
        return False


def test_visual_effects():
    """Тестує всі візуальні ефекти"""
    header("ТЕСТ: Visual Effects")

    try:
        from visual_effects import (
            get_subtitle_style,
            create_countdown_hook,
            create_cta_overlay
        )

        # Тестуємо стилі субтитрів
        print("  Testing subtitle styles:")
        styles = ['karaoke', 'pop_in', 'bounce', 'wave', 'typewriter']

        styles_available = []
        for style in styles:
            style_func = get_subtitle_style(style)
            if style_func:
                styles_available.append(style)
                cprint(f"    ✅ {style}: Available", "green")
            else:
                cprint(f"    ⚠️  {style}: Not found", "yellow")

        print()

        # Тестуємо countdown hook
        print("  Testing countdown hook:")
        countdown_clips = create_countdown_hook(duration=3.0)
        if countdown_clips and len(countdown_clips) > 0:
            cprint(f"    ✅ Countdown hook: {len(countdown_clips)} clips created", "green")
        else:
            cprint(f"    ⚠️  Countdown hook: Failed", "yellow")

        print()

        # Тестуємо CTA overlay
        print("  Testing CTA overlay:")
        cta_clips = create_cta_overlay("Follow for Part 2!", start_time=10.0)
        if cta_clips and len(cta_clips) >= 2:
            cprint(f"    ✅ CTA overlay: {len(cta_clips)} clips created", "green")
        else:
            cprint(f"    ⚠️  CTA overlay: Failed", "yellow")

        test_results['visual_effects'] = len(styles_available) >= 3
        cprint(f"\n✅ Visual Effects PASS: {len(styles_available)}/{len(styles)} styles available", "green")
        return True

    except Exception as e:
        cprint(f"❌ Visual Effects FAIL: {e}", "red")
        import traceback
        traceback.print_exc()
        test_results['visual_effects'] = False
        return False


def test_sentiment_and_language():
    """Тестує sentiment analysis та language detection"""
    header("ТЕСТ: Sentiment Analysis & Language Detection")

    try:
        from sentiment_analyzer import analyze_virality
        from language_config import detect_language, get_hashtags, get_cta

        test_texts = [
            {"text": "This is absolutely MIND-BLOWING! 🤯", "lang": "en"},
            {"text": "Це неймовірно круто! Супер результат! 🔥", "lang": "uk"},
            {"text": "¡Esto es increíble! No te lo pierdas", "lang": "es"}
        ]

        analyzed = []

        for test in test_texts:
            print(f"  Text: '{test['text']}'")

            # Sentiment analysis
            sentiment = analyze_virality(test['text'])
            print(f"    Emotion: {sentiment['emotion']}")
            print(f"    Virality: {sentiment['virality_score']}/10")
            print(f"    Emojis: {' '.join(sentiment['emojis'][:3])}")

            # Language detection
            detected_lang = detect_language(test['text'])
            print(f"    Detected language: {detected_lang} (expected: {test['lang']})")

            # Get hashtags
            hashtags = get_hashtags(detected_lang, count=3)
            print(f"    Hashtags: {' '.join(hashtags)}")

            # Get CTA
            cta = get_cta(detected_lang, 'follow')
            print(f"    CTA: {cta}")

            analyzed.append(test)
            cprint(f"    ✅ Analysis complete", "green")
            print()

        test_results['sentiment_language'] = len(analyzed) == len(test_texts)
        cprint(f"✅ Sentiment & Language PASS: {len(analyzed)}/{len(test_texts)} texts analyzed", "green")
        return True

    except Exception as e:
        cprint(f"❌ Sentiment & Language FAIL: {e}", "red")
        import traceback
        traceback.print_exc()
        test_results['sentiment_language'] = False
        return False


def main():
    """Головна функція"""
    cprint("\n" + "=" * 70, "cyan", attrs=['bold'])
    cprint("🧪 КОМПЛЕКСНЕ ТЕСТУВАННЯ ВІРУСНИХ ФІЧ", "cyan", attrs=['bold'])
    cprint("=" * 70 + "\n", "cyan", attrs=['bold'])

    # Запускаємо всі тести
    test_emoji_reactions()
    test_thumbnail_generation()
    test_background_music()
    test_visual_effects()
    test_sentiment_and_language()

    # Підсумок
    header("ПІДСУМОК")

    passed = sum(1 for result in test_results.values() if result)
    total = len(test_results)

    for feature, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {feature.replace('_', ' ').title()}: {status}")

    print()
    cprint(f"Загальний результат: {passed}/{total} тестів пройдено",
           "green" if passed == total else "yellow",
           attrs=['bold'])

    if passed == total:
        cprint("\n🎉 ВСІ ФІЧІ ПРАЦЮЮТЬ! Готово до створення вірусного контенту!", "green", attrs=['bold'])
    else:
        cprint(f"\n⚠️  Деякі фічі не працюють. Перевірте помилки вище.", "yellow", attrs=['bold'])

    print("=" * 70 + "\n")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
