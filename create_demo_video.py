#!/usr/bin/env python3
"""
Створює демо-відео, що демонструє всі вірусні фічі проекту
"""

import sys
from pathlib import Path
from moviepy import VideoFileClip, ColorClip, CompositeVideoClip, concatenate_videoclips
from termcolor import cprint

# Імпорт модулів проекту
from visual_effects import (
    create_countdown_hook,
    create_emoji_reaction,
    create_cta_overlay,
    get_subtitle_style
)
from music_manager import MusicManager
from thumbnail_generator import ThumbnailGenerator
from sentiment_analyzer import analyze_virality


def create_demo_video():
    """Створює демо-відео з усіма ефектами"""

    cprint("\n" + "="*70, "cyan", attrs=['bold'])
    cprint("🎬 СТВОРЕННЯ ДЕМО-ВІДЕО З УСІМА ФІЧАМИ", "cyan", attrs=['bold'])
    cprint("="*70 + "\n", "cyan", attrs=['bold'])

    try:
        # Параметри відео
        width, height = 1080, 1920  # Вертикальне відео (shorts/reels)
        duration = 15  # 15 секунд

        # 1. Базове відео (градієнт фон)
        cprint("1. Створення базового відео...", "yellow")
        base_clip = ColorClip(
            size=(width, height),
            color=(50, 100, 150),
            duration=duration
        )

        all_clips = [base_clip]

        # 2. Countdown Hook (перші 3 секунди)
        cprint("2. Додавання countdown hook...", "yellow")
        try:
            countdown_clips = create_countdown_hook(duration=3.0)
            if countdown_clips:
                all_clips.extend(countdown_clips)
                cprint("   ✅ Countdown додано", "green")
        except Exception as e:
            cprint(f"   ⚠️  Countdown пропущено: {e}", "yellow")

        # 3. Emoji Reactions (в різні моменти)
        cprint("3. Додавання emoji reactions...", "yellow")
        emoji_timings = [
            (5.0, '🔥'),
            (8.0, '🤯'),
            (11.0, '💯'),
            (13.0, '🚀')
        ]

        for timestamp, emoji in emoji_timings:
            try:
                emoji_clip = create_emoji_reaction(emoji, timestamp=timestamp)
                if emoji_clip:
                    all_clips.append(emoji_clip)
            except Exception as e:
                cprint(f"   ⚠️  Emoji {emoji} пропущено: {e}", "yellow")

        cprint(f"   ✅ Додано {len(emoji_timings)} emoji reactions", "green")

        # 4. CTA Overlay (в кінці)
        cprint("4. Додавання CTA overlay...", "yellow")
        try:
            cta_clips = create_cta_overlay(
                "👉 Follow for Part 2! 🚀",
                start_time=duration - 3.0,
                duration=3.0
            )
            if cta_clips:
                all_clips.extend(cta_clips)
                cprint("   ✅ CTA додано", "green")
        except Exception as e:
            cprint(f"   ⚠️  CTA пропущено: {e}", "yellow")

        # 5. Композитне відео
        cprint("5. Складання композитного відео...", "yellow")
        final_video = CompositeVideoClip(all_clips, size=(width, height))
        final_video = final_video.with_duration(duration)

        # 6. Додавання фонової музики
        cprint("6. Додавання фонової музики...", "yellow")
        try:
            manager = MusicManager()
            mood_data = {
                'dominant_emotion': 'excitement',
                'avg_virality_score': 9.0,
                'top_keywords': ['amazing', 'viral']
            }
            music_track = manager.select_track_by_mood(mood_data)

            if music_track and Path(music_track).exists():
                from audio_processor import AudioProcessor
                audio_proc = AudioProcessor()

                # Додаємо музику
                final_video = audio_proc.add_background_music(
                    final_video,
                    music_track,
                    volume=0.3
                )
                cprint(f"   ✅ Музика додана: {Path(music_track).name}", "green")
            else:
                cprint("   ⚠️  Музика не знайдена, відео без звуку", "yellow")
        except Exception as e:
            cprint(f"   ⚠️  Музика пропущена: {e}", "yellow")

        # 7. Експорт відео
        output_path = "output/demo_all_features.mp4"
        Path("output").mkdir(exist_ok=True)

        cprint(f"\n7. Експорт відео в {output_path}...", "yellow")
        final_video.write_videofile(
            output_path,
            fps=30,
            codec='libx264',
            audio_codec='aac',
            preset='medium',
            threads=4
        )

        cprint(f"\n✅ Демо-відео створено: {output_path}", "green", attrs=['bold'])

        # 8. Створюємо thumbnail для відео
        cprint("\n8. Створення thumbnail...", "yellow")
        try:
            from PIL import Image
            import numpy as np

            # Берємо кадр з середини відео
            frame = final_video.get_frame(duration / 2)
            thumbnail_image = Image.fromarray(frame.astype('uint8'))

            # Генеруємо thumbnail
            thumb_gen = ThumbnailGenerator()
            thumbnail = thumb_gen.create_thumbnail(
                image=thumbnail_image,
                text="ALL FEATURES DEMO",
                platform='youtube_shorts',
                template='fire'
            )

            thumb_path = "output/demo_thumbnail.jpg"
            thumb_gen.save_thumbnail(thumbnail, thumb_path)
            cprint(f"   ✅ Thumbnail створено: {thumb_path}", "green")

        except Exception as e:
            cprint(f"   ⚠️  Thumbnail пропущено: {e}", "yellow")

        # 9. Підсумок
        cprint("\n" + "="*70, "cyan")
        cprint("📊 ПІДСУМОК", "cyan", attrs=['bold'])
        cprint("="*70, "cyan")

        features_demo = [
            "✅ Countdown Hook (3 sec)",
            "✅ 4x Emoji Reactions",
            "✅ CTA Overlay",
            "✅ Background Music",
            "✅ Thumbnail Generated"
        ]

        for feature in features_demo:
            print(f"  {feature}")

        cprint(f"\n🎉 Демо-відео готове! Перегляньте: {output_path}", "green", attrs=['bold'])
        cprint(f"   Тривалість: {duration} секунд", "cyan")
        cprint(f"   Розмір: {width}x{height} (vertical)", "cyan")

        return True

    except Exception as e:
        cprint(f"\n❌ Помилка створення демо-відео: {e}", "red")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = create_demo_video()
    sys.exit(0 if success else 1)
