"""
Content Analyzer - AI-based відбір найцікавіших моментів з відео

Цей модуль використовує Google Gemini для аналізу транскриптів відео
та виявлення найбільш вірусних моментів для створення кліпів.
"""

import json
from typing import List, Dict, Optional, Tuple
from termcolor import cprint
from model_factory import get_model


class ContentAnalyzer:
    """Аналізує контент відео для визначення найкращих моментів для кліпів"""

    # Промпт для аналізу контенту
    CONTENT_ANALYSIS_PROMPT = """You are a viral content expert specializing in short-form videos for TikTok, YouTube Shorts, and Instagram Reels.

Analyze this video transcript and identify the MOST ENGAGING moments that would make great viral clips.

TRANSCRIPT:
{transcript}

VIDEO DURATION: {duration} seconds

For each engaging moment, consider:
1. **Emotional peaks** - moments of excitement, surprise, humor, shock
2. **Valuable insights** - aha moments, useful tips, interesting facts
3. **Storytelling hooks** - compelling narratives, cliffhangers, reveals
4. **Quotable phrases** - memorable lines, zingers, viral-worthy statements
5. **Conflict/tension** - disagreements, challenges, dramatic moments
6. **Entertainment value** - jokes, funny reactions, unexpected twists

SCORING CRITERIA (rate each moment 1-10):
- **Viral potential**: How likely to get shares/saves
- **Hook strength**: How quickly it grabs attention
- **Retention**: How well it keeps viewers watching
- **Emotional impact**: How strongly it makes people feel
- **Clarity**: How easy to understand without context

Return a JSON array of the TOP {max_clips} moments, ordered by total score (highest first).

Each moment should have this structure:
{{
    "start_time": <seconds from start>,
    "end_time": <seconds from end>,
    "duration": <length in seconds, 15-60>,
    "title": "<catchy 5-8 word title>",
    "description": "<1 sentence why this moment is engaging>",
    "hook_type": "<emotional_peak|insight|story|quote|conflict|entertainment>",
    "scores": {{
        "viral_potential": <1-10>,
        "hook_strength": <1-10>,
        "retention": <1-10>,
        "emotional_impact": <1-10>,
        "clarity": <1-10>
    }},
    "total_score": <sum of all scores>,
    "key_phrases": ["<memorable phrase 1>", "<phrase 2>"],
    "suggested_intro": "<2 sentence hook for this clip>",
    "cta_suggestion": "<call to action for end of clip>"
}}

IMPORTANT RULES:
- Clips should be 15-60 seconds long (prefer 20-45s for best engagement)
- Each clip must be self-contained and make sense without context
- Look for natural pauses or transitions for clean cut points
- Avoid cutting mid-sentence or mid-thought
- Prioritize moments that work WITHOUT seeing what came before
- Consider platform algorithms favor: pattern interrupts, curiosity gaps, strong hooks

Return ONLY valid JSON, no markdown formatting or explanations."""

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

            cprint(f"✅ Found {len(moments)} viral moments!", "green")

            # Виводимо короткий звіт
            for i, moment in enumerate(moments, 1):
                score = moment.get('total_score', 0)
                title = moment.get('title', 'Untitled')
                hook_type = moment.get('hook_type', 'unknown')
                cprint(f"  {i}. [{score}/50] {title} ({hook_type})", "cyan")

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
        Оптимізує межі кліпа для природних cut points

        Args:
            start_time: Початковий час
            end_time: Кінцевий час
            full_transcript: Повний транскрипт з timestamps
            min_duration: Мінімальна тривалість
            max_duration: Максимальна тривалість

        Returns:
            Tuple (optimized_start, optimized_end)
        """
        # Перевіряємо чи є транскрипт з timestamps
        if not full_transcript or not isinstance(full_transcript, list):
            return start_time, end_time

        try:
            # Знаходимо найближчі паузи/переходи
            # (логіка буде залежати від структури transcript)
            # Поки що повертаємо оригінальні межі
            return start_time, end_time

        except Exception as e:
            cprint(f"⚠️ Could not optimize boundaries: {e}", "yellow")
            return start_time, end_time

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
            'platform': platform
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

    # Нормалізуємо (макс 50 балів = 5 метрик * 10)
    normalized = total / 50.0

    return min(max(normalized, 0.0), 1.0)


def filter_by_minimum_score(
    moments: List[Dict],
    min_score: float = 30.0
) -> List[Dict]:
    """
    Фільтрує моменти за мінімальною оцінкою

    Args:
        moments: Список моментів
        min_score: Мінімальна оцінка (з 50)

    Returns:
        Відфільтрований список
    """
    filtered = [m for m in moments if m.get('total_score', 0) >= min_score]
    cprint(f"🔍 Filtered: {len(filtered)}/{len(moments)} moments above score {min_score}", "cyan")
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
