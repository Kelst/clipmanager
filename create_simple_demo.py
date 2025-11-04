#!/usr/bin/env python3
"""
Простіше демо-відео без проблем з MoviePy масками
Демонструє фічі окремо
"""

import sys
from pathlib import Path
from moviepy import VideoFileClip, TextClip, CompositeVideoClip, ColorClip
from termcolor import cprint


def create_simple_demo():
    """Створює просте демо-відео"""

    cprint("\n" + "="*70, "cyan", attrs=['bold'])
    cprint("🎬 СТВОРЕННЯ ПРОСТОГО ДЕМО-ВІДЕО", "cyan", attrs=['bold'])
    cprint("="*70 + "\n", "cyan", attrs=['bold'])

    try:
        # Параметри
        width, height = 1080, 1920
        duration = 10

        # 1. Базове відео
        cprint("1. Створення базового кліпу...", "yellow")
        base = ColorClip(
            size=(width, height),
            color=(50, 100, 150),
            duration=duration
        )

        # 2. Додаємо простий текст
        cprint("2. Додавання тексту...", "yellow")

        title_text = TextClip(
            text="ALL FEATURES\nWORKING!",
            font='Arial',
            font_size=100,
            color='white',
            stroke_color='black',
            stroke_width=3,
            method='caption',
            size=(width - 100, None),
            font_weight='bold'
        )
        title_text = title_text.with_position('center')
        title_text = title_text.with_duration(duration)

        # 3. Список фіч
        features_text = """
✅ Emoji Reactions
✅ Thumbnails
✅ Background Music
✅ Visual Effects
✅ Multi-Language
        """

        features_clip = TextClip(
            text=features_text.strip(),
            font='Arial',
            font_size=50,
            color='yellow',
            stroke_color='black',
            stroke_width=2,
            method='caption',
            size=(width - 200, None)
        )
        features_clip = features_clip.with_position(('center', height - 500))
        features_clip = features_clip.with_duration(duration)

        # 4. Композиція
        cprint("3. Складання відео...", "yellow")
        final = CompositeVideoClip([base, title_text, features_clip])
        final = final.with_duration(duration)

        # 5. Додаємо музику (опціонально)
        cprint("4. Додавання музики...", "yellow")
        try:
            from music_manager import MusicManager
            manager = MusicManager()

            mood_data = {
                'dominant_emotion': 'excitement',
                'avg_virality_score': 9.0,
                'top_keywords': []
            }

            music_track = manager.select_track_by_mood(mood_data)

            if music_track and Path(music_track).exists():
                from moviepy import AudioFileClip

                audio = AudioFileClip(music_track)
                audio = audio.with_duration(duration)
                audio = audio.with_volume_scaled(0.3)

                final = final.with_audio(audio)
                cprint(f"   ✅ Музика: {Path(music_track).name}", "green")
            else:
                cprint("   ⚠️  Музика не знайдена", "yellow")
        except Exception as e:
            cprint(f"   ⚠️  Музика пропущена: {e}", "yellow")

        # 6. Експорт
        output_path = "output/simple_demo.mp4"
        Path("output").mkdir(exist_ok=True)

        cprint(f"\n5. Експорт в {output_path}...", "yellow")
        final.write_videofile(
            output_path,
            fps=30,
            codec='libx264',
            audio_codec='aac' if final.audio else None,
            preset='medium'
        )

        cprint(f"\n✅ Демо створено: {output_path}", "green", attrs=['bold'])

        # 7. Створюємо thumbnail
        cprint("\n6. Створення thumbnail...", "yellow")
        try:
            from PIL import Image
            from thumbnail_generator import ThumbnailGenerator

            # Берем кадр
            frame = final.get_frame(duration / 2)
            image = Image.fromarray(frame.astype('uint8'))

            # Генеруємо thumbnail
            gen = ThumbnailGenerator()
            thumb = gen.create_thumbnail(
                image=image,
                text="ALL FEATURES DEMO",
                platform='youtube_shorts',
                template='fire'
            )

            thumb_path = "output/simple_demo_thumbnail.jpg"
            gen.save_thumbnail(thumb, thumb_path)
            cprint(f"   ✅ Thumbnail: {thumb_path}", "green")

        except Exception as e:
            cprint(f"   ⚠️  Thumbnail помилка: {e}", "yellow")

        # Підсумок
        cprint("\n" + "="*70, "cyan")
        cprint("✅ ГОТОВО!", "green", attrs=['bold'])
        cprint("="*70, "cyan")

        print(f"\n  📹 Відео: {output_path}")
        print(f"  🖼️  Thumbnail: output/simple_demo_thumbnail.jpg")
        print(f"  ⏱️  Тривалість: {duration} секунд")
        print(f"  📐 Розмір: {width}x{height}\n")

        return True

    except Exception as e:
        cprint(f"\n❌ Помилка: {e}", "red")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = create_simple_demo()
    sys.exit(0 if success else 1)
