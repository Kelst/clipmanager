"""
Visual Effects - Покращені візуальні ефекти для вірусних відео

Цей модуль містить різні стилі анімації субтитрів та візуальні hooks
для створення більш engaging контенту.
"""

from moviepy import TextClip, ColorClip, CompositeVideoClip, ImageClip
import numpy as np
from typing import List, Dict, Tuple, Optional
import subtitles_config as config


# ========================
# SUBTITLE ANIMATION STYLES
# ========================

def create_karaoke_subtitles(words_timeline: List[Dict], video_width: int, video_height: int, clip_duration: float) -> List:
    """
    Karaoke effect - поточне слово підсвічується іншим кольором

    Args:
        words_timeline: Список слів з timing
        video_width: Ширина відео
        video_height: Висота відео
        clip_duration: Тривалість кліпу

    Returns:
        Список subtitle clips з karaoke ефектом
    """
    subtitle_clips = []

    if not words_timeline:
        return subtitle_clips

    # Групуємо слова
    max_words_per_line = 5
    current_group = []
    current_start = 0

    for i, word_info in enumerate(words_timeline):
        if not current_group:
            current_start = word_info['start']

        current_group.append(word_info)

        if len(current_group) >= max_words_per_line or i == len(words_timeline) - 1:
            group_end = current_group[-1]['end']
            position = config.get_position(video_width, video_height)

            # Базовий текст (білий) - показується весь час
            full_text = ' '.join([w['word'] for w in current_group])
            base_clip = TextClip(
                text=full_text,
                font=config.FONT_FAMILY,
                font_size=config.FONT_SIZE,
                color='white',  # Базовий колір
                stroke_color=config.STROKE_COLOR,
                stroke_width=config.STROKE_WIDTH,
                method='caption',
                size=(config.MAX_WIDTH or video_width - 100, None)
            )
            base_clip = base_clip.with_position(position)
            base_clip = base_clip.with_start(current_start)
            base_clip = base_clip.with_duration(group_end - current_start)
            subtitle_clips.append(base_clip)

            # Підсвічені слова (жовтий) - з'являються по черзі
            for word_idx, word_info in enumerate(current_group):
                word_start = word_info['start']
                word_end = word_info['end']
                word = word_info['word']

                # Створюємо підсвічене слово
                # Трюк: створюємо весь текст, але маскуємо непотрібні частини
                highlighted_text = ' '.join([
                    w['word'] if idx <= word_idx else ' ' * len(w['word'])
                    for idx, w in enumerate(current_group)
                ])

                highlight_clip = TextClip(
                    text=highlighted_text,
                    font=config.FONT_FAMILY,
                    font_size=config.FONT_SIZE,
                    color=config.HIGHLIGHT_COLOR,  # Жовтий для підсвічування
                    stroke_color=config.STROKE_COLOR,
                    stroke_width=config.STROKE_WIDTH,
                    method='caption',
                    size=(config.MAX_WIDTH or video_width - 100, None)
                )
                highlight_clip = highlight_clip.with_position(position)
                highlight_clip = highlight_clip.with_start(word_start)
                highlight_clip = highlight_clip.with_duration(word_end - word_start)
                subtitle_clips.append(highlight_clip)

            # Скидаємо групу
            current_group = []

    return subtitle_clips


def create_pop_in_subtitles(words_timeline: List[Dict], video_width: int, video_height: int, clip_duration: float) -> List:
    """
    Pop-in effect - слова "вистрибують" зі збільшенням

    Ефект: кожне слово з'являється з масштабом 0 → 1.2 → 1.0
    """
    subtitle_clips = []

    if not words_timeline:
        return subtitle_clips

    max_words_per_line = 4  # Трохи менше для кращого ефекту
    current_group = []
    current_start = 0

    for i, word_info in enumerate(words_timeline):
        if not current_group:
            current_start = word_info['start']

        current_group.append(word_info)

        if len(current_group) >= max_words_per_line or i == len(words_timeline) - 1:
            group_end = current_group[-1]['end']
            position = config.get_position(video_width, video_height)

            # Кожне слово з'являється окремо з pop ефектом
            for word_idx, word_info in enumerate(current_group):
                word_start = word_info['start']
                word_end = group_end  # Показуємо до кінця групи
                word = word_info['word']

                # Створюємо текст (всі попередні + поточне слово)
                text_so_far = ' '.join([w['word'] for w in current_group[:word_idx + 1]])

                # Створюємо clip
                word_clip = TextClip(
                    text=text_so_far,
                    font=config.FONT_FAMILY,
                    font_size=config.FONT_SIZE,
                    color=config.HIGHLIGHT_COLOR,
                    stroke_color=config.STROKE_COLOR,
                    stroke_width=config.STROKE_WIDTH,
                    method='caption',
                    size=(config.MAX_WIDTH or video_width - 100, None)
                )

                # Pop анімація: scale 0 → 1.2 → 1.0 за 0.2 секунди
                pop_duration = 0.2
                word_clip = word_clip.with_position(position)
                word_clip = word_clip.with_start(word_start)

                # Тривалість показу
                display_duration = word_end - word_start
                word_clip = word_clip.with_duration(display_duration)

                # Resize анімація (наближення до pop ефекту)
                def scale_func(t):
                    if t < pop_duration:
                        # Pop: 0 → 1.2
                        progress = t / pop_duration
                        scale = progress * 1.2
                        return scale
                    else:
                        # Settle: 1.2 → 1.0
                        return 1.0

                try:
                    word_clip = word_clip.with_effects([lambda clip: clip.resized(lambda t: scale_func(t))])
                except:
                    # Fallback якщо resize не працює
                    pass

                subtitle_clips.append(word_clip)

            current_group = []

    return subtitle_clips


def create_bounce_subtitles(words_timeline: List[Dict], video_width: int, video_height: int, clip_duration: float) -> List:
    """
    Bounce effect - слова "підстрибують" при появі
    """
    subtitle_clips = []

    if not words_timeline:
        return subtitle_clips

    max_words_per_line = 4
    current_group = []
    current_start = 0

    for i, word_info in enumerate(words_timeline):
        if not current_group:
            current_start = word_info['start']

        current_group.append(word_info)

        if len(current_group) >= max_words_per_line or i == len(words_timeline) - 1:
            group_end = current_group[-1]['end']
            base_position = config.get_position(video_width, video_height)

            for word_idx, word_info in enumerate(current_group):
                word_start = word_info['start']
                word_end = group_end
                text_so_far = ' '.join([w['word'] for w in current_group[:word_idx + 1]])

                word_clip = TextClip(
                    text=text_so_far,
                    font=config.FONT_FAMILY,
                    font_size=config.FONT_SIZE,
                    color=config.HIGHLIGHT_COLOR,
                    stroke_color=config.STROKE_COLOR,
                    stroke_width=config.STROKE_WIDTH,
                    method='caption',
                    size=(config.MAX_WIDTH or video_width - 100, None)
                )

                # Bounce анімація - зміна Y позиції
                bounce_duration = 0.3
                bounce_height = 30  # пікселі підскоку

                def position_func(t):
                    if t < bounce_duration:
                        # Bounce up and down
                        progress = t / bounce_duration
                        y_offset = bounce_height * (1 - progress) * np.sin(progress * np.pi * 2)

                        # Обчислюємо базову позицію
                        if isinstance(base_position, tuple):
                            base_x, base_y = base_position
                        else:
                            base_x, base_y = video_width // 2, video_height - 200

                        return (base_x, base_y - y_offset)
                    else:
                        return base_position

                word_clip = word_clip.with_position(position_func)
                word_clip = word_clip.with_start(word_start)
                word_clip = word_clip.with_duration(word_end - word_start)

                subtitle_clips.append(word_clip)

            current_group = []

    return subtitle_clips


def create_wave_subtitles(words_timeline: List[Dict], video_width: int, video_height: int, clip_duration: float) -> List:
    """
    Wave effect - слова хвилюються
    """
    subtitle_clips = []

    if not words_timeline:
        return subtitle_clips

    # Створюємо всі слова одразу з хвильовою анімацією
    position = config.get_position(video_width, video_height)

    for word_idx, word_info in enumerate(words_timeline):
        word = word_info['word']
        word_start = word_info['start']
        word_end = word_info['end']

        # Кожне слово окремо для незалежної анімації
        word_clip = TextClip(
            text=word,
            font=config.FONT_FAMILY,
            font_size=config.FONT_SIZE,
            color=config.HIGHLIGHT_COLOR,
            stroke_color=config.STROKE_COLOR,
            stroke_width=config.STROKE_WIDTH
        )

        # Wave motion
        wave_amplitude = 15
        wave_frequency = 2

        def wave_position(t, base_pos, word_index):
            if isinstance(base_pos, tuple):
                x, y = base_pos
            else:
                x, y = video_width // 2, video_height - 200

            # Хвиля з затримкою для кожного слова
            phase = word_index * 0.2
            y_wave = wave_amplitude * np.sin(2 * np.pi * wave_frequency * t + phase)

            return (x + word_index * 80, y + y_wave)  # Розміщуємо слова горизонтально

        word_clip = word_clip.with_position(lambda t: wave_position(t, position, word_idx))
        word_clip = word_clip.with_start(word_start)
        word_clip = word_clip.with_duration(word_end - word_start)

        subtitle_clips.append(word_clip)

    return subtitle_clips


# ========================
# VISUAL HOOKS
# ========================

def create_countdown_hook(duration: float = 3.0, video_width: int = 1080, video_height: int = 1920) -> List:
    """
    Створює countdown таймер в початку відео
    "Wait for it... 3... 2... 1..."

    Args:
        duration: Тривалість countdown
        video_width: Ширина відео
        video_height: Висота відео

    Returns:
        Список clips для countdown
    """
    countdown_clips = []

    # "Wait for it..." текст
    wait_text = TextClip(
        text="Wait for it...",
        font=config.FONT_FAMILY,
        font_size=60,
        color='yellow',
        stroke_color='black',
        stroke_width=4
    )
    wait_text = wait_text.with_position(('center', video_height // 3))
    wait_text = wait_text.with_start(0)
    wait_text = wait_text.with_duration(duration * 0.4)
    countdown_clips.append(wait_text)

    # Цифри 3, 2, 1
    numbers = [3, 2, 1]
    start_time = duration * 0.4

    for i, num in enumerate(numbers):
        num_duration = (duration * 0.6) / 3

        number_text = TextClip(
            text=str(num),
            font=config.FONT_FAMILY,
            font_size=120,
            color='red',
            stroke_color='white',
            stroke_width=6
        )
        number_text = number_text.with_position('center')
        number_text = number_text.with_start(start_time + i * num_duration)
        number_text = number_text.with_duration(num_duration)

        countdown_clips.append(number_text)

    return countdown_clips


def create_progress_bar(start_time: float, end_time: float, video_width: int = 1080) -> ColorClip:
    """
    Створює progress bar який показує прогрес відео

    Args:
        start_time: Початок
        end_time: Кінець
        video_width: Ширина відео

    Returns:
        Progress bar clip
    """
    bar_height = 8
    bar_width = video_width - 40  # Відступи по боках

    # Створюємо progress bar через анімацію ширини
    def make_frame(t):
        progress = min(1.0, t / (end_time - start_time))
        current_width = int(bar_width * progress)

        # Створюємо frame з прогрес-баром
        frame = np.zeros((bar_height, bar_width, 3), dtype=np.uint8)
        frame[:, :current_width] = [255, 215, 0]  # Золотий колір

        return frame

    progress_clip = ColorClip(
        size=(bar_width, bar_height),
        color=(255, 215, 0),  # Gold
        duration=end_time - start_time
    )
    progress_clip = progress_clip.with_make_frame(make_frame)
    progress_clip = progress_clip.with_position((20, 20))  # Верхній лівий кут
    progress_clip = progress_clip.with_start(start_time)

    return progress_clip


def create_emoji_reaction(emoji: str, timestamp: float, duration: float = 1.0,
                          video_width: int = 1080, video_height: int = 1920) -> TextClip:
    """
    Додає emoji reaction в певний момент

    Args:
        emoji: Emoji символ (напр. "😱", "🔥", "💯")
        timestamp: Час появи
        duration: Тривалість показу
        video_width: Ширина відео
        video_height: Висота відео

    Returns:
        Emoji clip
    """
    emoji_clip = TextClip(
        text=emoji,
        font='Arial',  # Emojis підтримуються в Arial
        font_size=100,
        color='white'
    )

    # Анімація: з'являється з боку, рухається вгору і зникає
    start_x = video_width + 50
    end_x = video_width - 100
    start_y = video_height // 2
    end_y = video_height // 2 - 200

    def emoji_position(t):
        progress = t / duration
        x = start_x - (start_x - end_x) * progress
        y = start_y - (start_y - end_y) * progress
        return (x, y)

    # Simplified - use fixed opacity instead of animated
    # (MoviePy opacity animation can be tricky)
    emoji_clip = emoji_clip.with_position(emoji_position)
    emoji_clip = emoji_clip.with_start(timestamp)
    emoji_clip = emoji_clip.with_duration(duration)

    # Optional: можна додати fade через effects якщо потрібно
    # emoji_clip = emoji_clip.with_effects([vfx.fadein(duration * 0.2), vfx.fadeout(duration * 0.2)])

    return emoji_clip


def create_cta_overlay(text: str, start_time: float, duration: float = 3.0,
                       video_width: int = 1080, video_height: int = 1920) -> List:
    """
    Створює Call-to-Action overlay (напр. "Follow for Part 2")

    Args:
        text: Текст CTA
        start_time: Час появи
        duration: Тривалість
        video_width: Ширина відео
        video_height: Висота відео

    Returns:
        Список CTA clips
    """
    cta_clips = []

    # Напівпрозорий фон
    background = ColorClip(
        size=(video_width - 100, 120),
        color=(0, 0, 0),
        duration=duration
    )
    background = background.with_opacity(0.7)
    background = background.with_position(('center', video_height - 200))
    background = background.with_start(start_time)
    cta_clips.append(background)

    # Текст CTA
    cta_text = TextClip(
        text=text,
        font=config.FONT_FAMILY,
        font_size=50,
        color='yellow',
        stroke_color='black',
        stroke_width=3,
        method='caption',
        size=(video_width - 140, None)
    )
    cta_text = cta_text.with_position(('center', video_height - 190))
    cta_text = cta_text.with_start(start_time)
    cta_text = cta_text.with_duration(duration)
    cta_clips.append(cta_text)

    # Анімація пульсації
    def pulse_opacity(t):
        return 0.8 + 0.2 * np.sin(t * 4 * np.pi)

    try:
        cta_text = cta_text.with_opacity(pulse_opacity)
    except:
        pass

    return cta_clips


# ========================
# HELPER FUNCTIONS
# ========================

def get_subtitle_style(style_name: str):
    """
    Повертає функцію для створення субтитрів відповідного стилю

    Args:
        style_name: Назва стилю ('karaoke', 'pop', 'bounce', 'wave', 'typewriter')

    Returns:
        Функція для створення субтитрів
    """
    styles = {
        'karaoke': create_karaoke_subtitles,
        'pop': create_pop_in_subtitles,
        'pop_in': create_pop_in_subtitles,
        'bounce': create_bounce_subtitles,
        'wave': create_wave_subtitles,
    }

    return styles.get(style_name.lower())


if __name__ == "__main__":
    print("🎨 Visual Effects Module")
    print("=" * 50)
    print("Available subtitle styles:")
    print("  - karaoke: Karaoke highlight effect")
    print("  - pop_in: Pop-in animation")
    print("  - bounce: Bounce animation")
    print("  - wave: Wave motion")
    print("\nAvailable hooks:")
    print("  - countdown: 3-2-1 countdown")
    print("  - progress_bar: Progress indicator")
    print("  - emoji_reaction: Emoji overlays")
    print("  - cta_overlay: Call-to-action")
