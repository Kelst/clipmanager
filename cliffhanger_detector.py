"""
Cliffhanger Detector - Виявлення клі

фхангерів та відкритих loops

Цей модуль аналізує контент для виявлення незавершених історій,
питань без відповідей, та потенціалу для серіальності (Part 2 strategies).
"""

import re
from typing import Dict, List, Optional
from termcolor import cprint


class CliffhangerDetector:
    """Детектор клі��хангерів та відкритих loops в контенті"""

    # Паттерни питань
    QUESTION_PATTERNS = [
        r'\?',  # Будь-яке питання
        r'\b(what|who|when|where|why|how)\b.*\?',
        r'\b(який|хто|коли|де|чому|як)\b.*\?',  # Українська
    ]

    # Паттерни обіцянок/promises
    PROMISE_PATTERNS = [
        r'\b(I will|I\'ll|I am going to|I\'m gonna)\b',
        r'\b(coming up|next|later|soon|in a moment)\b',
        r'\b(wait till|wait until|stick around)\b',
        r'\b(part 2|part two|next video|next time)\b',
        r'\b(я покажу|я розповім|далі|скоро|зараз)\b',  # Українська
    ]

    # Паттерни tension/suspense
    TENSION_PATTERNS = [
        r'\b(but|however|suddenly|wait)\b',
        r'\b(you won\'t believe|shocking|incredible|crazy)\b',
        r'\b(this is where it gets|here\'s the twist)\b',
        r'\b(але|однак|раптом|зачекай)\b',  # Українська
    ]

    # Паттерни resolution (відповідь/вирішення)
    RESOLUTION_PATTERNS = [
        r'\b(the answer is|turns out|it turns out|so basically)\b',
        r'\b(that\'s why|that\'s how|that\'s what)\b',
        r'\b(in conclusion|to summarize|so there you have it)\b',
        r'\b(відповідь|виявляється|тому|отже)\b',  # Українська
    ]

    def __init__(self):
        """Ініціалізація детектора"""
        self.questions = []
        self.promises = []
        self.tensions = []
        self.resolutions = []

    def analyze_text(self, text: str) -> Dict:
        """
        Аналізує текст на наявність клі��хангерів

        Args:
            text: Текст для аналізу

        Returns:
            Dict з результатами аналізу
        """
        # Очищуємо текст
        text = text.strip()

        # Детектимо різні елементи
        questions = self._find_questions(text)
        promises = self._find_promises(text)
        tensions = self._find_tension_moments(text)
        resolutions = self._find_resolutions(text)

        # Розраховуємо клі��хангер score
        cliffhanger_score = self._calculate_cliffhanger_score(
            questions, promises, tensions, resolutions, len(text)
        )

        # Визначаємо чи є це клі��хангер
        is_cliffhanger = cliffhanger_score >= 6.0  # Threshold
        has_unresolved_loops = len(questions) > len(resolutions)

        return {
            'is_cliffhanger': is_cliffhanger,
            'cliffhanger_score': cliffhanger_score,
            'has_unresolved_loops': has_unresolved_loops,
            'questions_count': len(questions),
            'promises_count': len(promises),
            'tensions_count': len(tensions),
            'resolutions_count': len(resolutions),
            'questions': questions,
            'promises': promises,
            'tensions': tensions,
            'resolutions': resolutions,
            'part2_potential': cliffhanger_score >= 7.0,  # High potential for Part 2
            'recommendation': self._generate_recommendation(
                cliffhanger_score, questions, resolutions
            )
        }

    def _find_questions(self, text: str) -> List[str]:
        """Знаходить всі питання в тексті"""
        questions = []
        sentences = text.split('.')

        for sentence in sentences:
            for pattern in self.QUESTION_PATTERNS:
                if re.search(pattern, sentence, re.IGNORECASE):
                    questions.append(sentence.strip())
                    break

        return questions

    def _find_promises(self, text: str) -> List[str]:
        """Знаходить обіцянки/promises в тексті"""
        promises = []

        for pattern in self.PROMISE_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                # Беремо контекст навколо promise (20 слів)
                start = max(0, match.start() - 100)
                end = min(len(text), match.end() + 100)
                context = text[start:end].strip()
                promises.append(context)

        return promises

    def _find_tension_moments(self, text: str) -> List[str]:
        """Знаходить моменти напруги/suspense"""
        tensions = []

        for pattern in self.TENSION_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                start = max(0, match.start() - 50)
                end = min(len(text), match.end() + 100)
                context = text[start:end].strip()
                tensions.append(context)

        return tensions

    def _find_resolutions(self, text: str) -> List[str]:
        """Знаходить резолюції/відповіді"""
        resolutions = []

        for pattern in self.RESOLUTION_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                start = max(0, match.start() - 50)
                end = min(len(text), match.end() + 150)
                context = text[start:end].strip()
                resolutions.append(context)

        return resolutions

    def _calculate_cliffhanger_score(
        self,
        questions: List,
        promises: List,
        tensions: List,
        resolutions: List,
        text_length: int
    ) -> float:
        """
        Розраховує cliffhanger score (0-10)

        Вищий score = більше клі��хангерів/відкритих loops
        """
        score = 0.0

        # Питання без відповідей (кожне питання +1.5, кожна відповідь -1)
        questions_score = len(questions) * 1.5
        resolutions_penalty = len(resolutions) * 1.0
        score += max(0, questions_score - resolutions_penalty)

        # Promises (обіцянки що ще не виконані)
        score += len(promises) * 1.0

        # Tension moments (створюють suspense)
        score += len(tensions) * 0.8

        # Довжина тексту (короткі тексти з багатьма питаннями = більше клі��хангерів)
        if text_length < 500 and len(questions) > 2:
            score += 2.0  # Bonus за концентрацію питань

        # Normalize to 0-10
        return min(score, 10.0)

    def _generate_recommendation(
        self,
        score: float,
        questions: List,
        resolutions: List
    ) -> str:
        """Генерує рекомендацію на основі аналізу"""
        if score >= 8.0:
            return "🔥 PERFECT cliffhanger! Great for Part 2 strategy. Viewer will want more!"
        elif score >= 6.0:
            return "✅ Good cliffhanger. Consider adding 'Part 2 coming soon' CTA."
        elif score >= 4.0 and len(questions) > len(resolutions):
            return "⚠️ Some unresolved questions. Could work for Part 2 but needs stronger hook."
        elif len(questions) > 0 and len(resolutions) >= len(questions):
            return "✅ Questions answered. Good complete story, not a cliffhanger."
        else:
            return "ℹ️ No significant cliffhanger. Complete standalone content."

    def detect_part2_opportunities(
        self,
        text: str,
        min_score: float = 6.0
    ) -> Dict:
        """
        Виявляє можливості для створення Part 2

        Args:
            text: Текст для аналізу
            min_score: Мінімальний cliffhanger score

        Returns:
            Dict з інформацією про Part 2 potential
        """
        analysis = self.analyze_text(text)

        if analysis['cliffhanger_score'] < min_score:
            return {
                'has_part2_potential': False,
                'score': analysis['cliffhanger_score'],
                'reason': 'Score too low for Part 2 strategy'
            }

        # Генеруємо suggestions для Part 2
        suggestions = []

        if analysis['questions_count'] > analysis['resolutions_count']:
            unanswered = analysis['questions_count'] - analysis['resolutions_count']
            suggestions.append(f"Answer {unanswered} unanswered question(s)")

        if analysis['promises_count'] > 0:
            suggestions.append(f"Deliver on {analysis['promises_count']} promise(s) made")

        return {
            'has_part2_potential': True,
            'score': analysis['cliffhanger_score'],
            'unanswered_questions': analysis['questions'],
            'unfulfilled_promises': analysis['promises'],
            'suggestions': suggestions,
            'hook_for_part2': self._generate_part2_hook(analysis)
        }

    def _generate_part2_hook(self, analysis: Dict) -> str:
        """Генерує hook для Part 2 на основі клі��хангерів"""
        if analysis['questions_count'] > 0:
            return f"In Part 2, we'll answer: {analysis['questions'][0][:100]}..."
        elif analysis['promises_count'] > 0:
            return "Part 2: The full story you've been waiting for"
        elif analysis['tensions_count'] > 0:
            return "Part 2: What happens next will surprise you"
        else:
            return "Part 2 coming soon"


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def analyze_clip_for_cliffhangers(clip_text: str) -> Dict:
    """
    Швидкий аналіз кліпу на наявність клі��хангерів

    Args:
        clip_text: Текст кліпу

    Returns:
        Dict з результатами
    """
    detector = CliffhangerDetector()
    return detector.analyze_text(clip_text)


def should_create_part2(clip_text: str, threshold: float = 7.0) -> bool:
    """
    Визначає чи варто створювати Part 2 для цього кліпу

    Args:
        clip_text: Текст кліпу
        threshold: Мінімальний score для Part 2

    Returns:
        bool: True якщо варто створювати Part 2
    """
    detector = CliffhangerDetector()
    analysis = detector.analyze_text(clip_text)
    return analysis['cliffhanger_score'] >= threshold


if __name__ == "__main__":
    # Тестування модуля
    print("🎬 Cliffhanger Detector Test")
    print("=" * 70)

    # Test 1: Клі��хангер (багато питань, мало відповідей)
    test_cliffhanger = """
    Did you know this secret? What happens when you try this?
    I'm going to show you something incredible. Wait till you see what's next!
    But here's the twist... Part 2 coming soon!
    """

    print("\n📝 Test 1: Strong Cliffhanger")
    detector = CliffhangerDetector()
    result1 = detector.analyze_text(test_cliffhanger)
    print(f"  Is Cliffhanger: {result1['is_cliffhanger']}")
    print(f"  Score: {result1['cliffhanger_score']}/10")
    print(f"  Part 2 Potential: {result1['part2_potential']}")
    print(f"  Recommendation: {result1['recommendation']}")

    # Test 2: Resolved story (питання + відповіді)
    test_resolved = """
    What's the best way to do this? The answer is simple.
    That's why we use this method. So basically, it turns out that this works perfectly.
    """

    print("\n📝 Test 2: Resolved Story")
    result2 = detector.analyze_text(test_resolved)
    print(f"  Is Cliffhanger: {result2['is_cliffhanger']}")
    print(f"  Score: {result2['cliffhanger_score']}/10")
    print(f"  Has Unresolved Loops: {result2['has_unresolved_loops']}")
    print(f"  Recommendation: {result2['recommendation']}")

    print("\n" + "=" * 70)
