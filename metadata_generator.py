"""
Metadata Generator - Автоматична генерація метаданих для соцмереж

Генерує заголовки, описи, хештеги та інші метадані для оптимізації
контенту під різні платформи.
"""

import json
from typing import Dict, List, Optional
from pathlib import Path
from termcolor import cprint
from model_factory import get_model


class MetadataGenerator:
    """Генератор метаданих для відео контенту"""

    # Trending hashtags для кожної платформи (оновлюються періодично)
    TRENDING_HASHTAGS = {
        'tiktok': ['#fyp', '#foryou', '#foryoupage', '#viral', '#trending'],
        'youtube': ['#shorts', '#youtubeshorts', '#viral', '#trending'],
        'instagram': ['#reels', '#reelsinstagram', '#viral', '#explore', '#trending'],
        'facebook': ['#reels', '#fbreels', '#viral'],
        'all': ['#viral', '#trending']
    }

    # Шаблони заголовків
    TITLE_TEMPLATES = {
        'question': "{topic} - Did You Know This?",
        'how_to': "How To {action} in {time} Seconds",
        'secret': "The Secret {topic} Nobody Tells You",
        'mistake': "Don't Make This {topic} Mistake!",
        'shocking': "{number} Shocking Facts About {topic}",
        'ultimate': "The Ultimate {topic} Guide",
    }

    def __init__(self, model_type: str = "gemini", model_name: str = "gemini-2.5-flash"):
        """
        Ініціалізація MetadataGenerator

        Args:
            model_type: Тип AI моделі (gemini)
            model_name: Конкретна модель
        """
        self.model = get_model(model_type, model_name)
        cprint("📋 MetadataGenerator initialized!", "green")

    def generate_title(
        self,
        transcript: str,
        clip_info: Dict,
        platform: str = "all",
        max_length: int = 100
    ) -> str:
        """
        Генерує привабливий заголовок

        Args:
            transcript: Транскрипт відео
            clip_info: Інформація про кліп (з ContentAnalyzer)
            platform: Цільова платформа
            max_length: Максимальна довжина заголовка

        Returns:
            Згенерований заголовок
        """
        # Якщо є AI-згенерований title з ContentAnalyzer, використаємо його
        if clip_info.get('title'):
            return clip_info['title'][:max_length]

        # Інакше генеруємо через AI
        prompt = f"""Generate a catchy, click-worthy title for this video clip.

TRANSCRIPT EXCERPT:
{transcript[:500]}

PLATFORM: {platform.upper()}

REQUIREMENTS:
- Maximum {max_length} characters
- Start with a hook (question, number, or power word)
- Include emotional trigger words
- SEO-optimized for {platform}
- No emojis in the title

EXAMPLES:
- "This Changed Everything I Knew About [Topic]"
- "Watch This Before You [Action]"
- "The [Number] Secrets to [Goal]"

Your title:"""

        try:
            response = self.model.generate_response(
                system_prompt="You are an expert in viral content titles.",
                user_content=prompt,
                temperature=0.7
            )
            title = response.strip().strip('"').strip("'")
            return title[:max_length]

        except Exception as e:
            cprint(f"⚠️ Error generating title: {e}", "yellow")
            # Fallback до шаблону
            return "Amazing Video You Need To See"

    def generate_description(
        self,
        transcript: str,
        clip_info: Dict,
        platform: str = "all",
        include_cta: bool = True
    ) -> str:
        """
        Генерує оптимізований опис

        Args:
            transcript: Транскрипт відео
            clip_info: Інформація про кліп
            platform: Цільова платформа
            include_cta: Чи включати call-to-action

        Returns:
            Згенерований опис
        """
        prompt = f"""Create an engaging video description optimized for {platform.upper()}.

TRANSCRIPT EXCERPT:
{transcript[:800]}

CLIP TYPE: {clip_info.get('hook_type', 'general')}
CLIP SCORE: {clip_info.get('score', 0)}/50

REQUIREMENTS:
- 2-3 short paragraphs
- Hook in first line (value proposition)
- Include relevant keywords naturally
- Conversational tone
- Platform: {platform}
{"- End with strong CTA (Follow for more, Like if you agree, etc.)" if include_cta else ""}

Your description:"""

        try:
            response = self.model.generate_response(
                system_prompt="You are an expert in social media content optimization.",
                user_content=prompt,
                temperature=0.6
            )
            return response.strip()

        except Exception as e:
            cprint(f"⚠️ Error generating description: {e}", "yellow")
            return "Check out this amazing content!"

    def generate_hashtags(
        self,
        transcript: str,
        clip_info: Dict,
        platform: str = "all",
        num_hashtags: int = 10
    ) -> List[str]:
        """
        Генерує релевантні хештеги

        Args:
            transcript: Транскрипт відео
            clip_info: Інформація про кліп
            platform: Цільова платформа
            num_hashtags: Кількість хештегів

        Returns:
            Список хештегів
        """
        # Початкові trending хештеги для платформи
        hashtags = self.TRENDING_HASHTAGS.get(platform, self.TRENDING_HASHTAGS['all']).copy()

        # Генеруємо нішеві хештеги через AI
        prompt = f"""Generate {num_hashtags - len(hashtags)} relevant hashtags for this video.

TRANSCRIPT EXCERPT:
{transcript[:500]}

PLATFORM: {platform.upper()}
CONTENT TYPE: {clip_info.get('hook_type', 'general')}

REQUIREMENTS:
- Mix of broad and niche hashtags
- Relevant to the content topic
- Optimized for discoverability on {platform}
- No spaces, all lowercase
- Start each with #

Already using: {', '.join(hashtags)}

Return ONLY a comma-separated list of new hashtags.

Your hashtags:"""

        try:
            response = self.model.generate_response(
                system_prompt="You are a social media hashtag expert.",
                user_content=prompt,
                temperature=0.5
            )

            # Parse відповідь
            new_tags = [
                tag.strip().lower()
                for tag in response.replace('\n', ',').split(',')
                if tag.strip().startswith('#')
            ]

            # Додаємо нові теги до списку
            hashtags.extend(new_tags[:num_hashtags - len(hashtags)])

            # Обмежуємо до потрібної кількості
            return hashtags[:num_hashtags]

        except Exception as e:
            cprint(f"⚠️ Error generating hashtags: {e}", "yellow")
            return hashtags

    def generate_cta(
        self,
        clip_info: Dict,
        platform: str = "all",
        cta_type: str = "auto"
    ) -> str:
        """
        Генерує call-to-action

        Args:
            clip_info: Інформація про кліп
            platform: Цільова платформа
            cta_type: Тип CTA ('follow', 'like', 'comment', 'share', 'auto')

        Returns:
            CTA текст
        """
        # Якщо є AI-згенерований CTA, використаємо його
        if clip_info.get('cta') and cta_type == 'auto':
            return clip_info['cta']

        # Платформо-специфічні CTA
        platform_ctas = {
            'tiktok': {
                'follow': "Follow for Part 2! 👆",
                'like': "Double tap if you agree! ❤️",
                'comment': "Drop your thoughts in the comments! 💬",
                'share': "Send this to someone who needs to see it! 📤"
            },
            'youtube': {
                'follow': "Subscribe for more like this!",
                'like': "Like this video if it helped!",
                'comment': "Let me know what you think in the comments!",
                'share': "Share this with someone who needs to see it!"
            },
            'instagram': {
                'follow': "Follow for daily tips! 📲",
                'like': "Like if this resonates with you! ❤️",
                'comment': "Comment your thoughts below! 👇",
                'share': "Tag someone who needs this! 📍"
            }
        }

        if cta_type == 'auto':
            # Вибираємо CTA на основі score кліпа
            score = clip_info.get('score', 0)
            if score > 40:
                cta_type = 'share'  # Високий score - просимо поділитися
            elif score > 30:
                cta_type = 'like'
            else:
                cta_type = 'follow'

        platform_dict = platform_ctas.get(platform, platform_ctas['tiktok'])
        return platform_dict.get(cta_type, "Thanks for watching!")

    def generate_full_metadata(
        self,
        transcript: str,
        clip_info: Dict,
        platform: str = "all",
        output_path: Optional[str] = None
    ) -> Dict:
        """
        Генерує всі метадані для кліпа

        Args:
            transcript: Транскрипт відео
            clip_info: Інформація про кліп
            platform: Цільова платформа
            output_path: Шлях для збереження метаданих (опціонально)

        Returns:
            Словник з усіма метаданими
        """
        cprint(f"\n📋 Generating full metadata for {platform}...", "cyan")

        metadata = {
            'title': self.generate_title(transcript, clip_info, platform),
            'description': self.generate_description(transcript, clip_info, platform),
            'hashtags': self.generate_hashtags(transcript, clip_info, platform),
            'cta': self.generate_cta(clip_info, platform),
            'platform': platform,
            'clip_info': {
                'score': clip_info.get('score', 0),
                'hook_type': clip_info.get('hook_type', 'unknown'),
                'duration': clip_info.get('end_time', 0) - clip_info.get('start_time', 0)
            }
        }

        # Виводимо результат
        cprint(f"\n✅ Metadata generated!", "green")
        cprint(f"📌 Title: {metadata['title']}", "cyan")
        cprint(f"📝 Hashtags: {' '.join(metadata['hashtags'][:5])}...", "cyan")
        cprint(f"🎯 CTA: {metadata['cta']}", "cyan")

        # Зберігаємо в JSON якщо вказано шлях
        if output_path:
            try:
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(metadata, f, indent=2, ensure_ascii=False)
                cprint(f"💾 Metadata saved to {output_path}", "green")
            except Exception as e:
                cprint(f"⚠️ Could not save metadata: {e}", "yellow")

        return metadata

    def generate_posting_schedule(
        self,
        platform: str = "all",
        timezone: str = "UTC"
    ) -> Dict:
        """
        Рекомендує оптимальний час для постингу

        Args:
            platform: Цільова платформа
            timezone: Часовий пояс

        Returns:
            Словник з рекомендаціями
        """
        # Best times based on platform analytics research
        best_times = {
            'tiktok': {
                'weekdays': ['9AM-12PM', '7PM-11PM'],
                'weekend': ['9AM-1PM', '7PM-11PM'],
                'peak_day': 'Tuesday'
            },
            'youtube': {
                'weekdays': ['2PM-4PM', '6PM-9PM'],
                'weekend': ['9AM-11AM', '5PM-9PM'],
                'peak_day': 'Friday'
            },
            'instagram': {
                'weekdays': ['11AM-1PM', '7PM-9PM'],
                'weekend': ['10AM-1PM', '7PM-9PM'],
                'peak_day': 'Wednesday'
            },
            'facebook': {
                'weekdays': ['1PM-3PM', '7PM-9PM'],
                'weekend': ['12PM-2PM', '7PM-9PM'],
                'peak_day': 'Thursday'
            }
        }

        schedule = best_times.get(platform, best_times['tiktok'])
        schedule['timezone'] = timezone

        return schedule


# ========================
# ДОПОМІЖНІ ФУНКЦІЇ
# ========================

def format_metadata_for_platform(metadata: Dict, platform: str) -> str:
    """
    Форматує метадані для копіювання в певну платформу

    Args:
        metadata: Словник метаданих
        platform: Цільова платформа

    Returns:
        Відформатований текст готовий до копіювання
    """
    if platform == 'youtube':
        # YouTube формат: Title | Description | Tags
        return f"""TITLE:
{metadata['title']}

DESCRIPTION:
{metadata['description']}

{metadata['cta']}

TAGS:
{', '.join([tag.replace('#', '') for tag in metadata['hashtags']])}
"""

    elif platform in ['tiktok', 'instagram']:
        # TikTok/IG формат: Combined
        return f"""{metadata['title']}

{metadata['description']}

{' '.join(metadata['hashtags'])}

{metadata['cta']}
"""

    else:
        # Generic формат
        return f"""{metadata['title']}

{metadata['description']}

{' '.join(metadata['hashtags'])}

{metadata['cta']}
"""


if __name__ == "__main__":
    print("📋 Metadata Generator Test")
    print("=" * 50)

    # Тестові дані
    test_transcript = """
    In this video, I'm going to show you the secret technique that nobody talks about.
    This changed everything for me, and I want to share it with you.
    Most people make this critical mistake, but you won't after watching this.
    """

    test_clip_info = {
        'title': 'The Secret Nobody Tells You',
        'score': 42,
        'hook_type': 'secret',
        'start_time': 0,
        'end_time': 30,
        'cta': 'Follow for Part 2!'
    }

    generator = MetadataGenerator()

    # Генеруємо метадані
    metadata = generator.generate_full_metadata(
        transcript=test_transcript,
        clip_info=test_clip_info,
        platform='tiktok'
    )

    print("\n" + "=" * 50)
    print("FORMATTED FOR POSTING:")
    print("=" * 50)
    print(format_metadata_for_platform(metadata, 'tiktok'))
