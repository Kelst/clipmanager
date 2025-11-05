"""
Content Analyzer - AI-based відбір найцікавіших моментів з відео

Цей модуль використовує Google Gemini для аналізу транскриптів відео
та виявлення найбільш вірусних моментів для створення кліпів.
"""

import json
from typing import List, Dict, Optional, Tuple
from termcolor import cprint
from model_factory import get_model
from cliffhanger_detector import CliffhangerDetector, analyze_clip_for_cliffhangers


class ContentAnalyzer:
    """Аналізує контент відео для визначення найкращих моментів для кліпів"""

    # Промпт для аналізу контенту
    CONTENT_ANALYSIS_PROMPT = """You are a viral content expert specializing in short-form videos for TikTok, YouTube Shorts, and Instagram Reels.

Analyze this video transcript and identify the MOST ENGAGING moments that would make great viral clips.

TRANSCRIPT:
{transcript}

VIDEO DURATION: {duration} seconds

SCORING CRITERIA (rate 1-10 each):
- viral_potential: shareability, likelihood to be reposted
- hook_strength: attention-grabbing opening (first 3 seconds)
- retention: keeps watching till the end
- emotional_impact: makes people feel something
- clarity: standalone value, no context needed
- payoff_quality: satisfying conclusion/resolution (NEW! CRITICAL)

🎯 PAYOFF QUALITY SCORING:
10 = Perfect resolution (question answered, promise delivered, story completed)
7-9 = Good payoff (mostly resolved, viewer satisfied)
4-6 = Partial payoff (some resolution but feels incomplete)
1-3 = No payoff (open loop, cliffhanger without resolution, frustrating)

Return a JSON array of the TOP {max_clips} moments, ordered by total score (highest first).

Each moment should have this structure:
{{
    "start_time": <ABSOLUTE seconds from video start (e.g., 25.5)>,
    "end_time": <ABSOLUTE seconds from video start (e.g., 55.5)>,
    "duration": <end_time - start_time, ideally 15-60s>,
    "title": "<catchy 5-8 word title>",
    "description": "<1 sentence why this moment is engaging>",
    "hook_type": "<emotional_peak|insight|story|quote|conflict|entertainment>",
    "has_hook": <true/false - does clip start with strong hook?>,
    "has_payoff": <true/false - does clip end with satisfying resolution?>,
    "structure": "<setup_content_payoff|hook_value_cta|problem_solution|story_arc>",
    "viral_moment_center": <the MOST viral second within this clip (for auto-trimming if needed)>,
    "scores": {{
        "viral_potential": <1-10>,
        "hook_strength": <1-10>,
        "retention": <1-10>,
        "emotional_impact": <1-10>,
        "clarity": <1-10>,
        "payoff_quality": <1-10>
    }},
    "total_score": <sum of all 6 scores, max 60>
}}

IMPORTANT TIME CALCULATIONS:
- start_time and end_time are ABSOLUTE positions from video beginning (NOT relative)
- Example: Video is 150s long
  - Viral moment at 30-70s: start_time=30, end_time=70, duration=40
  - Viral moment at 100-140s: start_time=100, end_time=140, duration=40
- If you identify a viral moment longer than 60s, mark the CORE/PEAK moment center with viral_moment_center

CRITICAL RULES FOR PAYOFF:
- If clip asks a question → MUST answer it before end
- If clip promises "I'll show you..." → MUST deliver before end
- If clip creates tension → MUST resolve it before end
- NO cliffhangers unless score 8+ in viral_potential (Part 2 strategy)
- Prefer complete stories/insights over open loops

OTHER RULES:
- Duration: MINIMUM 15s, MAXIMUM 60s (STRICT - clips >60s or <15s will be rejected!)
- Prefer 20-45s for best engagement
- Self-contained, no context needed
- Natural cut points only (sentence endings, pauses)
- No mid-sentence cuts

SCORING VALIDATION:
- You MUST score ALL 6 metrics (viral_potential, hook_strength, retention, emotional_impact, clarity, payoff_quality)
- Each metric: 1-10 points
- total_score = sum of all 6 scores (minimum 6, maximum 60)
- Example: if scores are [8, 7, 9, 8, 7, 8] then total_score = 47

Return ONLY valid JSON array, no markdown."""

    PAUSE_DETECTION_PROMPT = """Analyze this transcript segment and identify natural CUT POINTS (pauses, transitions, sentence endings).

SEGMENT:
{segment}

TIME RANGE: {start_time}s to {end_time}s

Find timestamps where it would be natural to start or end a clip:
- Sentence endings
- Topic transitions
- Pauses in speech (indicated by punctuation like "...", ".", "!")
- Natural breathing points

Return JSON with suggested cut points:
{{
    "cut_points": [
        {{"time": <seconds>, "reason": "<why this is a good cut point>"}},
        ...
    ]
}}

Return ONLY valid JSON."""

    def __init__(self, model_type: str = "gemini", model_name: str = "gemini-2.5-flash"):
        """
        Ініціалізація ContentAnalyzer

        Args:
            model_type: Тип AI моделі (gemini)
            model_name: Конкретна модель
        """
        self.model = get_model(model_type, model_name)
        cprint("🎯 ContentAnalyzer initialized with AI model", "green")

    def _validate_and_fix_moments(self, moments: List[Dict]) -> List[Dict]:
        """
        Валідує та виправляє моменти від AI (scores, duration, etc.)

        Розумно обрізає довгі вірусні моменти до 60s, зберігаючи найважливішу частину.

        Args:
            moments: Список моментів від AI

        Returns:
            Валідовані моменти
        """
        fixed_moments = []

        for moment in moments:
            title = moment.get('title', 'Unknown')

            # Перевіряємо scores
            scores = moment.get('scores', {})

            # Якщо нема payoff_quality - додаємо з дефолтним значенням
            if 'payoff_quality' not in scores:
                scores['payoff_quality'] = 7  # Середнє значення
                cprint(f"  ⚠️ Missing payoff_quality for '{title}', added default: 7", "yellow")

            # Перераховуємо total_score (сума всіх 6 метрик)
            expected_total = sum([
                scores.get('viral_potential', 0),
                scores.get('hook_strength', 0),
                scores.get('retention', 0),
                scores.get('emotional_impact', 0),
                scores.get('clarity', 0),
                scores.get('payoff_quality', 0)
            ])

            # Якщо total_score неправильний - виправляємо
            if moment.get('total_score', 0) != expected_total:
                old_score = moment.get('total_score', 0)
                moment['total_score'] = expected_total
                moment['scores'] = scores
                cprint(f"  🔧 Fixed score: {old_score} → {expected_total} for '{title}'", "yellow")

            # ============================================================================
            # РОЗУМНА ВАЛІДАЦІЯ ЧАСОВИХ МЕЖ
            # ============================================================================

            start_time = moment.get('start_time', 0)
            end_time = moment.get('end_time', 0)
            duration = end_time - start_time

            # Перевіряємо чи duration відповідає start/end
            stated_duration = moment.get('duration', duration)
            if abs(stated_duration - duration) > 1:  # Розбіжність більше 1s
                cprint(f"  ⚠️ Duration mismatch: stated={stated_duration}s, calculated={duration:.1f}s", "yellow")
                duration = stated_duration  # Використовуємо stated duration
                end_time = start_time + duration

            # Якщо момент ДОВШИЙ за 60s - обрізаємо розумно
            if duration > 60:
                cprint(f"  ⚠️ Viral moment too long ({duration:.1f}s > 60s), trimming intelligently...", "yellow")

                # Знаходимо центр вірусного моменту
                viral_center = moment.get('viral_moment_center', start_time + duration / 2)

                # Створюємо 60s вікно навколо центру
                new_start = viral_center - 30  # 30s до центру
                new_end = viral_center + 30    # 30s після центру

                # Переконуємось що не виходимо за межі оригінального моменту
                if new_start < start_time:
                    new_start = start_time
                    new_end = start_time + 60
                elif new_end > end_time:
                    new_end = end_time
                    new_start = end_time - 60

                old_range = f"{start_time:.1f}-{end_time:.1f}s"
                start_time = new_start
                end_time = new_end
                duration = 60

                cprint(f"    🎯 Trimmed {old_range} → {start_time:.1f}-{end_time:.1f}s (60s centered on peak)", "green")

            # Якщо момент КОРОТШИЙ за 15s - розширюємо
            elif duration < 15:
                cprint(f"  ⚠️ Moment too short ({duration:.1f}s < 15s), extending...", "yellow")

                # Додаємо час з обох сторін пропорційно
                extension_needed = 15 - duration
                start_time = max(0, start_time - extension_needed / 2)
                end_time = end_time + extension_needed / 2
                duration = 15

                cprint(f"    ✅ Extended to {start_time:.1f}-{end_time:.1f}s (15s)", "green")

            # Оновлюємо момент виправленими значеннями
            moment['start_time'] = round(start_time, 1)
            moment['end_time'] = round(end_time, 1)
            moment['duration'] = round(duration, 1)

            fixed_moments.append(moment)

        return fixed_moments

    def analyze_viral_moments(
        self,
        transcript: str,
        duration: float,
        max_clips: int = 5,
        content_type: Optional[str] = None,
        platform: Optional[str] = None
    ) -> List[Dict]:
        """
        Аналізує транскрипт та повертає найцікавіші моменти

        Args:
            transcript: Повний транскрипт відео
            duration: Тривалість відео в секундах
            max_clips: Максимальна кількість кліпів для створення
            content_type: Тип контенту (educational/entertainment/motivational)
            platform: Цільова платформа (tiktok/youtube/instagram/all)

        Returns:
            Список моментів з оцінками та метаданими
        """
        cprint(f"\n🔍 Analyzing content for viral moments (max {max_clips} clips)...", "cyan")

        # Готуємо промпт з контекстом
        prompt = self.CONTENT_ANALYSIS_PROMPT.format(
            transcript=transcript[:15000],  # Обмежуємо для економії токенів
            duration=duration,
            max_clips=max_clips
        )

        # Додаємо контекст про платформу та тип контенту
        context_additions = []
        if platform:
            platform_tips = {
                'tiktok': 'Prefer shorter clips (15-30s), trending sounds, fast-paced',
                'youtube': 'Can be longer (30-60s), educational value, clear narrative',
                'instagram': 'Aesthetic moments, visually appealing, trendy style',
                'all': 'Universal appeal, works across all platforms'
            }
            context_additions.append(f"TARGET PLATFORM: {platform.upper()} - {platform_tips.get(platform, '')}")

        if content_type:
            type_tips = {
                'educational': 'Focus on clear insights, aha moments, valuable takeaways',
                'entertainment': 'Prioritize humor, surprises, entertaining reactions',
                'motivational': 'Look for inspiring quotes, emotional moments, calls to action'
            }
            context_additions.append(f"CONTENT TYPE: {content_type.upper()} - {type_tips.get(content_type, '')}")

        if context_additions:
            prompt = "\n".join(context_additions) + "\n\n" + prompt

        try:
            # Запит до AI моделі
            cprint("🤖 Requesting AI analysis...", "yellow")
            response = self.model.generate_response(
                system_prompt="You are a viral content expert. Always return valid JSON.",
                user_content=prompt,
                temperature=0.4  # Нижча температура для більш стабільних результатів
            )

            # Очищуємо відповідь від markdown форматування
            cleaned_response = response.strip()
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:]
            if cleaned_response.startswith('```'):
                cleaned_response = cleaned_response[3:]
            if cleaned_response.endswith('```'):
                cleaned_response = cleaned_response[:-3]
            cleaned_response = cleaned_response.strip()

            # Парсимо JSON
            moments = json.loads(cleaned_response)

            if not isinstance(moments, list):
                cprint("⚠️ AI response is not a list, trying to extract...", "yellow")
                if isinstance(moments, dict) and 'moments' in moments:
                    moments = moments['moments']
                else:
                    raise ValueError("Invalid response format")

            # Валідуємо та виправляємо моменти
            moments = self._validate_and_fix_moments(moments)

            cprint(f"✅ Found {len(moments)} viral moments!", "green")

            # Виводимо короткий звіт
            for i, moment in enumerate(moments, 1):
                score = moment.get('total_score', 0)
                title = moment.get('title', 'Untitled')
                hook_type = moment.get('hook_type', 'unknown')
                duration = moment.get('duration', 0)
                cprint(f"  {i}. [{score}/60] {title} ({hook_type}) - {duration}s", "cyan")

            return moments

        except json.JSONDecodeError as e:
            cprint(f"❌ Failed to parse AI response as JSON: {e}", "red")
            cprint(f"Response was: {response[:500]}...", "yellow")
            return []
        except Exception as e:
            cprint(f"❌ Error analyzing content: {e}", "red")
            return []

    def find_cut_points(
        self,
        transcript_segment: str,
        start_time: float,
        end_time: float
    ) -> List[float]:
        """
        Знаходить природні точки для обрізки в сегменті транскрипту

        Args:
            transcript_segment: Сегмент транскрипту
            start_time: Початок сегмента в секундах
            end_time: Кінець сегмента в секундах

        Returns:
            Список timestamps де можна робити cut
        """
        prompt = self.PAUSE_DETECTION_PROMPT.format(
            segment=transcript_segment,
            start_time=start_time,
            end_time=end_time
        )

        try:
            response = self.model.generate_response(
                system_prompt="You are an expert in video editing. Return valid JSON.",
                user_content=prompt,
                temperature=0.3
            )

            # Очищуємо відповідь
            cleaned = response.strip()
            if cleaned.startswith('```'):
                cleaned = '\n'.join(cleaned.split('\n')[1:-1])

            result = json.loads(cleaned)
            cut_points = [cp['time'] for cp in result.get('cut_points', [])]

            return cut_points

        except Exception as e:
            cprint(f"⚠️ Could not detect cut points: {e}", "yellow")
            return []

    def score_segment(
        self,
        segment: str,
        context: Optional[str] = None
    ) -> float:
        """
        Швидка оцінка одного сегмента (для додаткової фільтрації)

        Args:
            segment: Текст сегмента
            context: Додатковий контекст (опціонально)

        Returns:
            Оцінка від 0 до 10
        """
        # Проста евристична оцінка (можна замінити на AI якщо потрібно)
        score = 5.0  # Базова оцінка

        # Ключові слова що підвищують оцінку
        positive_keywords = [
            'amazing', 'incredible', 'secret', 'trick', 'hack', 'warning',
            'mistake', 'never', 'always', 'must', 'discover', 'reveal',
            'shocking', 'surprising', 'wow', 'omg', 'crazy', 'insane'
        ]

        # Питальні речення (створюють curiosity)
        if '?' in segment:
            score += 1.0

        # Містить ключові слова
        segment_lower = segment.lower()
        for keyword in positive_keywords:
            if keyword in segment_lower:
                score += 0.5

        # Довжина в розумних межах
        word_count = len(segment.split())
        if 30 <= word_count <= 150:  # Оптимальна довжина для кліпа
            score += 1.0

        return min(score, 10.0)  # Макс 10

    def optimize_clip_boundaries(
        self,
        start_time: float,
        end_time: float,
        full_transcript: List[Dict],
        min_duration: int = 15,
        max_duration: int = 60
    ) -> Tuple[float, float]:
        """
        Оптимізує межі кліпа для природних cut points (sentence endings, pauses)

        Args:
            start_time: Початковий час
            end_time: Кінцевий час
            full_transcript: Повний транскрипт з timestamps [{'text': str, 'start': float, 'duration': float}]
            min_duration: Мінімальна тривалість
            max_duration: Максимальна тривалість

        Returns:
            Tuple (optimized_start, optimized_end)
        """
        # Перевіряємо чи є транскрипт з timestamps
        if not full_transcript or not isinstance(full_transcript, list):
            return start_time, end_time

        try:
            # Знаходимо сегменти що перетинаються з нашим діапазоном
            segments_in_range = []
            for seg in full_transcript:
                seg_start = seg.get('start', 0)
                seg_end = seg_start + seg.get('duration', 0)

                # Якщо сегмент перетинається з нашим діапазоном
                if seg_start < end_time and seg_end > start_time:
                    segments_in_range.append(seg)

            if not segments_in_range:
                return start_time, end_time

            # Оптимізуємо start_time - шукаємо найближчий sentence start
            optimized_start = start_time
            for seg in segments_in_range:
                seg_start = seg.get('start', 0)
                text = seg.get('text', '')

                # Якщо сегмент починається близько до start_time (в межах 2 секунд)
                if abs(seg_start - start_time) <= 2.0:
                    # Перевіряємо чи це початок речення (велика буква або після крапки)
                    if text and (text[0].isupper() or any(prev_seg.get('text', '').rstrip().endswith(('.', '!', '?'))
                                                          for prev_seg in full_transcript
                                                          if prev_seg.get('start', 0) < seg_start)):
                        optimized_start = seg_start
                        break

            # Оптимізуємо end_time - шукаємо найближчий sentence end
            optimized_end = end_time
            for seg in reversed(segments_in_range):
                seg_start = seg.get('start', 0)
                seg_end = seg_start + seg.get('duration', 0)
                text = seg.get('text', '').rstrip()

                # Якщо сегмент закінчується близько до end_time (в межах 2 секунд)
                if abs(seg_end - end_time) <= 2.0:
                    # Перевіряємо чи це кінець речення (крапка, знак оклику, питання)
                    if text.endswith(('.', '!', '?')):
                        optimized_end = seg_end
                        break

            # Перевіряємо чи нова тривалість в допустимих межах
            new_duration = optimized_end - optimized_start
            if min_duration <= new_duration <= max_duration:
                return optimized_start, optimized_end
            else:
                # Якщо вийшли за межі - повертаємо оригінальні значення
                return start_time, end_time

        except Exception as e:
            cprint(f"⚠️ Could not optimize boundaries: {e}", "yellow")
            return start_time, end_time

    def analyze_cliffhangers_in_moments(
        self,
        moments: List[Dict],
        full_transcript: str
    ) -> List[Dict]:
        """
        Додає аналіз клі��хангерів до кожного момента

        Args:
            moments: Список моментів з analyze_viral_moments
            full_transcript: Повний транскрипт для контексту

        Returns:
            Список моментів з додатковою клі��хангер інформацією
        """
        cprint("\n🎣 Analyzing cliffhangers in moments...", "cyan")

        detector = CliffhangerDetector()

        for moment in moments:
            # Беремо опис або title як текст для аналізу
            clip_text = moment.get('description', '') + " " + moment.get('title', '')

            # Аналізуємо клі��хангери
            cliffhanger_analysis = detector.analyze_text(clip_text)

            # Додаємо результати до момента
            moment['cliffhanger'] = {
                'is_cliffhanger': cliffhanger_analysis['is_cliffhanger'],
                'score': cliffhanger_analysis['cliffhanger_score'],
                'has_unresolved_loops': cliffhanger_analysis['has_unresolved_loops'],
                'part2_potential': cliffhanger_analysis['part2_potential'],
                'questions_count': cliffhanger_analysis['questions_count'],
                'recommendation': cliffhanger_analysis['recommendation']
            }

            # Якщо є Part 2 potential, генеруємо suggestions
            if cliffhanger_analysis['part2_potential']:
                part2_info = detector.detect_part2_opportunities(clip_text)
                moment['cliffhanger']['part2_hook'] = part2_info.get('hook_for_part2', '')
                moment['cliffhanger']['part2_suggestions'] = part2_info.get('suggestions', [])

                cprint(f"  🔥 {moment.get('title')} - Part 2 potential (score: {cliffhanger_analysis['cliffhanger_score']:.1f})", "yellow")

        cprint(f"✅ Cliffhanger analysis complete!", "green")
        return moments

    def generate_clip_metadata(
        self,
        clip_info: Dict,
        platform: str = "all"
    ) -> Dict:
        """
        Генерує додаткові метадані для кліпа

        Args:
            clip_info: Інформація про кліп з analyze_viral_moments
            platform: Цільова платформа

        Returns:
            Словник з метаданими (title, description, hashtags, etc.)
        """
        metadata = {
            'title': clip_info.get('title', ''),
            'description': clip_info.get('description', ''),
            'hook_intro': clip_info.get('suggested_intro', ''),
            'cta': clip_info.get('cta_suggestion', ''),
            'hook_type': clip_info.get('hook_type', 'unknown'),
            'score': clip_info.get('total_score', 0),
            'key_phrases': clip_info.get('key_phrases', []),
            'platform': platform,
            # Додаємо клі��хангер метадані якщо є
            'cliffhanger_info': clip_info.get('cliffhanger', {})
        }

        return metadata


# Допоміжні функції

def calculate_engagement_score(clip_info: Dict) -> float:
    """
    Розраховує загальний engagement score для кліпа

    Args:
        clip_info: Інформація про кліп

    Returns:
        Нормалізована оцінка від 0 до 1
    """
    scores = clip_info.get('scores', {})
    total = clip_info.get('total_score', 0)

    # Нормалізуємо (макс 60 балів = 6 метрик * 10, включаючи payoff_quality)
    normalized = total / 60.0

    return min(max(normalized, 0.0), 1.0)


def filter_by_minimum_score(
    moments: List[Dict],
    min_score: float = 30.0
) -> List[Dict]:
    """
    Фільтрує моменти за мінімальною оцінкою

    Args:
        moments: Список моментів
        min_score: Мінімальна оцінка (з 60, враховуючи payoff_quality)

    Returns:
        Відфільтрований список
    """
    filtered = [m for m in moments if m.get('total_score', 0) >= min_score]
    cprint(f"🔍 Filtered: {len(filtered)}/{len(moments)} moments above score {min_score}", "cyan")
    return filtered


def validate_3act_structure(clip_info: Dict) -> Dict:
    """
    Валідує чи має кліп правильну 3-act структуру (setup → content → payoff)

    Args:
        clip_info: Інформація про кліп з analyze_viral_moments

    Returns:
        Словник з результатами валідації та рекомендаціями
    """
    validation = {
        'is_valid': False,
        'has_hook': clip_info.get('has_hook', False),
        'has_payoff': clip_info.get('has_payoff', False),
        'structure_type': clip_info.get('structure', 'unknown'),
        'issues': [],
        'score_breakdown': clip_info.get('scores', {}),
        'recommendation': ''
    }

    scores = clip_info.get('scores', {})
    hook_strength = scores.get('hook_strength', 0)
    payoff_quality = scores.get('payoff_quality', 0)

    # Перевірка Hook (перші 15%)
    if hook_strength < 6:
        validation['issues'].append(f"Weak hook (score: {hook_strength}/10) - opening not engaging enough")
    elif not validation['has_hook']:
        validation['issues'].append("No clear hook detected at start of clip")

    # Перевірка Payoff (останні 15%)
    if payoff_quality < 6:
        validation['issues'].append(f"Weak payoff (score: {payoff_quality}/10) - ending not satisfying")
    elif not validation['has_payoff']:
        validation['issues'].append("No clear resolution/payoff at end of clip")

    # Перевірка clarity (середина - content)
    clarity = scores.get('clarity', 0)
    if clarity < 6:
        validation['issues'].append(f"Low clarity (score: {clarity}/10) - needs more context to understand")

    # Визначаємо чи структура валідна
    if hook_strength >= 6 and payoff_quality >= 6 and clarity >= 6:
        validation['is_valid'] = True
        validation['recommendation'] = "✅ Excellent 3-act structure! Ready for viral success."
    elif hook_strength >= 6 and payoff_quality < 6:
        validation['recommendation'] = "⚠️ Strong hook but weak ending. Consider extending clip to include resolution."
    elif hook_strength < 6 and payoff_quality >= 6:
        validation['recommendation'] = "⚠️ Good resolution but weak opening. Consider starting clip at more engaging moment."
    else:
        validation['recommendation'] = "❌ Needs both stronger hook and better payoff. Consider different clip boundaries."

    return validation


def filter_by_structure_quality(
    moments: List[Dict],
    min_hook_score: float = 6.0,
    min_payoff_score: float = 6.0
) -> List[Dict]:
    """
    Фільтрує моменти за якістю структури (hook + payoff)

    Args:
        moments: Список моментів
        min_hook_score: Мінімальна оцінка hook_strength (з 10)
        min_payoff_score: Мінімальна оцінка payoff_quality (з 10)

    Returns:
        Відфільтрований список з валідаційною інформацією
    """
    filtered = []
    for moment in moments:
        scores = moment.get('scores', {})
        hook = scores.get('hook_strength', 0)
        payoff = scores.get('payoff_quality', 0)

        if hook >= min_hook_score and payoff >= min_payoff_score:
            # Додаємо валідаційну інформацію
            moment['structure_validation'] = validate_3act_structure(moment)
            filtered.append(moment)

    cprint(f"🎬 Structure filter: {len(filtered)}/{len(moments)} clips with good hook & payoff", "cyan")
    return filtered


if __name__ == "__main__":
    # Тестування модуля
    print("🎬 Content Analyzer Test")
    print("=" * 50)

    # Тестовий транскрипт
    test_transcript = """
    Hey everyone! Today I'm going to show you something absolutely crazy.
    Did you know that 97% of people are doing this completely wrong?
    I discovered this secret technique that changed everything for me.

    First, let me tell you a quick story. Last week, I tried the old method
    and it was a complete disaster. But then I found this one simple trick.

    Here's what you need to do: Never, and I mean NEVER, make this mistake.
    This is the most important thing I've learned in 10 years.

    Wait till you see what happens next. This is absolutely insane.
    I couldn't believe my eyes when I first saw the results.

    So if you want to know the secret, keep watching till the end.
    I'm going to reveal everything in the next 30 seconds.
    """

    analyzer = ContentAnalyzer()

    # Тестуємо аналіз
    moments = analyzer.analyze_viral_moments(
        transcript=test_transcript,
        duration=180.0,
        max_clips=3,
        content_type="educational",
        platform="tiktok"
    )

    print(f"\n✅ Found {len(moments)} moments")
    for moment in moments:
        print(f"\n📌 {moment.get('title')}")
        print(f"   Score: {moment.get('total_score')}/50")
        print(f"   Type: {moment.get('hook_type')}")
        print(f"   Time: {moment.get('start_time')}s - {moment.get('end_time')}s")
