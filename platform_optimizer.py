"""
TIER 2: Platform Duration Optimizer
Оптимізує тривалість кліпів для різних соціальних платформ

Функціонал:
- Platform-specific duration limits (TikTok 7-15s, YouTube Shorts 30-60s, etc.)
- Multi-part clip splitting for TikTok
- Intelligent trimming to optimal length
- Multi-platform export support
"""

from typing import Dict, List, Tuple, Optional
import subtitles_config as config


# ============================================================================
# PLATFORM DURATION RULES
# ============================================================================

def get_platform_duration_limits(platform: str) -> Tuple[int, int]:
    """
    Отримує мін/макс тривалість для платформи

    Args:
        platform: Назва платформи ('tiktok', 'youtube_shorts', 'instagram', 'facebook', 'all')

    Returns:
        tuple: (min_duration, max_duration) в секундах
    """
    platform = platform.lower()

    if platform in config.PLATFORM_DURATION_RULES:
        return config.PLATFORM_DURATION_RULES[platform]
    else:
        # Default to 'all' platform rules
        return config.PLATFORM_DURATION_RULES['all']


def validate_clip_duration_for_platform(
    clip_duration: float,
    platform: str,
    verbose: bool = True
) -> Dict:
    """
    Перевіряє чи відповідає тривалість кліпу правилам платформи

    Args:
        clip_duration: Тривалість кліпу (секунди)
        platform: Цільова платформа
        verbose: Чи виводити деталі

    Returns:
        Dict: {'valid': bool, 'reason': str, 'recommendation': str}
    """
    min_dur, max_dur = get_platform_duration_limits(platform)

    if clip_duration < min_dur:
        return {
            'valid': False,
            'reason': f"Too short for {platform} ({clip_duration:.1f}s < {min_dur}s min)",
            'recommendation': f"Extend clip to at least {min_dur}s or choose different platform"
        }
    elif clip_duration > max_dur:
        # For TikTok, long clips can be split into parts
        if platform == 'tiktok':
            parts_needed = int(clip_duration / max_dur) + 1
            return {
                'valid': False,
                'reason': f"Too long for {platform} ({clip_duration:.1f}s > {max_dur}s max)",
                'recommendation': f"Split into {parts_needed} parts of ~{clip_duration/parts_needed:.1f}s each"
            }
        else:
            return {
                'valid': False,
                'reason': f"Too long for {platform} ({clip_duration:.1f}s > {max_dur}s max)",
                'recommendation': f"Trim to {max_dur}s (focus on viral center)"
            }
    else:
        return {
            'valid': True,
            'reason': f"Perfect for {platform} ({min_dur}s-{max_dur}s range)",
            'recommendation': "No adjustments needed"
        }


# ============================================================================
# CLIP SPLITTING (for TikTok multi-part series)
# ============================================================================

def split_clip_into_parts(
    clip_start: float,
    clip_end: float,
    platform: str = 'tiktok',
    viral_center: Optional[float] = None
) -> List[Dict]:
    """
    TIER 2: Розбиває довгий кліп на кілька частин для платформи

    Args:
        clip_start: Початок кліпу (секунди)
        clip_end: Кінець кліпу (секунди)
        platform: Цільова платформа (default: 'tiktok')
        viral_center: Найбільш вірусний момент (опціонально)

    Returns:
        list: Частини кліпу [{'part': int, 'start': float, 'end': float, 'duration': float}, ...]
    """
    _, max_duration = get_platform_duration_limits(platform)
    clip_duration = clip_end - clip_start

    if clip_duration <= max_duration:
        # No splitting needed
        return [{
            'part': 1,
            'start': clip_start,
            'end': clip_end,
            'duration': clip_duration,
            'title_suffix': ''
        }]

    # Calculate number of parts needed
    parts_needed = int(clip_duration / max_duration) + 1

    # If viral_center is provided, try to keep it in the first part
    if viral_center and viral_center >= clip_start and viral_center <= clip_end:
        # Ensure Part 1 contains viral_center
        part1_end = min(clip_start + max_duration, clip_end)

        if viral_center > part1_end:
            # Adjust to include viral center in Part 1
            part1_end = min(viral_center + (max_duration / 2), clip_end)

        parts = [{
            'part': 1,
            'start': clip_start,
            'end': part1_end,
            'duration': part1_end - clip_start,
            'title_suffix': ' - Part 1'
        }]

        # Continue splitting from part1_end
        current_start = part1_end
        part_num = 2

        while current_start < clip_end:
            current_end = min(current_start + max_duration, clip_end)
            parts.append({
                'part': part_num,
                'start': current_start,
                'end': current_end,
                'duration': current_end - current_start,
                'title_suffix': f' - Part {part_num}'
            })
            current_start = current_end
            part_num += 1

        return parts

    else:
        # Equal split (no viral center provided)
        part_duration = clip_duration / parts_needed
        parts = []

        for i in range(parts_needed):
            part_start = clip_start + (i * part_duration)
            part_end = min(part_start + part_duration, clip_end)

            parts.append({
                'part': i + 1,
                'start': part_start,
                'end': part_end,
                'duration': part_end - part_start,
                'title_suffix': f' - Part {i + 1}' if parts_needed > 1 else ''
            })

        return parts


# ============================================================================
# INTELLIGENT TRIMMING
# ============================================================================

def trim_clip_to_optimal_length(
    clip_start: float,
    clip_end: float,
    platform: str,
    viral_center: Optional[float] = None
) -> Tuple[float, float]:
    """
    TIER 2: Обрізає кліп до оптимальної довжини для платформи

    Args:
        clip_start: Початок кліпу (секунди)
        clip_end: Кінець кліпу (секунди)
        platform: Цільова платформа
        viral_center: Найбільш вірусний момент (центр для обрізки)

    Returns:
        tuple: (new_start, new_end) trimmed timestamps
    """
    _, max_duration = get_platform_duration_limits(platform)
    clip_duration = clip_end - clip_start

    if clip_duration <= max_duration:
        # No trimming needed
        return (clip_start, clip_end)

    # Calculate trim amount
    trim_needed = clip_duration - max_duration

    # If viral_center provided, trim around it
    if viral_center and viral_center >= clip_start and viral_center <= clip_end:
        # Try to center around viral moment
        new_start = viral_center - (max_duration / 2)
        new_end = viral_center + (max_duration / 2)

        # Adjust if out of bounds
        if new_start < clip_start:
            new_start = clip_start
            new_end = clip_start + max_duration
        elif new_end > clip_end:
            new_end = clip_end
            new_start = clip_end - max_duration

        return (new_start, new_end)

    else:
        # No viral center - trim equally from both ends
        trim_start = trim_needed / 2
        trim_end = trim_needed / 2

        new_start = clip_start + trim_start
        new_end = clip_end - trim_end

        return (new_start, new_end)


# ============================================================================
# MULTI-PLATFORM EXPORT
# ============================================================================

def generate_multi_platform_export_plan(
    clip_start: float,
    clip_end: float,
    viral_center: Optional[float] = None
) -> Dict[str, List[Dict]]:
    """
    TIER 2: Генерує план експорту для всіх платформ одночасно

    Args:
        clip_start: Початок кліпу
        clip_end: Кінець кліпу
        viral_center: Вірусний центр

    Returns:
        Dict: {platform: [clip parts], ...}
    """
    export_plan = {}

    platforms = ['tiktok', 'youtube_shorts', 'instagram', 'facebook']

    for platform in platforms:
        min_dur, max_dur = get_platform_duration_limits(platform)
        clip_duration = clip_end - clip_start

        if clip_duration > max_dur:
            if platform == 'tiktok':
                # Split into parts for TikTok
                parts = split_clip_into_parts(clip_start, clip_end, platform, viral_center)
                export_plan[platform] = parts
            else:
                # Trim for other platforms
                trimmed_start, trimmed_end = trim_clip_to_optimal_length(
                    clip_start, clip_end, platform, viral_center
                )
                export_plan[platform] = [{
                    'part': 1,
                    'start': trimmed_start,
                    'end': trimmed_end,
                    'duration': trimmed_end - trimmed_start,
                    'title_suffix': f' ({platform.capitalize()} optimized)'
                }]
        elif clip_duration < min_dur:
            # Too short - skip this platform
            export_plan[platform] = []
        else:
            # Perfect length - use as-is
            export_plan[platform] = [{
                'part': 1,
                'start': clip_start,
                'end': clip_end,
                'duration': clip_duration,
                'title_suffix': ''
            }]

    return export_plan


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_optimal_platform_for_duration(clip_duration: float) -> str:
    """
    Визначає найкращу платформу для заданої тривалості

    Args:
        clip_duration: Тривалість кліпу (секунди)

    Returns:
        str: Рекомендована платформа
    """
    if 7 <= clip_duration <= 15:
        return 'tiktok'  # Perfect for TikTok
    elif 15 <= clip_duration <= 30:
        return 'instagram'  # Instagram Reels sweet spot
    elif 30 <= clip_duration <= 60:
        return 'youtube_shorts'  # YouTube Shorts preferred
    elif clip_duration > 60:
        return 'youtube_shorts'  # Best for long content (will need trimming)
    else:
        return 'all'  # Too short, need universal approach


def print_platform_optimization_report(
    clip_start: float,
    clip_end: float,
    platform: str,
    viral_center: Optional[float] = None
):
    """
    Виводить звіт про оптимізацію для платформи

    Args:
        clip_start: Початок кліпу
        clip_end: Кінець кліпу
        platform: Цільова платформа
        viral_center: Вірусний центр (опціонально)
    """
    clip_duration = clip_end - clip_start

    print(f"\n📱 Platform Optimization Report: {platform.upper()}")
    print("=" * 70)

    # Validation
    validation = validate_clip_duration_for_platform(clip_duration, platform)
    print(f"  ✓ Clip Duration: {clip_duration:.1f}s")
    print(f"  ✓ Valid: {validation['valid']}")
    print(f"  ✓ Reason: {validation['reason']}")
    print(f"  💡 Recommendation: {validation['recommendation']}")

    # If splitting needed (TikTok)
    if not validation['valid'] and platform == 'tiktok' and 'Split' in validation['recommendation']:
        parts = split_clip_into_parts(clip_start, clip_end, platform, viral_center)
        print(f"\n  📋 Multi-Part Split Plan ({len(parts)} parts):")
        for part in parts:
            print(f"    Part {part['part']}: {part['start']:.1f}s - {part['end']:.1f}s ({part['duration']:.1f}s)")

    # If trimming needed
    elif not validation['valid'] and 'Trim' in validation['recommendation']:
        trimmed_start, trimmed_end = trim_clip_to_optimal_length(
            clip_start, clip_end, platform, viral_center
        )
        print(f"\n  ✂️ Trimming Plan:")
        print(f"    Original: {clip_start:.1f}s - {clip_end:.1f}s ({clip_duration:.1f}s)")
        print(f"    Trimmed:  {trimmed_start:.1f}s - {trimmed_end:.1f}s ({trimmed_end - trimmed_start:.1f}s)")
        print(f"    Removed:  {(clip_start - trimmed_start) + (clip_end - trimmed_end):.1f}s")

    print("=" * 70)


if __name__ == "__main__":
    print("📱 Platform Duration Optimizer - TIER 2")
    print("=" * 70)
    print("\nSupported Platforms:")
    for platform, (min_dur, max_dur) in config.PLATFORM_DURATION_RULES.items():
        print(f"  {platform:15} → {min_dur:2}s - {max_dur:2}s")

    print("\n" + "=" * 70)
    print("\nUsage:")
    print("  from platform_optimizer import split_clip_into_parts, trim_clip_to_optimal_length")
    print("  parts = split_clip_into_parts(clip_start, clip_end, 'tiktok', viral_center)")
    print("  trimmed = trim_clip_to_optimal_length(clip_start, clip_end, 'instagram')")
