"""
TIER 2: Pacing Analyzer Module
Аналізує темп відео для виявлення "boring" моментів та оптимізації engagement

Функціонал:
- Energy level detection (word variety + speech tempo + sentiment)
- Dead air detection (pauses > 2s)
- Speed ramping suggestions (1.0x → 1.3x for low energy, 0.9x for key moments)
- Zoom cut recommendations (every 5-7s)
- B-roll insertion suggestions (low energy sections)
"""

from typing import Dict, List, Tuple
import re


# ============================================================================
# ENERGY DETECTION
# ============================================================================

def calculate_word_variety_score(words: List[str]) -> float:
    """
    Розраховує різноманітність слів (unique words / total words)

    Args:
        words: Список слів

    Returns:
        float: Score 0.0-1.0 (higher = more variety)
    """
    if not words:
        return 0.0

    unique_words = len(set(w.lower() for w in words))
    total_words = len(words)

    variety_ratio = unique_words / total_words
    return min(variety_ratio, 1.0)


def calculate_speech_tempo(words_timeline: List[Dict]) -> float:
    """
    Розраховує темп мовлення (words per minute)

    Args:
        words_timeline: Timeline зі словами [{'word': str, 'start': float, 'end': float}, ...]

    Returns:
        float: Words per minute (WPM)
    """
    if not words_timeline or len(words_timeline) < 2:
        return 0.0

    # Total duration
    total_duration = words_timeline[-1]['end'] - words_timeline[0]['start']

    if total_duration <= 0:
        return 0.0

    # Words per minute
    wpm = (len(words_timeline) / total_duration) * 60

    return wpm


def detect_sentiment_intensity(words: List[str]) -> float:
    """
    Визначає інтенсивність емоцій в тексті

    Args:
        words: Список слів

    Returns:
        float: Intensity 0.0-1.0 (higher = more intense emotions)
    """
    # High-intensity words (positive and negative)
    intensity_words = {
        # Positive intense
        'amazing', 'incredible', 'awesome', 'fantastic', 'perfect', 'best',
        'love', 'crazy', 'insane', 'unbelievable', 'wow', 'omg',

        # Negative intense
        'terrible', 'horrible', 'worst', 'hate', 'disaster', 'awful',
        'shocking', 'scary', 'dangerous', 'warning', 'urgent',

        # Action intense
        'boom', 'bang', 'explosion', 'crash', 'smash', 'hit'
    }

    if not words:
        return 0.0

    intense_count = sum(1 for w in words if w.lower().strip('.,!?') in intensity_words)
    intensity_ratio = intense_count / len(words)

    # Normalize to 0-1
    return min(intensity_ratio * 10, 1.0)  # *10 because intense words are rare


def calculate_energy_level(
    words_timeline: List[Dict],
    window_size: int = 10
) -> List[Dict]:
    """
    TIER 2: Розраховує рівень енергії для кожного вікна слів

    Args:
        words_timeline: Timeline зі словами
        window_size: Розмір вікна (кількість слів для аналізу)

    Returns:
        list: Energy windows [{'start': float, 'end': float, 'energy': float (0-10)}, ...]
    """
    energy_windows = []

    for i in range(0, len(words_timeline), window_size):
        window = words_timeline[i:i + window_size]

        if not window:
            continue

        # Extract words
        words = [w['word'] for w in window]

        # Calculate components
        variety = calculate_word_variety_score(words)
        tempo = calculate_speech_tempo(window)
        intensity = detect_sentiment_intensity(words)

        # Tempo score (normalized): 100-150 WPM = optimal (1.0), <80 or >200 = low (0.0)
        if tempo < 80:
            tempo_score = tempo / 80  # Low tempo
        elif tempo > 200:
            tempo_score = 1.0 - ((tempo - 200) / 100)  # Too fast
        else:
            # Optimal range 80-200
            tempo_score = 1.0

        tempo_score = max(0.0, min(tempo_score, 1.0))

        # Weighted energy score (0-10)
        energy = (
            variety * 3.0 +      # Word variety: 30%
            tempo_score * 4.0 +  # Speech tempo: 40%
            intensity * 3.0      # Sentiment intensity: 30%
        )

        energy = min(energy, 10.0)

        energy_windows.append({
            'start': window[0]['start'],
            'end': window[-1]['end'],
            'energy': energy,
            'variety': variety,
            'tempo': tempo,
            'intensity': intensity,
            'word_count': len(window)
        })

    return energy_windows


# ============================================================================
# DEAD AIR DETECTION
# ============================================================================

def detect_dead_air(words_timeline: List[Dict], threshold: float = 2.0) -> List[Dict]:
    """
    TIER 2: Виявляє паузи (dead air) більше threshold секунд

    Args:
        words_timeline: Timeline зі словами
        threshold: Мінімальна тривалість паузи (секунди)

    Returns:
        list: Dead air moments [{'start': float, 'end': float, 'duration': float}, ...]
    """
    dead_air_moments = []

    for i in range(len(words_timeline) - 1):
        current_word = words_timeline[i]
        next_word = words_timeline[i + 1]

        # Gap between words
        gap_start = current_word['end']
        gap_end = next_word['start']
        gap_duration = gap_end - gap_start

        if gap_duration >= threshold:
            dead_air_moments.append({
                'start': gap_start,
                'end': gap_end,
                'duration': gap_duration
            })

    return dead_air_moments


# ============================================================================
# SPEED RAMPING SUGGESTIONS
# ============================================================================

def suggest_speed_adjustments(energy_windows: List[Dict]) -> List[Dict]:
    """
    TIER 2: Пропонує speed ramping на основі рівня енергії

    Args:
        energy_windows: Energy windows з calculate_energy_level()

    Returns:
        list: Speed adjustments [{'start': float, 'end': float, 'speed': float, 'reason': str}, ...]
    """
    adjustments = []

    for window in energy_windows:
        energy = window['energy']

        # Low energy (< 4.0/10) → speed up to 1.2-1.3x
        if energy < 4.0:
            speed = 1.2 + (4.0 - energy) * 0.025  # 1.2x - 1.3x
            speed = min(speed, 1.3)

            adjustments.append({
                'start': window['start'],
                'end': window['end'],
                'speed': round(speed, 2),
                'reason': f'Low energy ({energy:.1f}/10) - speed up to maintain engagement',
                'energy': energy
            })

        # High energy (> 8.0/10) → slow down to 0.9x for emphasis
        elif energy > 8.0:
            speed = 0.9

            adjustments.append({
                'start': window['start'],
                'end': window['end'],
                'speed': speed,
                'reason': f'High energy ({energy:.1f}/10) - slow down for emphasis',
                'energy': energy
            })

        # Normal energy (4.0-8.0) → keep 1.0x (no adjustment needed)

    return adjustments


# ============================================================================
# ZOOM CUT RECOMMENDATIONS
# ============================================================================

def suggest_zoom_cuts(video_duration: float, interval: float = 6.0) -> List[float]:
    """
    TIER 2: Рекомендує де додати zoom cuts (кожні 5-7 секунд)

    Args:
        video_duration: Тривалість відео
        interval: Інтервал між zoom cuts (default: 6s)

    Returns:
        list: Timestamps для zoom cuts [5.0, 11.0, 17.0, ...]
    """
    zoom_cuts = []

    current_time = interval
    while current_time < video_duration - 2:  # Don't add cuts in last 2 seconds
        zoom_cuts.append(current_time)
        current_time += interval

    return zoom_cuts


# ============================================================================
# B-ROLL INSERTION SUGGESTIONS
# ============================================================================

def suggest_broll_insertions(energy_windows: List[Dict], threshold: float = 4.0) -> List[Dict]:
    """
    TIER 2: Пропонує де вставити B-roll footage (low-energy sections)

    Args:
        energy_windows: Energy windows з calculate_energy_level()
        threshold: Поріг енергії (нижче = потрібен B-roll)

    Returns:
        list: B-roll suggestions [{'start': float, 'end': float, 'reason': str}, ...]
    """
    broll_suggestions = []

    for window in energy_windows:
        if window['energy'] < threshold:
            broll_suggestions.append({
                'start': window['start'],
                'end': window['end'],
                'duration': window['end'] - window['start'],
                'reason': f"Low energy ({window['energy']:.1f}/10) - add visual variety",
                'energy': window['energy']
            })

    return broll_suggestions


# ============================================================================
# MAIN PACING ANALYSIS FUNCTION
# ============================================================================

def analyze_pacing(words_timeline: List[Dict], video_duration: float) -> Dict:
    """
    TIER 2: Повний аналіз темпу відео

    Args:
        words_timeline: Timeline зі словами
        video_duration: Тривалість відео

    Returns:
        Dict з результатами аналізу
    """
    print("\n🎬 Analyzing video pacing...")

    # 1. Energy level analysis
    energy_windows = calculate_energy_level(words_timeline, window_size=10)
    avg_energy = sum(w['energy'] for w in energy_windows) / len(energy_windows) if energy_windows else 0

    # 2. Dead air detection
    dead_air = detect_dead_air(words_timeline, threshold=2.0)

    # 3. Speed ramping suggestions
    speed_adjustments = suggest_speed_adjustments(energy_windows)

    # 4. Zoom cut recommendations
    zoom_cuts = suggest_zoom_cuts(video_duration, interval=6.0)

    # 5. B-roll insertion suggestions
    broll_suggestions = suggest_broll_insertions(energy_windows, threshold=4.0)

    # Calculate overall pacing score (0-10)
    pacing_score = avg_energy
    if dead_air:
        pacing_score -= len(dead_air) * 0.5  # Penalize dead air
    pacing_score = max(0, min(pacing_score, 10))

    # Print summary
    print(f"  ✅ Average energy: {avg_energy:.1f}/10")
    print(f"  ⚡ Pacing score: {pacing_score:.1f}/10")
    print(f"  🔇 Dead air moments: {len(dead_air)}")
    print(f"  ⏩ Speed adjustments suggested: {len(speed_adjustments)}")
    print(f"  🔍 Zoom cuts recommended: {len(zoom_cuts)}")
    print(f"  🎥 B-roll insertions suggested: {len(broll_suggestions)}")

    return {
        'pacing_score': pacing_score,
        'avg_energy': avg_energy,
        'energy_windows': energy_windows,
        'dead_air': dead_air,
        'speed_adjustments': speed_adjustments,
        'zoom_cuts': zoom_cuts,
        'broll_suggestions': broll_suggestions,
        'recommendations': generate_pacing_recommendations(
            pacing_score, len(dead_air), len(speed_adjustments), len(broll_suggestions)
        )
    }


def generate_pacing_recommendations(
    pacing_score: float,
    dead_air_count: int,
    speed_adjustment_count: int,
    broll_count: int
) -> str:
    """
    Генерує текстові рекомендації на основі pacing analysis

    Args:
        pacing_score: Overall pacing score (0-10)
        dead_air_count: Кількість dead air моментів
        speed_adjustment_count: Кількість рекомендованих speed adjustments
        broll_count: Кількість рекомендованих B-roll вставок

    Returns:
        str: Рекомендації
    """
    if pacing_score >= 8.0 and dead_air_count == 0:
        return "🔥 Excellent pacing! High energy throughout. No adjustments needed."
    elif pacing_score >= 6.0:
        return f"✅ Good pacing. Consider {speed_adjustment_count} speed adjustments and {broll_count} B-roll insertions for optimization."
    elif pacing_score >= 4.0:
        return f"⚠️ Moderate pacing. Apply {speed_adjustment_count} speed adjustments and add {broll_count} B-roll clips to maintain engagement."
    else:
        return f"❌ Low pacing. CRITICAL: Apply {speed_adjustment_count} speed adjustments, add {broll_count} B-roll clips, and fix {dead_air_count} dead air moments."


# ============================================================================
# HELPER: APPLY SPEED RAMPING (для clips_agent.py)
# ============================================================================

def apply_speed_ramping_to_video(video_clip, speed_adjustments: List[Dict]):
    """
    Застосовує speed ramping до відео кліпу

    Args:
        video_clip: VideoClip об'єкт
        speed_adjustments: Speed adjustments з suggest_speed_adjustments()

    Returns:
        VideoClip: Відео з застосованим speed ramping
    """
    from moviepy import concatenate_videoclips

    if not speed_adjustments:
        return video_clip

    # Sort adjustments by start time
    speed_adjustments = sorted(speed_adjustments, key=lambda x: x['start'])

    segments = []
    current_time = 0

    for adjustment in speed_adjustments:
        # Add normal speed segment before adjustment
        if adjustment['start'] > current_time:
            normal_segment = video_clip.subclipped(current_time, adjustment['start'])
            segments.append(normal_segment)

        # Add speed-adjusted segment
        adjusted_segment = video_clip.subclipped(adjustment['start'], adjustment['end'])
        adjusted_segment = adjusted_segment.with_effects([lambda clip: clip.with_speed_scaled(adjustment['speed'])])
        segments.append(adjusted_segment)

        current_time = adjustment['end']

    # Add remaining normal speed segment
    if current_time < video_clip.duration:
        final_segment = video_clip.subclipped(current_time, video_clip.duration)
        segments.append(final_segment)

    # Concatenate all segments
    final_video = concatenate_videoclips(segments)

    return final_video


if __name__ == "__main__":
    print("🎬 Pacing Analyzer - TIER 2")
    print("=" * 70)
    print("\nThis module analyzes video pacing and suggests optimizations:")
    print("  1. Energy level detection (word variety + speech tempo + sentiment)")
    print("  2. Dead air detection (pauses > 2s)")
    print("  3. Speed ramping suggestions (1.2-1.3x for low energy, 0.9x for key moments)")
    print("  4. Zoom cut recommendations (every ~6s)")
    print("  5. B-roll insertion suggestions (low-energy sections)")
    print("\nUsage:")
    print("  from pacing_analyzer import analyze_pacing")
    print("  pacing_data = analyze_pacing(words_timeline, video_duration)")
