"""
Audio Processor - Професійна обробка звуку для вірусних відео

Цей модуль обробляє аудіо треки для покращення якості та додавання
фонової музики та звукових ефектів.
"""

import os
import subprocess
from pathlib import Path
from typing import Optional, List, Tuple
from termcolor import cprint
import random


class AudioProcessor:
    """Процесор для обробки аудіо в відео"""

    # Стандартні рівні нормалізації
    TARGET_LOUDNESS = -14.0  # LUFS (стандарт для social media)
    PEAK_LEVEL = -1.0  # dB (максимальний рівень)

    # Музичні треки (royalty-free) - можна додати свої
    MUSIC_LIBRARY = {
        'upbeat': [],  # Енергійна музика
        'chill': [],   # Спокійна музика
        'epic': [],    # Епічна музика
        'none': []     # Без музики
    }

    def __init__(self):
        """Ініціалізація audio processor"""
        self.ffmpeg_available = self._check_ffmpeg()
        if self.ffmpeg_available:
            cprint("🎵 AudioProcessor initialized!", "green")
        else:
            cprint("⚠️ FFmpeg not found - audio processing will be limited", "yellow")

    def _check_ffmpeg(self) -> bool:
        """Перевіряє чи встановлений FFmpeg"""
        try:
            result = subprocess.run(
                ['ffmpeg', '-version'],
                capture_output=True,
                timeout=5
            )
            return result.returncode == 0
        except:
            return False

    def normalize_audio(
        self,
        input_path: str,
        output_path: str,
        target_loudness: float = None
    ) -> bool:
        """
        Нормалізує гучність аудіо до стандартного рівня

        Args:
            input_path: Шлях до вхідного файлу
            output_path: Шлях для збереження
            target_loudness: Цільова гучність в LUFS

        Returns:
            True якщо успішно, False якщо помилка
        """
        if not self.ffmpeg_available:
            cprint("⚠️ FFmpeg not available for normalization", "yellow")
            return False

        target = target_loudness or self.TARGET_LOUDNESS

        try:
            cprint(f"🔊 Normalizing audio to {target} LUFS...", "cyan")

            # Використовуємо loudnorm filter для нормалізації
            cmd = [
                'ffmpeg', '-i', input_path,
                '-af', f'loudnorm=I={target}:TP={self.PEAK_LEVEL}:LRA=11',
                '-ar', '48000',  # Sample rate 48kHz
                '-ac', '2',      # Stereo
                '-c:a', 'aac',   # AAC codec
                '-b:a', '192k',  # Bitrate
                '-y',            # Overwrite
                output_path
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120
            )

            if result.returncode == 0:
                cprint("✅ Audio normalized successfully", "green")
                return True
            else:
                cprint(f"❌ Normalization failed: {result.stderr}", "red")
                return False

        except Exception as e:
            cprint(f"❌ Error normalizing audio: {e}", "red")
            return False

    def remove_noise(
        self,
        input_path: str,
        output_path: str,
        noise_reduction: float = 0.5
    ) -> bool:
        """
        Видаляє фоновий шум з аудіо

        Args:
            input_path: Шлях до вхідного файлу
            output_path: Шлях для збереження
            noise_reduction: Рівень зменшення шуму (0.0-1.0)

        Returns:
            True якщо успішно
        """
        if not self.ffmpeg_available:
            return False

        try:
            cprint(f"🎙️ Removing background noise (level: {noise_reduction})...", "cyan")

            # High-pass filter для видалення низькочастотного шуму
            # EQ для покращення чіткості голосу
            cmd = [
                'ffmpeg', '-i', input_path,
                '-af', f'highpass=f=200,equalizer=f=3000:width_type=h:width=1000:g=3',
                '-c:a', 'aac',
                '-b:a', '192k',
                '-y',
                output_path
            ]

            result = subprocess.run(cmd, capture_output=True, timeout=120)

            if result.returncode == 0:
                cprint("✅ Noise removed successfully", "green")
                return True
            else:
                return False

        except Exception as e:
            cprint(f"❌ Error removing noise: {e}", "red")
            return False

    def add_background_music(
        self,
        video_path: str,
        output_path: str,
        music_style: str = 'upbeat',
        music_volume: float = 0.15,
        duck_voice: bool = True
    ) -> bool:
        """
        Додає фонову музику до відео

        Args:
            video_path: Шлях до відео
            output_path: Шлях для збереження
            music_style: Стиль музики ('upbeat', 'chill', 'epic')
            music_volume: Гучність музики (0.0-1.0)
            duck_voice: Чи приглушувати музику під голос

        Returns:
            True якщо успішно
        """
        if not self.ffmpeg_available:
            return False

        # Вибираємо трек з бібліотеки
        music_tracks = self.MUSIC_LIBRARY.get(music_style, [])
        if not music_tracks:
            cprint(f"⚠️ No music tracks available for style '{music_style}'", "yellow")
            cprint("💡 Add music files to MUSIC_LIBRARY in audio_processor.py", "cyan")
            return False

        music_path = random.choice(music_tracks)

        try:
            cprint(f"🎵 Adding {music_style} background music (volume: {music_volume})...", "cyan")

            if duck_voice:
                # Ducking - приглушуємо музику коли звучить голос
                # Це складний filter який аналізує голос і знижує музику
                filter_complex = (
                    f'[1:a]volume={music_volume}[music];'
                    f'[music][0:a]sidechaincompress=threshold=0.03:ratio=3:attack=200:release=1000[audio]'
                )

                cmd = [
                    'ffmpeg',
                    '-i', video_path,
                    '-i', music_path,
                    '-filter_complex', filter_complex,
                    '-map', '0:v',
                    '-map', '[audio]',
                    '-c:v', 'copy',
                    '-c:a', 'aac',
                    '-b:a', '192k',
                    '-shortest',  # Обрізати до довжини відео
                    '-y',
                    output_path
                ]
            else:
                # Простий мікс без ducking
                cmd = [
                    'ffmpeg',
                    '-i', video_path,
                    '-i', music_path,
                    '-filter_complex', f'[1:a]volume={music_volume}[music];[0:a][music]amix=inputs=2:duration=first[audio]',
                    '-map', '0:v',
                    '-map', '[audio]',
                    '-c:v', 'copy',
                    '-c:a', 'aac',
                    '-b:a', '192k',
                    '-y',
                    output_path
                ]

            result = subprocess.run(cmd, capture_output=True, timeout=300)

            if result.returncode == 0:
                cprint("✅ Background music added successfully", "green")
                return True
            else:
                cprint(f"❌ Failed to add music: {result.stderr[:200]}", "red")
                return False

        except Exception as e:
            cprint(f"❌ Error adding background music: {e}", "red")
            return False

    def add_sound_effect(
        self,
        video_path: str,
        output_path: str,
        sfx_path: str,
        timestamp: float,
        volume: float = 1.0
    ) -> bool:
        """
        Додає звуковий ефект в певний момент відео

        Args:
            video_path: Шлях до відео
            output_path: Шлях для збереження
            sfx_path: Шлях до звукового ефекту
            timestamp: Час додавання (секунди)
            volume: Гучність ефекту

        Returns:
            True якщо успішно
        """
        if not self.ffmpeg_available:
            return False

        try:
            cprint(f"💥 Adding sound effect at {timestamp}s...", "cyan")

            # Створюємо фільтр для додавання SFX в певний момент
            filter_complex = (
                f'[1:a]volume={volume},adelay={int(timestamp * 1000)}|{int(timestamp * 1000)}[sfx];'
                f'[0:a][sfx]amix=inputs=2:duration=first[audio]'
            )

            cmd = [
                'ffmpeg',
                '-i', video_path,
                '-i', sfx_path,
                '-filter_complex', filter_complex,
                '-map', '0:v',
                '-map', '[audio]',
                '-c:v', 'copy',
                '-c:a', 'aac',
                '-b:a', '192k',
                '-y',
                output_path
            ]

            result = subprocess.run(cmd, capture_output=True, timeout=120)

            if result.returncode == 0:
                cprint("✅ Sound effect added", "green")
                return True
            else:
                return False

        except Exception as e:
            cprint(f"❌ Error adding sound effect: {e}", "red")
            return False

    def compress_dynamic_range(
        self,
        input_path: str,
        output_path: str,
        threshold: float = -20.0,
        ratio: float = 4.0
    ) -> bool:
        """
        Компресує динамічний діапазон для кращого звучання на мобільних

        Args:
            input_path: Шлях до вхідного файлу
            output_path: Шлях для збереження
            threshold: Поріг компресії (dB)
            ratio: Коефіцієнт компресії

        Returns:
            True якщо успішно
        """
        if not self.ffmpeg_available:
            return False

        try:
            cprint("🎚️ Compressing dynamic range for mobile playback...", "cyan")

            cmd = [
                'ffmpeg', '-i', input_path,
                '-af', f'acompressor=threshold={threshold}dB:ratio={ratio}:attack=5:release=50',
                '-c:a', 'aac',
                '-b:a', '192k',
                '-y',
                output_path
            ]

            result = subprocess.run(cmd, capture_output=True, timeout=120)

            if result.returncode == 0:
                cprint("✅ Compression applied successfully", "green")
                return True
            else:
                return False

        except Exception as e:
            cprint(f"❌ Error compressing audio: {e}", "red")
            return False

    def enhance_voice_clarity(
        self,
        input_path: str,
        output_path: str
    ) -> bool:
        """
        Покращує чіткість голосу через EQ та компресію

        Args:
            input_path: Шлях до вхідного файлу
            output_path: Шлях для збереження

        Returns:
            True якщо успішно
        """
        if not self.ffmpeg_available:
            return False

        try:
            cprint("🎤 Enhancing voice clarity...", "cyan")

            # Комбінація фільтрів для покращення голосу:
            # 1. Highpass filter - видаляє низькі частоти
            # 2. EQ boost на 2-4kHz для чіткості
            # 3. Легка компресія
            filters = (
                'highpass=f=100,'
                'equalizer=f=2500:width_type=h:width=1000:g=3,'
                'acompressor=threshold=-18dB:ratio=3:attack=5:release=50'
            )

            cmd = [
                'ffmpeg', '-i', input_path,
                '-af', filters,
                '-c:a', 'aac',
                '-b:a', '192k',
                '-y',
                output_path
            ]

            result = subprocess.run(cmd, capture_output=True, timeout=120)

            if result.returncode == 0:
                cprint("✅ Voice enhanced successfully", "green")
                return True
            else:
                return False

        except Exception as e:
            cprint(f"❌ Error enhancing voice: {e}", "red")
            return False

    def process_full_pipeline(
        self,
        input_video_path: str,
        output_video_path: str,
        add_music: bool = True,
        music_style: str = 'upbeat',
        normalize: bool = True
    ) -> bool:
        """
        Повний pipeline обробки аудіо

        Args:
            input_video_path: Вхідне відео
            output_video_path: Вихідне відео
            add_music: Чи додавати фонову музику
            music_style: Стиль музики
            normalize: Чи нормалізувати гучність

        Returns:
            True якщо успішно
        """
        cprint("\n🎵 Starting full audio processing pipeline...", "cyan")

        temp_dir = Path(input_video_path).parent / "temp_audio"
        temp_dir.mkdir(exist_ok=True)

        current_file = input_video_path
        step = 1

        try:
            # Крок 1: Покращення чіткості голосу
            if True:  # Завжди покращуємо голос
                temp_file = temp_dir / f"step{step}_enhanced.mp4"
                if self.enhance_voice_clarity(current_file, str(temp_file)):
                    current_file = str(temp_file)
                    step += 1

            # Крок 2: Нормалізація гучності
            if normalize:
                temp_file = temp_dir / f"step{step}_normalized.mp4"
                if self.normalize_audio(current_file, str(temp_file)):
                    current_file = str(temp_file)
                    step += 1

            # Крок 3: Додавання фонової музики
            if add_music:
                temp_file = temp_dir / f"step{step}_music.mp4"
                if self.add_background_music(
                    current_file,
                    str(temp_file),
                    music_style=music_style,
                    duck_voice=True
                ):
                    current_file = str(temp_file)
                    step += 1

            # Копіюємо фінальний результат
            if current_file != input_video_path:
                import shutil
                shutil.copy2(current_file, output_video_path)
                cprint(f"✅ Audio processing complete! Saved to {output_video_path}", "green")

                # Видаляємо тимчасові файли
                import shutil
                shutil.rmtree(temp_dir)

                return True
            else:
                cprint("⚠️ No audio processing was performed", "yellow")
                return False

        except Exception as e:
            cprint(f"❌ Audio pipeline error: {e}", "red")
            return False


# ========================
# ДОПОМІЖНІ ФУНКЦІЇ
# ========================

def setup_music_library(music_dir: str):
    """
    Налаштовує бібліотеку музики з вказаної папки

    Args:
        music_dir: Шлях до папки з музикою

    Структура папки:
    music_dir/
      ├── upbeat/
      │   ├── track1.mp3
      │   └── track2.mp3
      ├── chill/
      └── epic/
    """
    music_path = Path(music_dir)

    if not music_path.exists():
        cprint(f"⚠️ Music directory not found: {music_dir}", "yellow")
        return

    for style in ['upbeat', 'chill', 'epic']:
        style_dir = music_path / style
        if style_dir.exists():
            tracks = list(style_dir.glob('*.mp3')) + list(style_dir.glob('*.wav'))
            AudioProcessor.MUSIC_LIBRARY[style] = [str(t) for t in tracks]
            cprint(f"🎵 Loaded {len(tracks)} tracks for '{style}' style", "green")


if __name__ == "__main__":
    print("🎵 Audio Processor Test")
    print("=" * 50)

    processor = AudioProcessor()

    if processor.ffmpeg_available:
        print("✅ FFmpeg is available")
        print("\nAvailable features:")
        print("  - Audio normalization (to -14 LUFS)")
        print("  - Noise reduction")
        print("  - Background music with ducking")
        print("  - Sound effects")
        print("  - Dynamic range compression")
        print("  - Voice clarity enhancement")
    else:
        print("❌ FFmpeg not found")
        print("Install with: brew install ffmpeg (macOS)")
