#!/usr/bin/env python3
"""
Тестування всіх нових функцій для вірусного контенту

Цей скрипт перевіряє всі нові модулі та їх інтеграцію.
"""

import sys
import traceback
from pathlib import Path
from termcolor import cprint

# Додаємо поточну директорію до path
sys.path.insert(0, str(Path(__file__).parent))

# Лічильники
tests_passed = 0
tests_failed = 0
test_results = []


def test_header(test_name):
    """Виводить заголовок тесту"""
    print("\n" + "=" * 70)
    cprint(f"🧪 ТЕСТ: {test_name}", "cyan", attrs=['bold'])
    print("=" * 70)


def test_result(success, message):
    """Записує результат тесту"""
    global tests_passed, tests_failed, test_results

    if success:
        tests_passed += 1
        cprint(f"✅ PASSED: {message}", "green")
        test_results.append(("✅", message))
    else:
        tests_failed += 1
        cprint(f"❌ FAILED: {message}", "red")
        test_results.append(("❌", message))


# ============================================================================
# ТЕСТ 1: Імпорти та залежності
# ============================================================================

def test_imports():
    test_header("Перевірка імпортів та залежностей")

    # Базові залежності
    try:
        import numpy
        test_result(True, "numpy встановлено")
    except ImportError as e:
        test_result(False, f"numpy не встановлено: {e}")

    try:
        from termcolor import cprint
        test_result(True, "termcolor встановлено")
    except ImportError as e:
        test_result(False, f"termcolor не встановлено: {e}")

    try:
        from moviepy import TextClip, ColorClip
        test_result(True, "moviepy встановлено та працює")
    except ImportError as e:
        test_result(False, f"moviepy не встановлено: {e}")

    # Нові модулі
    try:
        import content_analyzer
        test_result(True, "content_analyzer.py імпортується")
    except Exception as e:
        test_result(False, f"content_analyzer.py помилка: {e}")

    try:
        import visual_effects
        test_result(True, "visual_effects.py імпортується")
    except Exception as e:
        test_result(False, f"visual_effects.py помилка: {e}")

    try:
        import audio_processor
        test_result(True, "audio_processor.py імпортується")
    except Exception as e:
        test_result(False, f"audio_processor.py помилка: {e}")

    try:
        import metadata_generator
        test_result(True, "metadata_generator.py імпортується")
    except Exception as e:
        test_result(False, f"metadata_generator.py помилка: {e}")

    try:
        import subtitles_config
        test_result(True, "subtitles_config.py оновлено та працює")
    except Exception as e:
        test_result(False, f"subtitles_config.py помилка: {e}")


# ============================================================================
# ТЕСТ 2: ContentAnalyzer
# ============================================================================

def test_content_analyzer():
    test_header("Тестування ContentAnalyzer")

    try:
        from content_analyzer import ContentAnalyzer
        test_result(True, "ContentAnalyzer клас імпортується")

        # Перевіряємо ініціалізацію
        try:
            analyzer = ContentAnalyzer(model_name="gemini")
            test_result(True, "ContentAnalyzer ініціалізується")
        except Exception as e:
            test_result(False, f"ContentAnalyzer ініціалізація: {e}")
            return

        # Перевіряємо методи
        test_result(
            hasattr(analyzer, 'analyze_viral_moments'),
            "Метод analyze_viral_moments() існує"
        )

        test_result(
            hasattr(analyzer, 'score_segment'),
            "Метод score_segment() існує"
        )

        test_result(
            hasattr(analyzer, 'find_cut_points'),
            "Метод find_cut_points() існує"
        )

        # Тест базової евристичної оцінки (без AI)
        try:
            score = analyzer.score_segment(
                segment="This is amazing! Did you know this secret trick?",
                context=None
            )
            test_result(
                isinstance(score, float) and 0 <= score <= 10,
                f"score_segment() повертає валідну оцінку: {score}/10"
            )
        except Exception as e:
            test_result(False, f"score_segment() помилка: {e}")

        # Тест з mock даними (без реального AI запиту)
        cprint("\n💡 Примітка: Повний AI аналіз потребує API ключі (GOOGLE_API_KEY)", "yellow")

    except Exception as e:
        test_result(False, f"ContentAnalyzer загальна помилка: {e}")
        traceback.print_exc()


# ============================================================================
# ТЕСТ 3: VisualEffects
# ============================================================================

def test_visual_effects():
    test_header("Тестування Visual Effects")

    try:
        from visual_effects import (
            get_subtitle_style,
            create_countdown_hook,
            create_emoji_reaction,
            create_cta_overlay
        )
        test_result(True, "Visual effects функції імпортуються")

        # Перевіряємо доступні стилі
        try:
            karaoke_func = get_subtitle_style('karaoke')
            test_result(karaoke_func is not None, "Karaoke стиль доступний")

            pop_func = get_subtitle_style('pop_in')
            test_result(pop_func is not None, "Pop-in стиль доступний")

            bounce_func = get_subtitle_style('bounce')
            test_result(bounce_func is not None, "Bounce стиль доступний")

            wave_func = get_subtitle_style('wave')
            test_result(wave_func is not None, "Wave стиль доступний")

        except Exception as e:
            test_result(False, f"Помилка перевірки стилів: {e}")

        # Тест створення countdown hook
        try:
            countdown_clips = create_countdown_hook(duration=3.0)
            test_result(
                isinstance(countdown_clips, list) and len(countdown_clips) > 0,
                f"create_countdown_hook() створює {len(countdown_clips)} clips"
            )
        except Exception as e:
            test_result(False, f"create_countdown_hook() помилка: {e}")

        # Тест створення emoji reaction
        try:
            emoji_clip = create_emoji_reaction("🔥", timestamp=5.0)
            test_result(emoji_clip is not None, "create_emoji_reaction() працює")
        except Exception as e:
            test_result(False, f"create_emoji_reaction() помилка: {e}")

        # Тест створення CTA overlay
        try:
            cta_clips = create_cta_overlay("Follow for Part 2!", start_time=10.0)
            test_result(
                isinstance(cta_clips, list) and len(cta_clips) >= 2,
                f"create_cta_overlay() створює {len(cta_clips)} clips (background + text)"
            )
        except Exception as e:
            test_result(False, f"create_cta_overlay() помилка: {e}")

    except Exception as e:
        test_result(False, f"Visual effects загальна помилка: {e}")
        traceback.print_exc()


# ============================================================================
# ТЕСТ 4: AudioProcessor
# ============================================================================

def test_audio_processor():
    test_header("Тестування Audio Processor")

    try:
        from audio_processor import AudioProcessor, setup_music_library
        test_result(True, "AudioProcessor імпортується")

        # Ініціалізація
        try:
            processor = AudioProcessor()
            test_result(True, "AudioProcessor ініціалізується")
        except Exception as e:
            test_result(False, f"AudioProcessor ініціалізація: {e}")
            return

        # Перевірка FFmpeg
        test_result(
            processor.ffmpeg_available,
            f"FFmpeg {'доступний' if processor.ffmpeg_available else 'НЕ доступний'}"
        )

        if not processor.ffmpeg_available:
            cprint("💡 Встановіть FFmpeg: brew install ffmpeg", "yellow")

        # Перевіряємо методи
        test_result(
            hasattr(processor, 'normalize_audio'),
            "Метод normalize_audio() існує"
        )

        test_result(
            hasattr(processor, 'add_background_music'),
            "Метод add_background_music() існує"
        )

        test_result(
            hasattr(processor, 'remove_noise'),
            "Метод remove_noise() існує"
        )

        test_result(
            hasattr(processor, 'enhance_voice_clarity'),
            "Метод enhance_voice_clarity() існує"
        )

        # Перевірка music library
        test_result(
            'upbeat' in AudioProcessor.MUSIC_LIBRARY,
            "Music library структура правильна"
        )

    except Exception as e:
        test_result(False, f"AudioProcessor загальна помилка: {e}")
        traceback.print_exc()


# ============================================================================
# ТЕСТ 5: MetadataGenerator
# ============================================================================

def test_metadata_generator():
    test_header("Тестування Metadata Generator")

    try:
        from metadata_generator import MetadataGenerator, format_metadata_for_platform
        test_result(True, "MetadataGenerator імпортується")

        # Ініціалізація
        try:
            generator = MetadataGenerator(model_name="gemini")
            test_result(True, "MetadataGenerator ініціалізується")
        except Exception as e:
            test_result(False, f"MetadataGenerator ініціалізація: {e}")
            return

        # Перевіряємо методи
        test_result(
            hasattr(generator, 'generate_title'),
            "Метод generate_title() існує"
        )

        test_result(
            hasattr(generator, 'generate_description'),
            "Метод generate_description() існує"
        )

        test_result(
            hasattr(generator, 'generate_hashtags'),
            "Метод generate_hashtags() існує"
        )

        test_result(
            hasattr(generator, 'generate_cta'),
            "Метод generate_cta() існує"
        )

        # Тест generate_cta (не потребує AI)
        try:
            test_clip_info = {
                'cta': 'Follow for more!',
                'score': 35
            }
            cta = generator.generate_cta(test_clip_info, platform='tiktok')
            test_result(
                isinstance(cta, str) and len(cta) > 0,
                f"generate_cta() працює: '{cta[:50]}...'"
            )
        except Exception as e:
            test_result(False, f"generate_cta() помилка: {e}")

        # Тест trending hashtags
        try:
            trending = MetadataGenerator.TRENDING_HASHTAGS
            test_result(
                'tiktok' in trending and 'youtube' in trending,
                f"Trending hashtags налаштовані для {len(trending)} платформ"
            )
        except Exception as e:
            test_result(False, f"Trending hashtags помилка: {e}")

        # Тест format_metadata_for_platform
        try:
            test_metadata = {
                'title': 'Test Title',
                'description': 'Test Description',
                'hashtags': ['#test', '#viral'],
                'cta': 'Follow me!'
            }
            formatted = format_metadata_for_platform(test_metadata, 'tiktok')
            test_result(
                isinstance(formatted, str) and 'Test Title' in formatted,
                "format_metadata_for_platform() працює"
            )
        except Exception as e:
            test_result(False, f"format_metadata_for_platform() помилка: {e}")

        cprint("\n💡 Примітка: Повна генерація метаданих потребує API ключі", "yellow")

    except Exception as e:
        test_result(False, f"MetadataGenerator загальна помилка: {e}")
        traceback.print_exc()


# ============================================================================
# ТЕСТ 6: Конфігурація
# ============================================================================

def test_configuration():
    test_header("Тестування оновленої конфігурації")

    try:
        import subtitles_config as config

        # Перевіряємо нові параметри
        test_result(
            hasattr(config, 'SUBTITLE_STYLE'),
            "Параметр SUBTITLE_STYLE додано"
        )

        test_result(
            hasattr(config, 'ENABLE_COUNTDOWN_HOOK'),
            "Параметр ENABLE_COUNTDOWN_HOOK додано"
        )

        test_result(
            hasattr(config, 'ENABLE_EMOJI_REACTIONS'),
            "Параметр ENABLE_EMOJI_REACTIONS додано"
        )

        # Перевіряємо нові пресети
        presets = config.PRESETS

        test_result(
            'facebook_reels' in presets,
            "Пресет 'facebook_reels' додано"
        )

        test_result(
            'linkedin' in presets,
            "Пресет 'linkedin' додано"
        )

        test_result(
            'viral_max' in presets,
            "Пресет 'viral_max' додано"
        )

        # Перевіряємо структуру viral_max
        if 'viral_max' in presets:
            viral_max = presets['viral_max']
            test_result(
                'SUBTITLE_STYLE' in viral_max,
                "viral_max містить SUBTITLE_STYLE"
            )
            test_result(
                viral_max.get('SUBTITLE_STYLE') == 'karaoke',
                f"viral_max використовує karaoke стиль"
            )

    except Exception as e:
        test_result(False, f"Конфігурація помилка: {e}")
        traceback.print_exc()


# ============================================================================
# ТЕСТ 7: Інтеграція з ClipsAgent
# ============================================================================

def test_clips_agent_integration():
    test_header("Тестування інтеграції з ClipsAgent")

    try:
        import clips_agent
        test_result(True, "clips_agent.py імпортується")

        # Перевіряємо нові константи
        test_result(
            hasattr(clips_agent, 'USE_AI_CLIP_SELECTION'),
            "Константа USE_AI_CLIP_SELECTION додана"
        )

        test_result(
            hasattr(clips_agent, 'MIN_VIRAL_SCORE'),
            "Константа MIN_VIRAL_SCORE додана"
        )

        # Перевіряємо оновлений промпт
        try:
            prompt = clips_agent.TRANSCRIPT_PROMPT
            test_result(
                'Pattern Interrupt' in prompt or 'Curiosity Gap' in prompt,
                "TRANSCRIPT_PROMPT оновлено з proven формулами"
            )
            test_result(
                len(prompt) > 500,
                f"Новий промпт детальний ({len(prompt)} символів)"
            )
        except Exception as e:
            test_result(False, f"Перевірка промпту: {e}")

        # Перевіряємо імпорт ContentAnalyzer
        try:
            from clips_agent import ContentAnalyzer
            test_result(True, "ContentAnalyzer імпортується в clips_agent")
        except ImportError:
            test_result(False, "ContentAnalyzer НЕ імпортується в clips_agent")

        cprint("\n💡 Примітка: Повне тестування ClipsAgent потребує запуску з відео", "yellow")

    except Exception as e:
        test_result(False, f"ClipsAgent інтеграція помилка: {e}")
        traceback.print_exc()


# ============================================================================
# ТЕСТ 8: Файлова структура
# ============================================================================

def test_file_structure():
    test_header("Перевірка файлової структури")

    base_dir = Path(__file__).parent

    # Перевіряємо нові файли
    files_to_check = [
        'content_analyzer.py',
        'visual_effects.py',
        'audio_processor.py',
        'metadata_generator.py',
        'VIRAL_FEATURES.md'
    ]

    for filename in files_to_check:
        file_path = base_dir / filename
        test_result(
            file_path.exists(),
            f"Файл {filename} {'існує' if file_path.exists() else 'НЕ ЗНАЙДЕНО'}"
        )

    # Перевіряємо оновлені файли
    updated_files = [
        'clips_agent.py',
        'subtitles_config.py',
        'requirements.txt'
    ]

    for filename in updated_files:
        file_path = base_dir / filename
        test_result(
            file_path.exists(),
            f"Оновлений файл {filename} {'існує' if file_path.exists() else 'НЕ ЗНАЙДЕНО'}"
        )


# ============================================================================
# ГОЛОВНА ФУНКЦІЯ
# ============================================================================

def main():
    cprint("\n" + "=" * 70, "cyan", attrs=['bold'])
    cprint("🚀 ТЕСТУВАННЯ ВІРУСНИХ ПОКРАЩЕНЬ CLIPMANAGER", "cyan", attrs=['bold'])
    cprint("=" * 70 + "\n", "cyan", attrs=['bold'])

    # Запускаємо всі тести
    test_imports()
    test_content_analyzer()
    test_visual_effects()
    test_audio_processor()
    test_metadata_generator()
    test_configuration()
    test_clips_agent_integration()
    test_file_structure()

    # Підсумок
    print("\n" + "=" * 70)
    cprint("📊 ПІДСУМОК ТЕСТУВАННЯ", "cyan", attrs=['bold'])
    print("=" * 70)

    total_tests = tests_passed + tests_failed
    success_rate = (tests_passed / total_tests * 100) if total_tests > 0 else 0

    cprint(f"\n✅ Пройдено: {tests_passed}/{total_tests}", "green", attrs=['bold'])
    cprint(f"❌ Провалено: {tests_failed}/{total_tests}", "red", attrs=['bold'])
    cprint(f"📈 Успішність: {success_rate:.1f}%\n", "cyan", attrs=['bold'])

    # Детальні результати
    if tests_failed > 0:
        cprint("❌ ПРОВАЛЕНІ ТЕСТИ:", "red", attrs=['bold'])
        for icon, msg in test_results:
            if icon == "❌":
                print(f"  {icon} {msg}")

    # Фінальне повідомлення
    print("\n" + "=" * 70)
    if tests_failed == 0:
        cprint("🎉 ВСІ ТЕСТИ ПРОЙДЕНО! Система готова до використання!", "green", attrs=['bold'])
        cprint("\n💡 Наступні кроки:", "cyan")
        print("   1. Встановіть залежності: pip install -r requirements.txt")
        print("   2. Налаштуйте API ключі (GOOGLE_API_KEY, ELEVENLABS_API_KEY)")
        print("   3. Запустіть: python clips_agent.py")
        print("   4. Перегляньте VIRAL_FEATURES.md для детальної документації")
    else:
        cprint("⚠️ ДЕЯКІ ТЕСТИ ПРОВАЛЕНО", "yellow", attrs=['bold'])
        cprint("\n💡 Рекомендації:", "cyan")
        print("   1. Перевірте помилки вище")
        print("   2. Встановіть відсутні залежності")
        print("   3. Перезапустіть тести після виправлень")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
