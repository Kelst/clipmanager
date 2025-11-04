"""
Music Manager - Автоматичний підбір фонової музики на основі mood контенту

Використовує sentiment analysis для визначення настрою відео та
автоматичного вибору найкращого треку з music_library.
"""

import os
import json
import random
from typing import List, Dict, Optional, Tuple
from pathlib import Path


class MusicManager:
    """
    Менеджер для управління музичною бібліотекою та автоматичного вибору треків
    """

    def __init__(self, library_path: str = "music_library"):
        """
        Ініціалізація manager

        Args:
            library_path: Шлях до папки з музикою
        """
        self.library_path = Path(library_path)
        self.metadata_path = self.library_path / "metadata.json"

        # Категорії музики
        self.categories = {
            'upbeat': self.library_path / 'upbeat',
            'chill': self.library_path / 'chill',
            'epic': self.library_path / 'epic',
            'funny': self.library_path / 'funny'
        }

        # Кешуємо список треків
        self._track_cache = {}
        self._scan_library()

    def _scan_library(self):
        """Сканує music_library та кешує доступні треки"""
        for category, path in self.categories.items():
            if path.exists():
                # Шукаємо MP3, WAV, M4A файли
                tracks = list(path.glob('*.mp3')) + list(path.glob('*.wav')) + list(path.glob('*.m4a'))
                self._track_cache[category] = [str(t) for t in tracks]
            else:
                self._track_cache[category] = []

    def get_available_tracks(self, category: Optional[str] = None) -> Dict[str, List[str]]:
        """
        Повертає список доступних треків

        Args:
            category: Конкретна категорія або None для всіх

        Returns:
            Dictionary: {category: [track_paths]}
        """
        if category:
            return {category: self._track_cache.get(category, [])}
        return self._track_cache

    def load_metadata(self) -> Dict:
        """Завантажує metadata з JSON файлу"""
        if self.metadata_path.exists():
            try:
                with open(self.metadata_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Error loading metadata: {e}")
                return {}
        return {}

    def get_track_info(self, track_path: str) -> Dict:
        """
        Отримує інформацію про трек з metadata

        Args:
            track_path: Шлях до треку

        Returns:
            Dict з інформацією про трек
        """
        metadata = self.load_metadata()

        # Нормалізуємо шлях для пошуку
        track_key = str(Path(track_path).relative_to(self.library_path))

        # Шукаємо в user_tracks або examples
        if track_key in metadata.get('user_tracks', {}):
            return metadata['user_tracks'][track_key]
        elif track_key in metadata.get('examples', {}):
            return metadata['examples'][track_key]

        # Fallback - базова інфо з назви файлу
        return {
            'name': Path(track_path).stem,
            'duration': None,
            'tags': []
        }

    def select_track_by_mood(self, mood_info: Dict, random_selection: bool = True) -> Optional[str]:
        """
        Вибирає трек на основі mood інформації

        Args:
            mood_info: Dictionary з інфо про mood:
                {
                    'overall_sentiment': 'positive' | 'negative' | 'neutral',
                    'dominant_emotion': 'excitement' | 'joy' | ...,
                    'avg_virality_score': float,
                    'top_keywords': [str]
                }
            random_selection: Якщо True - випадковий вибір з категорії,
                            якщо False - перший трек

        Returns:
            Шлях до вибраного треку або None
        """
        # 1. Визначаємо категорію на основі mood
        category = self._mood_to_category(mood_info)

        # 2. Отримуємо треки з категорії
        available_tracks = self._track_cache.get(category, [])

        if not available_tracks:
            # Fallback на інші категорії
            for fallback_cat in ['upbeat', 'chill', 'epic', 'funny']:
                available_tracks = self._track_cache.get(fallback_cat, [])
                if available_tracks:
                    print(f"⚠️  No tracks in '{category}', using '{fallback_cat}' instead")
                    break

        if not available_tracks:
            print("❌ No music tracks available in library!")
            return None

        # 3. Вибираємо трек
        if random_selection:
            selected = random.choice(available_tracks)
        else:
            selected = available_tracks[0]

        print(f"🎵 Selected: {Path(selected).name} (category: {category})")
        return selected

    def _mood_to_category(self, mood_info: Dict) -> str:
        """
        Конвертує mood інфо в music category

        Mapping logic:
        - excitement, surprise → upbeat
        - joy, positive → chill or upbeat (залежно від virality)
        - neutral → chill
        - sadness, fear → epic
        - keywords "funny", "laugh" → funny
        """
        dominant_emotion = mood_info.get('dominant_emotion', 'neutral')
        virality_score = mood_info.get('avg_virality_score', 5.0)
        keywords = mood_info.get('top_keywords', [])

        # Priority 1: Funny keywords
        funny_keywords = ['funny', 'laugh', 'joke', 'humor', 'comedy', 'смішно']
        if any(kw in keywords for kw in funny_keywords):
            return 'funny'

        # Priority 2: Emotion-based
        emotion_mapping = {
            'excitement': 'upbeat',
            'surprise': 'upbeat',
            'joy': 'upbeat' if virality_score >= 7 else 'chill',
            'neutral': 'chill',
            'sadness': 'epic',
            'fear': 'epic',
            'anger': 'epic'
        }

        category = emotion_mapping.get(dominant_emotion, 'chill')

        # Priority 3: High virality = upbeat
        if virality_score >= 8:
            category = 'upbeat'

        return category

    def get_random_track(self, category: Optional[str] = None) -> Optional[str]:
        """
        Повертає випадковий трек

        Args:
            category: Категорія або None для будь-якої

        Returns:
            Шлях до треку
        """
        if category and category in self._track_cache:
            tracks = self._track_cache[category]
        else:
            # Збираємо всі треки
            tracks = []
            for cat_tracks in self._track_cache.values():
                tracks.extend(cat_tracks)

        if not tracks:
            return None

        return random.choice(tracks)

    def list_all_tracks(self, show_details: bool = False):
        """
        Виводить список всіх доступних треків

        Args:
            show_details: Показувати детальну інфо з metadata
        """
        print("\n🎵 Music Library Contents:")
        print("=" * 60)

        total_tracks = 0
        for category, tracks in self._track_cache.items():
            count = len(tracks)
            total_tracks += count
            print(f"\n📁 {category.upper()}: {count} tracks")

            if show_details and count > 0:
                for track_path in tracks:
                    track_name = Path(track_path).name
                    info = self.get_track_info(track_path)
                    tags = ', '.join(info.get('tags', []))
                    print(f"   - {track_name}")
                    if tags:
                        print(f"     Tags: {tags}")

        print(f"\n{'='*60}")
        print(f"Total: {total_tracks} tracks")

        if total_tracks == 0:
            print("\n⚠️  No tracks found! See music_library/README.md for setup.")

    def has_tracks(self, category: Optional[str] = None) -> bool:
        """
        Перевіряє чи є доступні треки

        Args:
            category: Конкретна категорія або None для будь-якої

        Returns:
            True якщо є треки
        """
        if category:
            return len(self._track_cache.get(category, [])) > 0

        return sum(len(tracks) for tracks in self._track_cache.values()) > 0


# ========================
# HELPER FUNCTIONS
# ========================

def select_music_for_clip(transcript: List[Dict], library_path: str = "music_library") -> Optional[str]:
    """
    Швидка функція для вибору музики на основі транскрипту

    Args:
        transcript: Транскрипт відео
        library_path: Шлях до music library

    Returns:
        Шлях до вибраного треку або None

    Example:
        >>> track = select_music_for_clip(transcript)
        >>> if track:
        ...     add_background_music(video, track)
    """
    # Імпортуємо тут щоб уникнути circular imports
    try:
        from visual_effects import analyze_transcript_emotions
    except ImportError:
        print("⚠️  visual_effects not available")
        manager = MusicManager(library_path)
        return manager.get_random_track()

    # Аналізуємо емоції
    mood_info = analyze_transcript_emotions(transcript)

    # Вибираємо трек
    manager = MusicManager(library_path)
    return manager.select_track_by_mood(mood_info)


def get_music_for_mood(mood: str, library_path: str = "music_library") -> Optional[str]:
    """
    Швидка функція для вибору музики за mood

    Args:
        mood: 'upbeat' | 'chill' | 'epic' | 'funny'
        library_path: Шлях до music library

    Returns:
        Шлях до треку

    Example:
        >>> track = get_music_for_mood('upbeat')
    """
    manager = MusicManager(library_path)

    # Створюємо фейковий mood_info для mapping
    mood_mapping = {
        'upbeat': {'dominant_emotion': 'excitement', 'avg_virality_score': 8},
        'chill': {'dominant_emotion': 'neutral', 'avg_virality_score': 5},
        'epic': {'dominant_emotion': 'fear', 'avg_virality_score': 7},
        'funny': {'dominant_emotion': 'joy', 'top_keywords': ['funny']}
    }

    mood_info = mood_mapping.get(mood, mood_mapping['chill'])
    return manager.select_track_by_mood(mood_info)


if __name__ == "__main__":
    print("🎵 Music Manager")
    print("=" * 60)

    # Ініціалізуємо manager
    manager = MusicManager()

    # Показуємо доступні треки
    manager.list_all_tracks(show_details=True)

    # Тестовий mood
    print("\n\n🧪 Testing mood-based selection:")
    print("-" * 60)

    test_moods = [
        {
            'name': 'High Energy Excitement',
            'data': {
                'dominant_emotion': 'excitement',
                'overall_sentiment': 'very_positive',
                'avg_virality_score': 9.5,
                'top_keywords': ['amazing', 'incredible']
            }
        },
        {
            'name': 'Calm Informational',
            'data': {
                'dominant_emotion': 'neutral',
                'overall_sentiment': 'neutral',
                'avg_virality_score': 5.0,
                'top_keywords': ['learn', 'understand']
            }
        },
        {
            'name': 'Funny Content',
            'data': {
                'dominant_emotion': 'joy',
                'overall_sentiment': 'positive',
                'avg_virality_score': 7.5,
                'top_keywords': ['funny', 'laugh', 'hilarious']
            }
        }
    ]

    for test in test_moods:
        print(f"\n{test['name']}:")
        if manager.has_tracks():
            track = manager.select_track_by_mood(test['data'])
            if track:
                print(f"  ✅ Selected: {Path(track).name}")
        else:
            print("  ⚠️  No tracks available")
