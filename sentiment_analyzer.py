"""
Sentiment Analyzer - Розумний аналіз емоцій для автоматичного вибору емоджі

Використовує VADER (Valence Aware Dictionary and sEntiment Reasoner) для аналізу
емоційного забарвлення тексту та рекомендації відповідних емоджі reactions.

VADER спеціально оптимізований для соціальних мереж та коротких текстів.
"""

from typing import List, Dict, Tuple, Optional
import re
from collections import Counter


class SentimentAnalyzer:
    """
    Аналізатор емоцій тексту з підтримкою мультимовності
    """

    def __init__(self):
        """Ініціалізація analyzer з розширеним mapping емоджі"""

        # Завантажуємо VADER
        try:
            from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
            self.vader = SentimentIntensityAnalyzer()
            self.vader_available = True
        except ImportError:
            print("⚠️  VADER not available. Install: pip install vaderSentiment")
            self.vader = None
            self.vader_available = False

        # Розширений словник keywords → emoji (20+ емоджі)
        self.keyword_emoji_map = {
            # Позитивні емоції
            'amazing': '🤩', 'incredible': '🤩', 'wow': '😲', 'great': '👍',
            'awesome': '🔥', 'perfect': '💯', 'excellent': '✨', 'beautiful': '😍',
            'love': '❤️', 'best': '⭐', 'winner': '🏆', 'success': '🎉',

            # Mind-blowing / Шокуючі
            'shocking': '🤯', 'unbelievable': '😱', 'mind-blowing': '🤯',
            'insane': '🤯', 'crazy': '😵', 'wtf': '😳',

            # Money / Фінанси
            'money': '💰', 'profit': '💸', 'rich': '💎', 'expensive': '💵',
            'million': '🤑', 'dollar': '💵', 'cash': '💰',

            # Секрети / Хаки
            'secret': '🔥', 'hack': '💡', 'trick': '✨', 'tip': '👀',
            'hidden': '🔍', 'reveal': '👁️',

            # Попередження / Небезпека
            'warning': '⚠️', 'danger': '⚠️', 'careful': '🚨', 'alert': '🔔',
            'problem': '❌', 'mistake': '⚠️', 'wrong': '🚫',

            # Емоції
            'sad': '😢', 'cry': '😭', 'happy': '😊', 'angry': '😠',
            'laugh': '😂', 'funny': '🤣', 'scared': '😨', 'nervous': '😰',

            # Енергія / Дія
            'power': '💪', 'strong': '💪', 'energy': '⚡', 'fast': '⚡',
            'fire': '🔥', 'boom': '💥', 'bang': '💥',

            # Думка / Ідея
            'think': '🤔', 'question': '❓', 'idea': '💡', 'learn': '📚',
            'smart': '🧠', 'genius': '🧠',

            # Час
            'new': '🆕', 'now': '⏰', 'today': '📅', 'soon': '⏳',

            # Українські ключові слова
            'неймовірно': '🤯', 'круто': '🔥', 'вау': '😲', 'супер': '💯',
            'гроші': '💰', 'секрет': '🔥', 'увага': '⚠️', 'обережно': '🚨',
            'любов': '❤️', 'смішно': '😂', 'сила': '💪', 'ідея': '💡',
        }

        # Емоджі за sentiment категоріями
        self.sentiment_emoji_map = {
            'very_positive': ['🔥', '💯', '⭐', '🎉', '✨', '🚀'],
            'positive': ['😊', '👍', '💪', '😍', '🙌', '💚'],
            'neutral': ['🤔', '👀', '💭', '📍', '➡️'],
            'negative': ['😔', '😢', '😰', '❌', '⚠️'],
            'very_negative': ['😭', '💔', '😠', '🚫', '😡'],
            'surprise': ['😱', '🤯', '😲', '😳', 'Wow!', '🙀'],
            'excitement': ['🔥', '💥', '⚡', '🎯', '🎊', '🚀'],
        }

    def analyze_text_sentiment(self, text: str) -> Dict:
        """
        Аналізує емоційне забарвлення тексту

        Args:
            text: Текст для аналізу

        Returns:
            Dict з scores: {
                'compound': -1.0 to 1.0 (загальний sentiment),
                'pos': 0.0 to 1.0 (позитивність),
                'neg': 0.0 to 1.0 (негативність),
                'neu': 0.0 to 1.0 (нейтральність),
                'category': 'very_positive' | 'positive' | 'neutral' | 'negative' | 'very_negative'
            }
        """
        if not self.vader_available:
            # Fallback на простий аналіз
            return self._simple_sentiment_analysis(text)

        scores = self.vader.polarity_scores(text)

        # Визначаємо категорію
        compound = scores['compound']
        if compound >= 0.5:
            category = 'very_positive'
        elif compound >= 0.1:
            category = 'positive'
        elif compound <= -0.5:
            category = 'very_negative'
        elif compound <= -0.1:
            category = 'negative'
        else:
            category = 'neutral'

        scores['category'] = category
        return scores

    def _simple_sentiment_analysis(self, text: str) -> Dict:
        """
        Простий fallback аналіз без VADER
        """
        text_lower = text.lower()

        # Позитивні слова
        positive_words = ['good', 'great', 'amazing', 'love', 'best', 'awesome',
                         'perfect', 'excellent', 'добре', 'чудово', 'класно', 'супер']
        # Негативні слова
        negative_words = ['bad', 'terrible', 'awful', 'hate', 'worst', 'horrible',
                         'погано', 'жахливо', 'ненавиджу']

        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)

        total = pos_count + neg_count
        if total == 0:
            compound = 0.0
        else:
            compound = (pos_count - neg_count) / total

        # Визначаємо категорію
        if compound >= 0.5:
            category = 'very_positive'
        elif compound >= 0.1:
            category = 'positive'
        elif compound <= -0.5:
            category = 'very_negative'
        elif compound <= -0.1:
            category = 'negative'
        else:
            category = 'neutral'

        return {
            'compound': compound,
            'pos': pos_count / max(total, 1),
            'neg': neg_count / max(total, 1),
            'neu': 1 - (pos_count + neg_count) / max(len(text_lower.split()), 1),
            'category': category
        }

    def get_emoji_for_text(self, text: str, top_n: int = 3) -> List[str]:
        """
        Підбирає найбільш відповідні емоджі для тексту

        Args:
            text: Текст для аналізу
            top_n: Кількість емоджі для повернення

        Returns:
            Список емоджі
        """
        text_lower = text.lower()
        emojis = []

        # 1. Шукаємо keyword matches (найвищий пріоритет)
        for keyword, emoji in self.keyword_emoji_map.items():
            if keyword in text_lower:
                emojis.append(emoji)

        # 2. Якщо знайдено багато - беремо найчастіші
        if len(emojis) > top_n:
            emoji_counts = Counter(emojis)
            emojis = [emoji for emoji, _ in emoji_counts.most_common(top_n)]

        # 3. Якщо мало або немає - додаємо на основі sentiment
        if len(emojis) < top_n:
            sentiment = self.analyze_text_sentiment(text)
            category = sentiment['category']

            # Додаємо емоджі з відповідної категорії
            category_emojis = self.sentiment_emoji_map.get(category, self.sentiment_emoji_map['neutral'])

            for emoji in category_emojis:
                if emoji not in emojis:
                    emojis.append(emoji)
                    if len(emojis) >= top_n:
                        break

        return emojis[:top_n]

    def find_emoji_moments(self, transcript: List[Dict], min_intensity: float = 0.5) -> List[Dict]:
        """
        Знаходить моменти в транскрипті де варто додати emoji reactions

        Args:
            transcript: Транскрипт з timestamps [{'text': ..., 'start': ..., 'end': ...}]
            min_intensity: Мінімальна інтенсивність sentiment для emoji (0.0-1.0)

        Returns:
            Список моментів: [{'timestamp': float, 'emoji': str, 'text': str, 'intensity': float}]
        """
        moments = []

        for segment in transcript:
            text = segment.get('text', '')
            if not text:
                continue

            # Аналізуємо sentiment
            sentiment = self.analyze_text_sentiment(text)
            intensity = abs(sentiment['compound'])

            # Якщо інтенсивність достатня - додаємо момент
            if intensity >= min_intensity:
                emojis = self.get_emoji_for_text(text, top_n=1)
                if emojis:
                    moments.append({
                        'timestamp': segment.get('start', 0),
                        'emoji': emojis[0],
                        'text': text,
                        'intensity': intensity,
                        'sentiment': sentiment['category']
                    })

        return moments

    def detect_emotion_type(self, text: str) -> str:
        """
        Визначає конкретний тип емоції (не просто positive/negative)

        Returns:
            'excitement' | 'joy' | 'surprise' | 'anger' | 'sadness' | 'fear' | 'neutral'
        """
        text_lower = text.lower()

        # Патерни для різних емоцій
        emotion_patterns = {
            'excitement': ['amazing', 'incredible', 'awesome', 'fire', 'boom', 'yes', '!!!',
                          'неймовірно', 'круто', 'вау'],
            'surprise': ['wow', 'omg', 'wtf', 'shocking', 'unbelievable', 'mind-blowing',
                        'шокуючий', 'несподіванка'],
            'joy': ['happy', 'love', 'laugh', 'fun', 'smile', 'щасливий', 'радість', 'любов'],
            'anger': ['angry', 'hate', 'mad', 'furious', 'злий', 'ненависть'],
            'sadness': ['sad', 'cry', 'depressed', 'lonely', 'сумний', 'плакати'],
            'fear': ['scared', 'afraid', 'terrified', 'nervous', 'страх', 'боятися'],
        }

        # Рахуємо match для кожної емоції
        emotion_scores = {}
        for emotion, patterns in emotion_patterns.items():
            score = sum(1 for pattern in patterns if pattern in text_lower)
            if score > 0:
                emotion_scores[emotion] = score

        if not emotion_scores:
            return 'neutral'

        # Повертаємо емоцію з найбільшим score
        return max(emotion_scores, key=emotion_scores.get)

    def get_emoji_by_emotion(self, emotion: str) -> str:
        """
        Повертає емоджі для конкретної емоції
        """
        emotion_emoji = {
            'excitement': '🔥',
            'joy': '😊',
            'surprise': '😱',
            'anger': '😠',
            'sadness': '😢',
            'fear': '😰',
            'neutral': '💭'
        }
        return emotion_emoji.get(emotion, '👀')

    def analyze_segment_for_virality(self, text: str) -> Dict:
        """
        Комплексний аналіз сегменту для вірального потенціалу

        Returns:
            {
                'sentiment': {...},
                'emotion': str,
                'emojis': [str],
                'keyword_matches': [str],
                'virality_score': float  # 0-10
            }
        """
        sentiment = self.analyze_text_sentiment(text)
        emotion = self.detect_emotion_type(text)
        emojis = self.get_emoji_for_text(text, top_n=3)

        # Знаходимо matched keywords
        text_lower = text.lower()
        keyword_matches = [
            keyword for keyword in self.keyword_emoji_map.keys()
            if keyword in text_lower
        ]

        # Рахуємо virality score
        # Базується на: інтенсивності sentiment, кількості keywords, емоційному типі
        base_score = abs(sentiment['compound']) * 5  # 0-5
        keyword_bonus = min(len(keyword_matches) * 0.5, 3)  # до +3
        emotion_bonus = 2 if emotion in ['excitement', 'surprise'] else 0  # до +2

        virality_score = min(base_score + keyword_bonus + emotion_bonus, 10)

        return {
            'sentiment': sentiment,
            'emotion': emotion,
            'emojis': emojis,
            'keyword_matches': keyword_matches,
            'virality_score': round(virality_score, 2)
        }


# Глобальний instance для зручності
_analyzer = None

def get_analyzer() -> SentimentAnalyzer:
    """Singleton pattern - повертає глобальний analyzer"""
    global _analyzer
    if _analyzer is None:
        _analyzer = SentimentAnalyzer()
    return _analyzer


# ========================
# HELPER FUNCTIONS
# ========================

def get_emoji_for_text(text: str, top_n: int = 1) -> List[str]:
    """
    Швидка функція для отримання емоджі з тексту

    Usage:
        >>> emoji = get_emoji_for_text("This is amazing!")[0]
        >>> print(emoji)  # 🤩
    """
    analyzer = get_analyzer()
    return analyzer.get_emoji_for_text(text, top_n)


def analyze_virality(text: str) -> Dict:
    """
    Швидка функція для аналізу вірального потенціалу

    Usage:
        >>> result = analyze_virality("This secret trick will blow your mind!")
        >>> print(result['virality_score'])  # 8.5
        >>> print(result['emojis'])  # ['🔥', '🤯', '💡']
    """
    analyzer = get_analyzer()
    return analyzer.analyze_segment_for_virality(text)


if __name__ == "__main__":
    print("🧠 Sentiment Analyzer")
    print("=" * 60)

    # Test cases
    test_texts = [
        "This is absolutely mind-blowing! You won't believe this!",
        "I made $10,000 with this secret money hack",
        "Warning: Don't make this mistake!",
        "This is sad and disappointing",
        "Це неймовірно круто! Супер результат! 🔥",
    ]

    analyzer = get_analyzer()

    for text in test_texts:
        print(f"\n📝 Text: {text}")
        result = analyzer.analyze_segment_for_virality(text)
        print(f"   Emotion: {result['emotion']}")
        print(f"   Emojis: {' '.join(result['emojis'])}")
        print(f"   Virality Score: {result['virality_score']}/10")
        print(f"   Keywords: {', '.join(result['keyword_matches']) if result['keyword_matches'] else 'None'}")
