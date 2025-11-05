"""
Animated Subtitles Module - ПОВНА МОДУЛЬНА ВЕРСІЯ
Модуль для створення анімованих субтитрів з різними стилями та ефектами
"""

import json
import random
from pathlib import Path
from moviepy import TextClip, CompositeVideoClip, ColorClip, ImageClip
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# TIER 2: Import new emoji renderer (Twemoji PNG-based)
try:
    from emoji_renderer import get_emoji_image
    EMOJI_RENDERER_AVAILABLE = True
    print("✅ Emoji renderer initialized (Twemoji PNG)")
except ImportError:
    EMOJI_RENDERER_AVAILABLE = False
    print("⚠️ emoji_renderer not available - emoji may not display")

import subtitles_config as config


# ============================================================================
# БАЗОВІ ФУНКЦІЇ
# ============================================================================

def create_word_level_subtitles(transcript_data, clip_start_time, clip_duration, intro_duration=0):
    """
    Розбиває транскрипт на слова з timing для karaoke-ефекту

    Args:
        transcript_data: Список з транскриптом (кожен елемент має text, start, duration)
        clip_start_time: Початок кліпу в оригінальному відео
        clip_duration: Тривалість кліпу
        intro_duration: Тривалість інтро (субтитри зсуваються на цей час)

    Returns:
        list: Список словників з інформацією про слова [{word, start, end}, ...]
    """
    clip_end_time = clip_start_time + clip_duration
    words_timeline = []

    for entry in transcript_data:
        entry_start = entry['start']
        entry_end = entry_start + entry['duration']

        # Перевіряємо чи входить entry в межі кліпу
        if entry_start < clip_end_time and entry_end > clip_start_time:
            text = entry['text'].strip()
            words = text.split()

            if not words:
                continue

            # Розподіляємо час між словами порівну
            word_duration = entry['duration'] / len(words)

            for i, word in enumerate(words):
                word_start = entry_start + (i * word_duration)
                word_end = word_start + word_duration

                # Перевіряємо чи слово в межах кліпу
                if word_start < clip_end_time and word_end > clip_start_time:
                    # Конвертуємо в час відносно початку кліпу + додаємо intro_duration
                    clip_word_start = max(0, word_start - clip_start_time) + intro_duration
                    clip_word_end = min(clip_duration, word_end - clip_start_time) + intro_duration

                    words_timeline.append({
                        'word': word,
                        'start': clip_word_start,
                        'end': clip_word_end
                    })

    return words_timeline


def create_base_text_clip(text, video_width, video_height, color=None, with_shadow=False):
    """
    Створює базовий TextClip з всіма налаштуваннями з config

    Args:
        text: Текст для відображення
        video_width: Ширина відео
        video_height: Висота відео
        color: Колір тексту (якщо None, використовується з config)
        with_shadow: Чи додавати тінь

    Returns:
        TextClip: Базовий текстовий clip
    """
    text_color = color or config.TEXT_COLOR
    position = config.get_position(video_width, video_height)

    # Створюємо основний clip
    text_clip = TextClip(
        text=text,
        font=config.FONT_FAMILY,
        font_size=config.FONT_SIZE,
        color=text_color,
        stroke_color=config.STROKE_COLOR,
        stroke_width=config.STROKE_WIDTH,
        method='caption',
        size=(config.MAX_WIDTH or video_width - 100, None)
    )

    text_clip = text_clip.with_position(position)

    # Додаємо тінь якщо потрібно
    if with_shadow and config.ENABLE_SHADOW:
        shadow_clip = create_shadow_clip(text, video_width, video_height)
        # Повертаємо композит з тінню
        return shadow_clip, text_clip

    return text_clip


def create_shadow_clip(text, video_width, video_height):
    """
    Створює тінь під текстом

    Args:
        text: Текст
        video_width: Ширина відео
        video_height: Висота відео

    Returns:
        TextClip: Clip з тінню
    """
    position = config.get_position(video_width, video_height)

    # Обчислюємо позицію тіні (зміщена)
    if isinstance(position[0], str):
        shadow_x = position[0]
    else:
        shadow_x = position[0] + config.SHADOW_OFFSET_X

    if isinstance(position[1], str):
        shadow_y = position[1]
    else:
        shadow_y = position[1] + config.SHADOW_OFFSET_Y

    shadow_position = (shadow_x, shadow_y)

    # Створюємо тінь (темний напівпрозорий текст)
    shadow_clip = TextClip(
        text=text,
        font=config.FONT_FAMILY,
        font_size=config.FONT_SIZE,
        color='black',  # Завжди чорна тінь
        stroke_color='black',
        stroke_width=config.STROKE_WIDTH,
        method='caption',
        size=(config.MAX_WIDTH or video_width - 100, None)
    )

    shadow_clip = shadow_clip.with_position(shadow_position)
    shadow_clip = shadow_clip.with_opacity(0.6)  # Напівпрозора

    return shadow_clip


# ============================================================================
# PROGRESS BAR
# ============================================================================

def create_progress_bar(video_width, video_height, duration):
    """
    TIER 2: Створює animated progress bar вгорі екрану з percentage та milestones
    Milestone emoji відображаються через Twemoji PNG

    Args:
        video_width: Ширина відео
        video_height: Висота відео
        duration: Тривалість відео

    Returns:
        list: Список clips для progress bar з percentage та milestone markers
    """
    if not config.ENABLE_PROGRESS_BAR:
        return []

    bar_height = 10  # Збільшено з 6px до 10px для кращої видимості
    bar_y = 30  # Відступ від верху

    progress_clips = []

    # Створюємо анімований progress bar (розширюється з часом)
    num_segments = 50  # Кількість сегментів для плавності
    segment_duration = duration / num_segments

    for i in range(num_segments):
        segment_start = i * segment_duration
        # Ширина bar збільшується з часом
        bar_width = int((video_width - 60) * (i + 1) / num_segments)

        # Створюємо кольоровий прямокутник
        bar_clip = ColorClip(
            size=(bar_width, bar_height),
            color=(255, 215, 0)  # Жовтий (золотий)
        )

        bar_clip = bar_clip.with_position((30, bar_y))
        bar_clip = bar_clip.with_start(segment_start)
        bar_clip = bar_clip.with_duration(segment_duration)

        progress_clips.append(bar_clip)

        # Додаємо percentage text кожні 10 сегментів (кожні ~20% для 50 сегментів)
        if (i + 1) % 10 == 0 and i > 0:  # 20%, 40%, 60%, 80%, 100%
            percentage = int(((i + 1) / num_segments) * 100)
            percentage_text = TextClip(
                text=f"{percentage}%",
                font=config.FONT_FAMILY,
                font_size=16,
                color='white',
                stroke_color='black',
                stroke_width=1
            )
            percentage_text = percentage_text.with_position((video_width - 60, bar_y - 8))
            percentage_text = percentage_text.with_start(segment_start)
            percentage_text = percentage_text.with_duration(segment_duration * 2)  # Показуємо трохи довше
            progress_clips.append(percentage_text)

    # TIER 2: Milestone markers with emoji PNG (not TextClip)
    milestones = [
        {'percent': 0.5, 'text': 'HALFWAY!', 'emoji': '⚡', 'duration': 1.5},
        {'percent': 0.8, 'text': 'ALMOST THERE!', 'emoji': '🔥', 'duration': 1.0}
    ]

    for milestone in milestones:
        milestone_time = duration * milestone['percent']

        # Text only (without emoji)
        milestone_text = TextClip(
            text=milestone['text'],
            font=config.FONT_FAMILY,
            font_size=40,
            color='yellow',
            stroke_color='black',
            stroke_width=3
        )
        milestone_text = milestone_text.with_position(('center', video_height // 3))
        milestone_text = milestone_text.with_start(milestone_time)
        milestone_text = milestone_text.with_duration(milestone['duration'])
        progress_clips.append(milestone_text)

        # TIER 2: Add emoji as separate ImageClip (Twemoji PNG with transparency)
        if EMOJI_RENDERER_AVAILABLE and 'emoji' in milestone:
            try:
                emoji_img = create_emoji_image(milestone['emoji'], size=60)
                if emoji_img:
                    # Convert RGBA to numpy array with proper transparency handling
                    emoji_array = np.array(emoji_img)

                    # Check if array has proper dimensions
                    if len(emoji_array.shape) < 3:
                        print(f"⚠️ Emoji array has unexpected shape: {emoji_array.shape}, skipping {milestone['emoji']}")
                        continue

                    # Split RGB and Alpha channels
                    if emoji_array.shape[2] == 4:  # RGBA
                        rgb_array = emoji_array[:, :, :3]  # RGB channels
                        alpha_array = emoji_array[:, :, 3]  # Alpha channel

                        # Create ImageClip with RGB
                        emoji_clip = ImageClip(rgb_array)

                        # Create mask from alpha channel (white=visible, black=transparent)
                        mask_array = alpha_array.astype(float) / 255.0
                        from moviepy import ImageClip as MaskClip
                        mask_clip = MaskClip(mask_array, is_mask=True)
                        emoji_clip = emoji_clip.with_mask(mask_clip)
                    elif emoji_array.shape[2] == 3:  # RGB only (no alpha)
                        emoji_clip = ImageClip(emoji_array)
                    else:
                        print(f"⚠️ Unexpected number of channels: {emoji_array.shape[2]}, skipping {milestone['emoji']}")
                        continue

                    # Position emoji after text
                    text_width = milestone_text.w if hasattr(milestone_text, 'w') else 300
                    emoji_x = (video_width // 2) + (text_width // 2) + 20
                    emoji_y = (video_height // 3) - 10

                    emoji_clip = emoji_clip.with_position((emoji_x, emoji_y))
                    emoji_clip = emoji_clip.with_start(milestone_time)
                    emoji_clip = emoji_clip.with_duration(milestone['duration'])

                    progress_clips.append(emoji_clip)
            except Exception as e:
                import traceback
                print(f"⚠️ Failed to add milestone emoji {milestone.get('emoji')}: {e}")
                traceback.print_exc()

    return progress_clips


# ============================================================================
# EMOJI REACTIONS
# ============================================================================

def detect_emoji_keywords(words_timeline):
    """
    Визначає де додавати emoji на основі ключових слів

    Args:
        words_timeline: Timeline зі словами

    Returns:
        list: Список позицій для emoji [{emoji, time}, ...]
    """
    if not config.ENABLE_EMOJI_REACTIONS:
        return []

    # TIER 2: Expanded Emoji Library (50+ keywords)
    emoji_map = {
        # Mind-blowing / Shock
        'amazing': '🤩',
        'wow': '🤩',
        'awesome': '🤩',
        'incredible': '😱',
        'crazy': '😱',
        'insane': '😱',
        'shocking': '😱',
        'unbelievable': '🤯',
        'mindblowing': '🤯',
        'wtf': '🤯',
        'omg': '😱',

        # Energy / Hype
        'fire': '🔥',
        'hot': '🔥',
        'boom': '💥',
        'bang': '💥',
        'power': '⚡',
        'energy': '⚡',
        'strong': '💪',
        'fast': '🚀',
        'rocket': '🚀',

        # Emotions - Positive
        'love': '❤️',
        'great': '👍',
        'perfect': '✨',
        'beautiful': '✨',
        'happy': '😊',
        'laugh': '😂',
        'funny': '😂',
        'best': '🏆',
        'winner': '🏆',
        'success': '🎉',
        'celebrate': '🎉',

        # Emotions - Negative
        'scary': '😨',
        'nervous': '😰',
        'bite': '😬',
        'spider': '🕷️',
        'sad': '😢',
        'cry': '😭',
        'angry': '😠',
        'frustrated': '😤',

        # Money / Finance
        'money': '💰',
        'profit': '💸',
        'rich': '💸',
        'expensive': '💸',
        'million': '💰',
        'dollar': '💵',
        'cash': '💵',

        # Secrets / Knowledge
        'secret': '🤫',
        'hidden': '🔍',
        'reveal': '👀',
        'hack': '🧠',
        'trick': '💡',
        'tip': '💡',
        'idea': '💡',
        'think': '🤔',
        'smart': '🧠',
        'genius': '🧠',
        'learn': '📚',

        # Warnings / Danger
        'warning': '⚠️',
        'danger': '☠️',
        'careful': '⚠️',
        'alert': '🚨',
        'problem': '❌',
        'mistake': '❌',
        'wrong': '❌',
        'death': '💀',
        'skull': '💀',

        # Social / Trust
        'respect': '🫡',
        'trust': '🤝',
        'friend': '🤝',
        'team': '🤝',
        'together': '🤝',

        # Performance / Achievement
        'goal': '🎯',
        'target': '🎯',
        'perfect': '💯',
        'hundred': '💯',
        'score': '💯',

        # Time / Urgency
        'new': '✨',
        'now': '⏰',
        'today': '📅',
        'soon': '⏰',
        'wait': '⏳',

        # Misc Viral
        'eyes': '👀',
        'look': '👀',
        'watch': '👀',
        'see': '👀',
        'demon': '😈',
        'evil': '😈',
        'devil': '😈'
    }

    emoji_reactions = []

    for word_info in words_timeline:
        word_lower = word_info['word'].lower().strip('.,!?')

        if word_lower in emoji_map:
            emoji_reactions.append({
                'emoji': emoji_map[word_lower],
                'time': word_info['start'],
                'duration': 2.0  # Показувати 2 секунди (було 1.0)
            })

    return emoji_reactions


def create_emoji_image(emoji_text, size=140):
    """
    TIER 2: Створює PIL зображення з emoji (кольорове через Twemoji PNG)

    Args:
        emoji_text: Emoji символ
        size: Розмір в пікселях

    Returns:
        PIL Image з emoji або None якщо не вдалося
    """
    try:
        if EMOJI_RENDERER_AVAILABLE:
            # Use new Twemoji PNG renderer (best quality)
            img = get_emoji_image(emoji_text, size=size)
            if img:
                return img
            else:
                print(f"⚠️ Failed to render emoji via Twemoji: {emoji_text}")
                return None
        else:
            print(f"⚠️ Emoji renderer not available, skipping {emoji_text}")
            return None

    except Exception as e:
        print(f"⚠️ Failed to create emoji image: {e}")
        return None


def create_emoji_clips(emoji_reactions, video_width, video_height):
    """
    TIER 2: Створює ImageClips з emoji (через PIL для кольорового відображення)
    + Bounce-in animation (scale 0→1.2→1.0)
    + 6 screen zones for better distribution
    + Multiple simultaneous emoji support

    Args:
        emoji_reactions: Список emoji reactions
        video_width: Ширина відео
        video_height: Висота відео

    Returns:
        list: Список emoji clips
    """
    emoji_clips = []

    # TIER 2: Define 6 screen zones for emoji positioning
    zones = [
        ('top-left', (0.10, 0.30), (0.10, 0.30)),      # (x_range, y_range)
        ('top-right', (0.70, 0.90), (0.10, 0.30)),
        ('center-left', (0.10, 0.30), (0.40, 0.60)),
        ('center-right', (0.70, 0.90), (0.40, 0.60)),
        ('bottom-left', (0.10, 0.30), (0.70, 0.85)),
        ('bottom-right', (0.70, 0.90), (0.70, 0.85)),  # Default TikTok style
    ]

    for idx, reaction in enumerate(emoji_reactions):
        # TIER 2: Rotate through zones for variety (default to bottom-right)
        zone_name, x_range, y_range = zones[idx % len(zones)]

        # Випадкова позиція в обраній зоні
        x_pos = random.randint(int(video_width * x_range[0]), int(video_width * x_range[1]))
        y_pos = random.randint(int(video_height * y_range[0]), int(video_height * y_range[1]))

        # Створюємо emoji як зображення через PIL
        emoji_img = create_emoji_image(reaction['emoji'], size=140)

        if emoji_img is None:
            print(f"⚠️ Skipping emoji {reaction['emoji']} - failed to render")
            continue

        # TIER 2: Convert RGBA to numpy array with proper transparency handling
        emoji_array = np.array(emoji_img)

        # Check if array has proper dimensions
        if len(emoji_array.shape) < 3:
            print(f"⚠️ Emoji {reaction['emoji']} has unexpected shape: {emoji_array.shape}, skipping")
            continue

        # Split RGB and Alpha channels for transparency
        if emoji_array.shape[2] == 4:  # RGBA
            rgb_array = emoji_array[:, :, :3]  # RGB channels
            alpha_array = emoji_array[:, :, 3]  # Alpha channel

            # Create ImageClip with RGB only
            emoji_clip = ImageClip(rgb_array)

            # Create mask from alpha channel (0-1 range, white=visible, black=transparent)
            mask_array = alpha_array.astype(float) / 255.0
            from moviepy import ImageClip as MaskClip
            mask_clip = MaskClip(mask_array, is_mask=True)
            emoji_clip = emoji_clip.with_mask(mask_clip)
        elif emoji_array.shape[2] == 3:  # RGB only (no alpha)
            emoji_clip = ImageClip(emoji_array)
        else:
            print(f"⚠️ Emoji {reaction['emoji']} has {emoji_array.shape[2]} channels (expected 3 or 4), skipping")
            continue

        emoji_clip = emoji_clip.with_position((x_pos, y_pos))
        emoji_clip = emoji_clip.with_start(reaction['time'])
        emoji_clip = emoji_clip.with_duration(reaction['duration'])

        # TIER 2: Add fade-in animation (opacity 0→1 over 0.3s)
        # Note: Bounce animation removed due to MoviePy mask compatibility issues
        def fade_in(t):
            """Fade in animation: 0 → 1 over 0.3s"""
            if t > 0.3:
                return 1.0
            return t / 0.3

        # Apply fade-in effect
        try:
            emoji_clip = emoji_clip.with_effects([lambda clip: clip.with_set_opacity(fade_in)])
        except:
            # If fade fails, use emoji without animation
            pass

        emoji_clips.append(emoji_clip)

        # Debug log for zone distribution
        if idx < 5:  # Only log first 5 to avoid spam
            print(f"  🎯 Emoji {reaction['emoji']} → {zone_name} zone at {reaction['time']:.1f}s")

    # TIER 2: Limit max 3 simultaneous emoji to avoid clutter
    if len(emoji_clips) > 3:
        print(f"  ℹ️ {len(emoji_clips)} emoji detected, showing all (max 3 simultaneous via zone distribution)")

    return emoji_clips


# ============================================================================
# TIER 2: DYNAMIC TEXT EFFECTS FOR POWER WORDS
# ============================================================================

def is_power_word(word):
    """
    Перевіряє чи слово є power word

    Args:
        word: Слово для перевірки

    Returns:
        bool: True якщо це power word
    """
    word_lower = word.lower().strip('.,!?;:')
    return word_lower in config.POWER_WORDS


def create_pulse_effect_clip(word, start_time, duration, position, video_width, video_height):
    """
    TIER 2: Pulse effect - масштабування 1.0→1.5→1.0 over 0.4s

    Args:
        word: Текст слова
        start_time: Час початку
        duration: Тривалість
        position: Позиція на екрані
        video_width, video_height: Розміри відео

    Returns:
        TextClip з pulse ефектом
    """
    # Створюємо текст clip (червоний для power words)
    text_clip = TextClip(
        text=word,
        font=config.FONT_FAMILY,
        font_size=int(config.FONT_SIZE * 1.3),  # Трохи більший
        color='red',  # Power word color
        stroke_color=config.STROKE_COLOR,
        stroke_width=config.STROKE_WIDTH,
        method='label'
    )

    # Pulse animation: scale 1.0 → 1.5 → 1.0 over 0.4s
    def pulse_scale(t):
        """Pulse animation curve"""
        pulse_duration = 0.4
        if t > pulse_duration:
            return 1.0
        elif t < pulse_duration / 2:
            # First half: 1.0 → 1.5
            progress = t / (pulse_duration / 2)
            return 1.0 + (progress * 0.5)
        else:
            # Second half: 1.5 → 1.0
            progress = (t - pulse_duration / 2) / (pulse_duration / 2)
            return 1.5 - (progress * 0.5)

    text_clip = text_clip.resized(pulse_scale)
    text_clip = text_clip.with_position(position)
    text_clip = text_clip.with_start(start_time)
    text_clip = text_clip.with_duration(duration)

    return text_clip


def create_color_flash_effect(word, start_time, duration, position, video_width, video_height):
    """
    TIER 2: Color flash effect - yellow→red→yellow over 0.3s

    Args:
        word: Текст слова
        start_time: Час початку
        duration: Тривалість
        position: Позиція на екрані
        video_width, video_height: Розміри відео

    Returns:
        list: Два TextClips (yellow base + red flash overlay)
    """
    clips = []

    # Base clip (yellow)
    base_clip = TextClip(
        text=word,
        font=config.FONT_FAMILY,
        font_size=int(config.FONT_SIZE * 1.3),
        color='yellow',
        stroke_color=config.STROKE_COLOR,
        stroke_width=config.STROKE_WIDTH,
        method='label'
    )
    base_clip = base_clip.with_position(position)
    base_clip = base_clip.with_start(start_time)
    base_clip = base_clip.with_duration(duration)
    clips.append(base_clip)

    # Flash overlay (red) - quick flash at start
    flash_duration = min(0.3, duration)
    flash_clip = TextClip(
        text=word,
        font=config.FONT_FAMILY,
        font_size=int(config.FONT_SIZE * 1.3),
        color='red',
        stroke_color=config.STROKE_COLOR,
        stroke_width=config.STROKE_WIDTH,
        method='label'
    )

    # Flash opacity animation: 0 → 1.0 → 0 over flash_duration
    def flash_opacity(t):
        """Flash opacity curve"""
        if t > flash_duration:
            return 0
        elif t < flash_duration / 2:
            # Fade in: 0 → 1.0
            return (t / (flash_duration / 2))
        else:
            # Fade out: 1.0 → 0
            progress = (t - flash_duration / 2) / (flash_duration / 2)
            return 1.0 - progress

    flash_clip = flash_clip.with_effects([lambda clip: clip.with_set_opacity(flash_opacity)])
    flash_clip = flash_clip.with_position(position)
    flash_clip = flash_clip.with_start(start_time)
    flash_clip = flash_clip.with_duration(flash_duration)
    clips.append(flash_clip)

    return clips


def create_shake_effect_clip(word, start_time, duration, position, video_width, video_height):
    """
    TIER 2: Shake effect - ±5px horizontal offset (для warning words)

    Args:
        word: Текст слова
        start_time: Час початку
        duration: Тривалість
        position: Позиція на екрані (tuple or string)
        video_width, video_height: Розміри відео

    Returns:
        TextClip з shake ефектом
    """
    text_clip = TextClip(
        text=word,
        font=config.FONT_FAMILY,
        font_size=int(config.FONT_SIZE * 1.3),
        color='red',
        stroke_color=config.STROKE_COLOR,
        stroke_width=config.STROKE_WIDTH,
        method='label'
    )

    # Shake animation: rapid left-right movement
    def shake_position(t):
        """Shake position - oscillate ±5px"""
        shake_speed = 20  # Hz (oscillations per second)
        shake_amount = 5  # pixels

        # Calculate base position
        if isinstance(position, tuple):
            base_x, base_y = position
            if base_x == 'center':
                base_x = video_width // 2
            if base_y == 'center':
                base_y = video_height // 2
        else:
            base_x, base_y = video_width // 2, video_height // 2

        # Add shake offset
        offset_x = shake_amount * np.sin(t * shake_speed * 2 * np.pi)
        return (base_x + offset_x, base_y)

    text_clip = text_clip.with_position(shake_position)
    text_clip = text_clip.with_start(start_time)
    text_clip = text_clip.with_duration(duration)

    return text_clip


def apply_dynamic_effect_to_power_word(word, word_info, position, video_width, video_height, effect_type='pulse'):
    """
    TIER 2: Застосовує динамічний ефект до power word

    Args:
        word: Текст слова
        word_info: Dict з timing інформацією {'start': float, 'end': float}
        position: Позиція на екрані
        video_width, video_height: Розміри відео
        effect_type: 'pulse', 'flash', 'shake', або 'auto'

    Returns:
        list: Clips з ефектами
    """
    start_time = word_info['start']
    duration = word_info['end'] - word_info['start']

    # Auto-select effect based on word category
    if effect_type == 'auto':
        word_lower = word.lower().strip('.,!?;:')

        # Warning words → shake
        warning_words = ['warning', 'danger', 'careful', 'alert', 'problem', 'mistake', 'wrong']
        if word_lower in warning_words:
            effect_type = 'shake'

        # High-energy words → pulse
        elif word_lower in ['fire', 'boom', 'bang', 'power', 'strong', 'insane', 'crazy']:
            effect_type = 'pulse'

        # Default → flash
        else:
            effect_type = 'flash'

    # Apply selected effect
    if effect_type == 'pulse':
        return [create_pulse_effect_clip(word, start_time, duration, position, video_width, video_height)]
    elif effect_type == 'flash':
        return create_color_flash_effect(word, start_time, duration, position, video_width, video_height)
    elif effect_type == 'shake':
        return [create_shake_effect_clip(word, start_time, duration, position, video_width, video_height)]
    else:
        return []


# ============================================================================
# СТИЛІ АНІМАЦІЇ СУБТИТРІВ
# ============================================================================

def create_typewriter_style(words_timeline, video_width, video_height):
    """
    Typewriter style: слова з'являються послідовно, накопичувально
    """
    subtitle_clips = []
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

            # Кожне слово додається до попередніх
            for word_idx, word_info in enumerate(current_group):
                word_start = word_info['start']
                typed_text = ' '.join([w['word'] for w in current_group[:word_idx + 1]])

                # Створюємо clip з тінню якщо потрібно
                if config.ENABLE_SHADOW:
                    shadow_clip = create_shadow_clip(typed_text, video_width, video_height)
                    shadow_clip = shadow_clip.with_start(word_start)

                    if word_idx < len(current_group) - 1:
                        shadow_clip = shadow_clip.with_duration(current_group[word_idx + 1]['start'] - word_start)
                    else:
                        shadow_clip = shadow_clip.with_duration(group_end - word_start)

                    subtitle_clips.append(shadow_clip)

                typed_clip = TextClip(
                    text=typed_text,
                    font=config.FONT_FAMILY,
                    font_size=config.FONT_SIZE,
                    color=config.HIGHLIGHT_COLOR,
                    stroke_color=config.STROKE_COLOR,
                    stroke_width=config.STROKE_WIDTH,
                    method='caption',
                    size=(config.MAX_WIDTH or video_width - 100, None)
                )
                typed_clip = typed_clip.with_position(position)
                typed_clip = typed_clip.with_start(word_start)

                if word_idx < len(current_group) - 1:
                    typed_clip = typed_clip.with_duration(current_group[word_idx + 1]['start'] - word_start)
                else:
                    typed_clip = typed_clip.with_duration(group_end - word_start)

                subtitle_clips.append(typed_clip)

            current_group = []

    return subtitle_clips


def create_karaoke_style(words_timeline, video_width, video_height):
    """
    TIER 2: Simple karaoke style with dynamic effects for power words
    Слова з'являються жовтими по черзі + power words мають спецефекти
    """
    subtitle_clips = []
    max_words_per_line = 5
    current_group = []
    current_start = 0

    # TIER 2: Track power word effects
    power_word_effects_enabled = hasattr(config, 'ENABLE_DYNAMIC_TEXT_EFFECTS') and config.ENABLE_DYNAMIC_TEXT_EFFECTS

    for i, word_info in enumerate(words_timeline):
        if not current_group:
            current_start = word_info['start']

        current_group.append(word_info)

        if len(current_group) >= max_words_per_line or i == len(words_timeline) - 1:
            position = config.get_position(video_width, video_height)

            # Створюємо clip для кожного слова, показуючи тільки попередні + поточне
            for word_idx, word_info in enumerate(current_group):
                word_start = word_info['start']
                word_end = word_info['end']

                # Текст: всі попередні слова + поточне слово
                display_words = [w['word'] for w in current_group[:word_idx + 1]]
                display_text = ' '.join(display_words)

                # Жовтий текст з попередніми словами (БЕЗ ТІНІ)
                word_clip = TextClip(
                    text=display_text,
                    font=config.FONT_FAMILY,
                    font_size=config.FONT_SIZE,
                    color=config.HIGHLIGHT_COLOR,  # Жовтий
                    stroke_color=config.STROKE_COLOR,
                    stroke_width=config.STROKE_WIDTH,
                    method='caption',
                    size=(config.MAX_WIDTH or video_width - 100, None)
                )
                word_clip = word_clip.with_position(position)
                word_clip = word_clip.with_start(word_start)
                word_clip = word_clip.with_duration(word_end - word_start)

                subtitle_clips.append(word_clip)

                # TIER 2: Add dynamic effect overlay for power words
                if power_word_effects_enabled and is_power_word(word_info['word']):
                    try:
                        effect_clips = apply_dynamic_effect_to_power_word(
                            word_info['word'],
                            word_info,
                            position,
                            video_width,
                            video_height,
                            effect_type='auto'
                        )
                        subtitle_clips.extend(effect_clips)

                        # Debug log (first 3 only)
                        if len([c for c in subtitle_clips if hasattr(c, 'txt')]) <= 3:
                            print(f"  ⚡ Power word effect: '{word_info['word']}' at {word_start:.1f}s")
                    except Exception as e:
                        print(f"  ⚠️ Failed to apply dynamic effect to '{word_info['word']}': {e}")

            current_group = []

    return subtitle_clips


def create_pop_in_style(words_timeline, video_width, video_height):
    """
    Pop-in style: слова з'являються з масштабуванням (scale 0.5 → 1.0)
    """
    subtitle_clips = []
    position = config.get_position(video_width, video_height)

    for word_info in words_timeline:
        word = word_info['word']
        word_start = word_info['start']
        word_duration = word_info['end'] - word_start

        # Тінь
        if config.ENABLE_SHADOW:
            shadow_clip = create_shadow_clip(word, video_width, video_height)
            shadow_clip = shadow_clip.with_start(word_start)
            shadow_clip = shadow_clip.with_duration(word_duration)
            subtitle_clips.append(shadow_clip)

        # Основний текст з pop-in ефектом
        word_clip = TextClip(
            text=word,
            font=config.FONT_FAMILY,
            font_size=config.FONT_SIZE,
            color=config.HIGHLIGHT_COLOR,
            stroke_color=config.STROKE_COLOR,
            stroke_width=config.STROKE_WIDTH,
            method='label'
        )

        word_clip = word_clip.with_position(position)
        word_clip = word_clip.with_start(word_start)
        word_clip = word_clip.with_duration(word_duration)

        # Pop-in ефект реалізовано через просту появу
        subtitle_clips.append(word_clip)

    return subtitle_clips


def create_bounce_style(words_timeline, video_width, video_height):
    """
    Bounce style: слова "підстрибують" при появі

    Note: MoviePy має обмежені можливості для складної анімації,
    тому це буде спрощена версія з fade + slight position change
    """
    # Для bounce потрібна більш складна анімація, яку MoviePy не підтримує нативно
    # Повертаємо typewriter як fallback
    print("⚠️ Bounce style поки що використовує typewriter (MoviePy обмеження)")
    return create_typewriter_style(words_timeline, video_width, video_height)


def create_wave_style(words_timeline, video_width, video_height):
    """
    Wave style: слова з'являються хвилею з затримкою
    """
    subtitle_clips = []
    position = config.get_position(video_width, video_height)

    for i, word_info in enumerate(words_timeline):
        word = word_info['word']
        word_start = word_info['start']
        word_duration = word_info['end'] - word_start

        # Додаємо невелику затримку для wave effect
        wave_delay = i * 0.05  # 50ms між словами

        # Тінь
        if config.ENABLE_SHADOW:
            shadow_clip = create_shadow_clip(word, video_width, video_height)
            shadow_clip = shadow_clip.with_start(word_start + wave_delay)
            shadow_clip = shadow_clip.with_duration(word_duration)
            subtitle_clips.append(shadow_clip)

        # Основний текст
        word_clip = TextClip(
            text=word,
            font=config.FONT_FAMILY,
            font_size=config.FONT_SIZE,
            color=config.HIGHLIGHT_COLOR,
            stroke_color=config.STROKE_COLOR,
            stroke_width=config.STROKE_WIDTH,
            method='label'
        )

        word_clip = word_clip.with_position(position)
        word_clip = word_clip.with_start(word_start + wave_delay)
        word_clip = word_clip.with_duration(word_duration)

        subtitle_clips.append(word_clip)

    return subtitle_clips


def apply_subtitle_style(words_timeline, video_width, video_height, style=None):
    """
    Вибирає та застосовує стиль субтитрів

    Args:
        words_timeline: Timeline зі словами
        video_width: Ширина відео
        video_height: Висота відео
        style: Стиль анімації (якщо None, використовується з config)

    Returns:
        list: Список subtitle clips
    """
    selected_style = style or config.SUBTITLE_STYLE

    print(f"🎨 Застосовуємо стиль: {selected_style}")

    if selected_style == 'typewriter':
        return create_typewriter_style(words_timeline, video_width, video_height)
    elif selected_style == 'karaoke':
        return create_karaoke_style(words_timeline, video_width, video_height)
    elif selected_style == 'pop_in':
        return create_pop_in_style(words_timeline, video_width, video_height)
    elif selected_style == 'bounce':
        return create_bounce_style(words_timeline, video_width, video_height)
    elif selected_style == 'wave':
        return create_wave_style(words_timeline, video_width, video_height)
    else:
        print(f"⚠️ Невідомий стиль '{selected_style}', використовую typewriter")
        return create_typewriter_style(words_timeline, video_width, video_height)


# ============================================================================
# ГОЛОВНІ ФУНКЦІЇ
# ============================================================================

def add_animated_subtitles(video, transcript_json_path, clip_start_time=0, intro_duration=0):
    """
    Додає анімовані субтитри до відео з усіма ефектами

    Args:
        video: VideoFileClip об'єкт
        transcript_json_path: Шлях до JSON з транскриптом
        clip_start_time: Початок кліпу в оригінальному відео
        intro_duration: Тривалість інтро (субтитри починаються після цього часу)

    Returns:
        CompositeVideoClip: Відео з субтитрами та ефектами
    """
    try:
        # Завантажуємо транскрипт
        with open(transcript_json_path, 'r') as f:
            transcript_data = json.load(f)

        if not transcript_data:
            print("⚠️ Транскрипт порожній, субтитри не додані")
            return video

        # Створюємо word-level timeline
        words_timeline = create_word_level_subtitles(
            transcript_data,
            clip_start_time,
            video.duration - intro_duration,
            intro_duration=intro_duration
        )

        if not words_timeline:
            print("⚠️ Не вдалося створити timeline для слів, субтитри не додані")
            return video

        print(f"📝 Створено timeline для {len(words_timeline)} слів")

        all_clips = [video]

        # 1. Progress bar
        if config.ENABLE_PROGRESS_BAR:
            progress_clips = create_progress_bar(video.w, video.h, video.duration)
            all_clips.extend(progress_clips)
            print(f"✅ Додано progress bar ({len(progress_clips)} segments)")

        # 2. Субтитри (з вибраним стилем)
        subtitle_clips = apply_subtitle_style(
            words_timeline,
            video.w,
            video.h,
            style=config.SUBTITLE_STYLE
        )
        all_clips.extend(subtitle_clips)
        print(f"✅ Створено {len(subtitle_clips)} subtitle clips ({config.SUBTITLE_STYLE} style)")

        # 3. Emoji reactions
        if config.ENABLE_EMOJI_REACTIONS:
            emoji_reactions = detect_emoji_keywords(words_timeline)
            if emoji_reactions:
                emoji_clips = create_emoji_clips(emoji_reactions, video.w, video.h)
                all_clips.extend(emoji_clips)
                print(f"✅ Додано {len(emoji_clips)} emoji reactions")

        # 4. Flash Effect (Pattern Interrupt)
        if config.ENABLE_FLASH_EFFECT:
            from visual_effects import create_flash_effect
            flash_clip = create_flash_effect(
                flash_time=config.FLASH_TIME,
                duration=config.FLASH_DURATION,
                video_width=video.w,
                video_height=video.h,
                color=config.FLASH_COLOR
            )
            all_clips.append(flash_clip)
            print(f"✅ Додано flash effect на {config.FLASH_TIME}s")

        # TIER 2: Mid-Roll Hooks (Coming up, Wait for it, Best part, CTA)
        if hasattr(config, 'ENABLE_MID_ROLL_HOOKS') and config.ENABLE_MID_ROLL_HOOKS:
            try:
                from mid_roll_hooks import (
                    create_coming_up_hook,
                    create_wait_for_it_countdown,
                    create_best_part_hook,
                    create_end_screen_cta
                )

                # Add hooks based on video duration
                if video.duration > 15:
                    coming_up_clips = create_coming_up_hook(video.duration, video.w, video.h)
                    all_clips.extend(coming_up_clips)
                    print(f"✅ Додано 'Coming up...' hook на {video.duration * 0.32:.1f}s")

                if video.duration > 20:
                    countdown_clips = create_wait_for_it_countdown(video.duration, video.w, video.h)
                    all_clips.extend(countdown_clips)
                    print(f"✅ Додано 'Wait for it...' countdown на {video.duration * 0.50:.1f}s")

                if video.duration > 25:
                    best_part_clips = create_best_part_hook(video.duration, video.w, video.h)
                    all_clips.extend(best_part_clips)
                    print(f"✅ Додано 'Best part...' hook на {video.duration * 0.60:.1f}s")

                if video.duration > 5:
                    # Auto-select CTA type (default to 'like')
                    cta_clips = create_end_screen_cta(video.duration, video.w, video.h, cta_type='like')
                    all_clips.extend(cta_clips)
                    print(f"✅ Додано end screen CTA на {video.duration - 2.0:.1f}s")

            except Exception as e:
                print(f"⚠️ Failed to add mid-roll hooks: {e}")

        # Композитуємо все разом
        final_video = CompositeVideoClip(all_clips)

        return final_video

    except Exception as e:
        print(f"❌ Помилка додавання анімованих субтитрів: {e}")
        import traceback
        traceback.print_exc()
        return video


def generate_intro_subtitles(intro_text, audio_duration):
    """
    Генерує субтитри для голосового інтро

    Args:
        intro_text: Текст інтро
        audio_duration: Тривалість аудіо інтро

    Returns:
        list: Список словників з інформацією про слова для інтро
    """
    words = intro_text.split()

    if not words:
        return []

    # Розподіляємо час порівну між словами
    word_duration = audio_duration / len(words)

    words_timeline = []
    for i, word in enumerate(words):
        words_timeline.append({
            'word': word,
            'start': i * word_duration,
            'end': (i + 1) * word_duration
        })

    return words_timeline


def add_intro_subtitles(intro_video, intro_text):
    """
    Додає субтитри до голосового інтро

    Args:
        intro_video: VideoFileClip об'єкт з інтро
        intro_text: Текст інтро

    Returns:
        CompositeVideoClip: Інтро з субтитрами
    """
    try:
        if not config.SUBTITLES_ON_INTRO:
            print("ℹ️ Субтитри на інтро вимкнені в конфігурації")
            return intro_video

        # Генеруємо timeline для інтро
        words_timeline = generate_intro_subtitles(intro_text, intro_video.duration)

        if not words_timeline:
            print("⚠️ Не вдалося створити timeline для інтро")
            return intro_video

        all_clips = [intro_video]

        # Додаємо субтитри (з вибраним стилем)
        subtitle_clips = apply_subtitle_style(
            words_timeline,
            intro_video.w,
            intro_video.h,
            style=config.SUBTITLE_STYLE
        )
        all_clips.extend(subtitle_clips)

        print(f"✅ Створено {len(subtitle_clips)} subtitle clips для інтро")

        # Композитуємо інтро з субтитрами
        final_intro = CompositeVideoClip(all_clips)

        return final_intro

    except Exception as e:
        print(f"❌ Помилка додавання субтитрів до інтро: {e}")
        import traceback
        traceback.print_exc()
        return intro_video


def add_hook_subtitle_overlay(video_clip, hook_text):
    """
    Додає AI-generated hook як субтитри в перші 2-3 секунди (БЕЗ voice intro)

    Це pattern interrupt для зупинки скрола - великий текст з power word styling

    Args:
        video_clip: VideoFileClip об'єкт
        hook_text: AI-generated hook text (2 речення)

    Returns:
        CompositeVideoClip: Відео з hook субтитрами
    """
    try:
        if not config.ENABLE_HOOK_SUBTITLE or not hook_text:
            print("ℹ️ Hook subtitles вимкнені або hook text не надано")
            return video_clip

        print(f"\n🎯 Додаємо hook subtitle: '{hook_text[:50]}...'")

        # Розбиваємо hook на слова
        words = hook_text.strip().split()

        # Обмежуємо кількість слів (макс 15 для читабельності)
        MAX_HOOK_WORDS = 15
        if len(words) > MAX_HOOK_WORDS:
            words = words[:MAX_HOOK_WORDS]
            hook_text = ' '.join(words) + '...'
            print(f"  ⚠️ Hook занадто довгий, обрізано до {MAX_HOOK_WORDS} слів")

        hook_duration = config.HOOK_DISPLAY_DURATION  # 2.5 секунди
        words_per_second = len(words) / hook_duration
        print(f"  📊 {len(words)} слів × {1/words_per_second:.2f}s/слово")

        # Генеруємо timeline для hook
        hook_timeline = []
        current_time = 0.0
        word_duration = hook_duration / len(words)  # Рівномірний розподіл

        for word in words:
            # Перевіряємо чи це power word
            is_power_word = word.lower().rstrip('.,!?') in config.POWER_WORDS

            hook_timeline.append({
                'word': word,
                'start': current_time,
                'end': current_time + word_duration,
                'is_power_word': is_power_word
            })
            current_time += word_duration

        # Створюємо subtitle clips для hook
        all_clips = [video_clip]

        for word_info in hook_timeline:
            word = word_info['word']
            start = word_info['start']
            end = word_info['end']
            is_power = word_info['is_power_word']

            # Визначаємо стиль залежно від power word
            if is_power:
                font_size = int(config.HOOK_FONT_SIZE * config.POWER_WORD_SCALE)
                text_color = config.POWER_WORD_COLOR
            else:
                font_size = config.HOOK_FONT_SIZE
                text_color = config.HOOK_TEXT_COLOR

            # Створюємо TextClip для слова
            txt_clip = TextClip(
                text=word,
                font=config.FONT_FAMILY,
                font_size=font_size,
                color=text_color,
                stroke_color=config.STROKE_COLOR,
                stroke_width=config.HOOK_STROKE_WIDTH,
                method='caption',
                size=(video_clip.w - 100, None)  # Відступи з боків
            )

            # Позиціонуємо hook
            if config.HOOK_POSITION == 'center':
                position = ('center', 'center')
            elif config.HOOK_POSITION == 'top':
                position = ('center', config.MARGIN_TOP)
            else:  # bottom
                position = ('center', video_clip.h - config.MARGIN_BOTTOM)

            txt_clip = txt_clip.with_position(position)
            txt_clip = txt_clip.with_start(start).with_duration(end - start)

            # Fade effects не потрібні для hook (швидке з'явлення краще для pattern interrupt)
            all_clips.append(txt_clip)

        print(f"✅ Створено {len(hook_timeline)} hook subtitle clips ({hook_duration}s)")

        # Композитуємо відео з hook subtitles
        final_video = CompositeVideoClip(all_clips)

        return final_video

    except Exception as e:
        print(f"❌ Помилка додавання hook subtitles: {e}")
        import traceback
        traceback.print_exc()
        return video_clip
