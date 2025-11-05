"""
TIER 2: Mid-Roll Hooks System
Система для утримання уваги глядача через проміжні hooks

Функціонал:
- 30-40% mark: "Coming up..." teaser
- 50% mark: "Wait for it..." countdown
- 60% mark: "The best part is next..."
- End screen: CTA overlay (Like/Follow/Part 2)
"""

from moviepy import TextClip, CompositeVideoClip, ColorClip
import subtitles_config as config


# ============================================================================
# MID-ROLL HOOK GENERATORS
# ============================================================================

def create_coming_up_hook(video_duration, video_width, video_height):
    """
    TIER 2: "Coming up..." hook at 30-40% mark

    Args:
        video_duration: Тривалість відео
        video_width, video_height: Розміри відео

    Returns:
        list: TextClip hooks
    """
    # Show at 30-35% mark (mid-way through first half)
    show_time = video_duration * 0.32
    hook_duration = 1.5  # Show for 1.5 seconds

    # Semi-transparent background (full width bar)
    bar_height = 120
    bar_y = int(video_height * 0.15)

    bg = ColorClip(
        size=(video_width, bar_height),
        color=(0, 0, 0),  # Black
        duration=hook_duration
    )
    bg = bg.with_opacity(0.7)
    bg = bg.with_position((0, bar_y))  # Left-aligned, top area
    bg = bg.with_start(show_time)

    # Text: "Coming up..." (centered horizontally and vertically)
    text = TextClip(
        text="Coming up...",
        font=config.FONT_FAMILY,
        font_size=int(config.FONT_SIZE * 0.9),
        color='yellow',
        stroke_color='black',
        stroke_width=2,
        method='label'
    )

    # Calculate vertical center
    text_height_estimate = 40  # Font size 45 (0.9 * 50)
    text_y = bar_y + (bar_height // 2) - (text_height_estimate // 2)

    text = text.with_position(('center', text_y))
    text = text.with_start(show_time)
    text = text.with_duration(hook_duration)

    return [bg, text]


def create_wait_for_it_countdown(video_duration, video_width, video_height):
    """
    TIER 2: "Wait for it..." countdown at 50% mark

    Args:
        video_duration: Тривалість відео
        video_width, video_height: Розміри відео

    Returns:
        list: Countdown clips (3-2-1)
    """
    # Show at 50% mark (halfway point)
    show_time = video_duration * 0.50

    clips = []

    # No background - countdown numbers on transparent background

    # "Wait for it..." text
    wait_text = TextClip(
        text="Wait for it...",
        font=config.FONT_FAMILY,
        font_size=int(config.FONT_SIZE * 0.8),
        color='white',
        stroke_color='black',
        stroke_width=2,
        method='label'
    )
    wait_text = wait_text.with_position(('center', video_height * 0.35))
    wait_text = wait_text.with_start(show_time)
    wait_text = wait_text.with_duration(0.8)
    clips.append(wait_text)

    # Countdown: 3, 2, 1
    countdown_numbers = ['3', '2', '1']
    for i, number in enumerate(countdown_numbers):
        number_time = show_time + 0.5 + (i * 0.3)  # 0.3s per number

        number_clip = TextClip(
            text=number,
            font=config.FONT_FAMILY,
            font_size=int(config.FONT_SIZE * 2.5),  # Large countdown
            color='yellow',
            stroke_color='black',
            stroke_width=4,
            method='label'
        )
        number_clip = number_clip.with_position(('center', 'center'))
        number_clip = number_clip.with_start(number_time)
        number_clip = number_clip.with_duration(0.3)

        # Scale animation: start big, shrink
        def scale_anim(t, initial_scale=1.5):
            if t > 0.25:
                return 1.0
            return initial_scale - (t / 0.25) * (initial_scale - 1.0)

        number_clip = number_clip.resized(scale_anim)
        clips.append(number_clip)

    return clips


def create_best_part_hook(video_duration, video_width, video_height):
    """
    TIER 2: "The best part is next..." hook at 60% mark

    Args:
        video_duration: Тривалість відео
        video_width, video_height: Розміри відео

    Returns:
        list: Hook clips
    """
    # Show at 60% mark
    show_time = video_duration * 0.60
    hook_duration = 1.2

    # Background (full width bar)
    bar_height = 100
    bar_y = int(video_height * 0.20)

    bg = ColorClip(
        size=(video_width, bar_height),
        color=(255, 140, 0),  # Orange
        duration=hook_duration
    )
    bg = bg.with_opacity(0.85)
    bg = bg.with_position((0, bar_y))  # Left-aligned, 20% from top
    bg = bg.with_start(show_time)

    # Text (centered horizontally and vertically within the orange bar)
    text = TextClip(
        text="The best part is next!",
        font=config.FONT_FAMILY,
        font_size=int(config.FONT_SIZE * 0.85),
        color='white',
        stroke_color='black',
        stroke_width=2,
        method='label'
    )

    # Calculate vertical center: bar_y + (bar_height / 2) - (text_height / 2)
    # Approximating text height as ~35px for font size 42 (0.85 * 50)
    text_height_estimate = 35
    text_y = bar_y + (bar_height // 2) - (text_height_estimate // 2)

    text = text.with_position(('center', text_y))
    text = text.with_start(show_time)
    text = text.with_duration(hook_duration)

    return [bg, text]


def create_end_screen_cta(video_duration, video_width, video_height, cta_type='like'):
    """
    TIER 2: End screen CTA overlay

    Args:
        video_duration: Тривалість відео
        video_width, video_height: Розміри відео
        cta_type: 'like', 'follow', 'part2', або 'subscribe'

    Returns:
        list: CTA clips
    """
    # Show for last 2 seconds
    show_time = max(0, video_duration - 2.0)
    cta_duration = 2.0

    # CTA text based on type (emoji removed to avoid font issues)
    cta_messages = {
        'like': "Like if you want Part 2!",
        'follow': "Follow for more!",
        'part2': "Part 2 coming soon!",
        'subscribe': "Subscribe for more!"
    }
    cta_text = cta_messages.get(cta_type, cta_messages['like'])

    # Background (full width bar at bottom)
    bg = ColorClip(
        size=(video_width, 150),
        color=(0, 0, 0),
        duration=cta_duration
    )
    bg = bg.with_opacity(0.75)
    bg = bg.with_position((0, video_height - 150))  # Left-aligned, bottom area
    bg = bg.with_start(show_time)

    # CTA text (centered horizontally and vertically)
    text = TextClip(
        text=cta_text,
        font=config.FONT_FAMILY,
        font_size=int(config.FONT_SIZE * 1.1),
        color='yellow',
        stroke_color='black',
        stroke_width=3,
        method='label'
    )
    text = text.with_position(('center', video_height - 85))  # Centered horizontally, middle of bar
    text = text.with_start(show_time)
    text = text.with_duration(cta_duration)

    # Pulse animation for CTA
    def cta_pulse(t):
        """Gentle pulse animation"""
        import math
        return 1.0 + 0.1 * math.sin(t * 3 * math.pi)

    text = text.resized(cta_pulse)

    return [bg, text]


# ============================================================================
# MAIN FUNCTION: ADD ALL MID-ROLL HOOKS
# ============================================================================

def add_mid_roll_hooks(video_clip, video_duration=None, cta_type='like'):
    """
    TIER 2: Додає всі mid-roll hooks до відео

    Args:
        video_clip: VideoClip з основним відео
        video_duration: Тривалість відео (автоматично визначається якщо None)
        cta_type: Тип CTA для end screen

    Returns:
        CompositeVideoClip: Відео з hooks
    """
    if video_duration is None:
        video_duration = video_clip.duration

    video_width = video_clip.w
    video_height = video_clip.h

    # Collect all hook clips
    all_clips = [video_clip]

    print("\n🎣 Adding mid-roll hooks...")

    # 1. "Coming up..." at 30-40%
    if video_duration > 15:  # Only for videos longer than 15s
        coming_up = create_coming_up_hook(video_duration, video_width, video_height)
        all_clips.extend(coming_up)
        print(f"  ✅ 'Coming up...' hook at {video_duration * 0.32:.1f}s (32%)")

    # 2. "Wait for it..." countdown at 50%
    if video_duration > 20:  # Only for videos longer than 20s
        countdown = create_wait_for_it_countdown(video_duration, video_width, video_height)
        all_clips.extend(countdown)
        print(f"  ✅ 'Wait for it...' countdown at {video_duration * 0.50:.1f}s (50%)")

    # 3. "The best part is next..." at 60%
    if video_duration > 25:  # Only for videos longer than 25s
        best_part = create_best_part_hook(video_duration, video_width, video_height)
        all_clips.extend(best_part)
        print(f"  ✅ 'Best part...' hook at {video_duration * 0.60:.1f}s (60%)")

    # 4. End screen CTA
    if video_duration > 5:  # Always add for videos > 5s
        end_cta = create_end_screen_cta(video_duration, video_width, video_height, cta_type)
        all_clips.extend(end_cta)
        print(f"  ✅ End screen CTA: '{cta_type}' at {video_duration - 2.0:.1f}s")

    # Composite all clips
    final_video = CompositeVideoClip(all_clips)

    return final_video


# ============================================================================
# HELPER: DETERMINE CTA TYPE BASED ON CONTENT
# ============================================================================

def auto_select_cta_type(has_cliffhanger=False, is_series=False):
    """
    Автоматично вибирає тип CTA на основі контенту

    Args:
        has_cliffhanger: Чи є cliffhanger в кінці
        is_series: Чи це частина серії

    Returns:
        str: CTA type ('like', 'follow', 'part2', 'subscribe')
    """
    if has_cliffhanger or is_series:
        return 'part2'  # "Part 2 coming soon!"
    else:
        return 'like'  # "Like if you want Part 2!"


if __name__ == "__main__":
    print("🎣 Mid-Roll Hooks System - TIER 2")
    print("=" * 70)
    print("\nThis module provides mid-roll retention hooks:")
    print("  1. 'Coming up...' teaser at 30-40%")
    print("  2. 'Wait for it...' countdown at 50%")
    print("  3. 'The best part is next...' at 60%")
    print("  4. End screen CTA (Like/Follow/Part 2)")
    print("\nUsage:")
    print("  from mid_roll_hooks import add_mid_roll_hooks")
    print("  final_video = add_mid_roll_hooks(video_clip, cta_type='like')")
