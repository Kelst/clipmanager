"""
Animated Subtitles Module
Модуль для створення анімованих субтитрів з karaoke-ефектом
"""

import json
from pathlib import Path
from moviepy import TextClip, CompositeVideoClip
import subtitles_config as config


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


def create_karaoke_subtitle_clip(words_group, start_time, duration, video_width, video_height):
    """
    Створює один subtitle clip з karaoke-ефектом (підсвічування слів)

    Args:
        words_group: Список слів які показуються разом
        start_time: Час початку показу субтитру
        duration: Тривалість показу
        video_width: Ширина відео
        video_height: Висота відео

    Returns:
        list: Список TextClip об'єктів для композиції
    """
    clips = []

    # Формуємо повний текст
    full_text = ' '.join([w['word'] for w in words_group])

    # Позиція субтитру
    position = config.get_position(video_width, video_height)

    # Створюємо базовий (білий) текст
    base_clip = TextClip(
        text=full_text,
        font=config.FONT_FAMILY,
        font_size=config.FONT_SIZE,
        color=config.TEXT_COLOR,
        stroke_color=config.STROKE_COLOR,
        stroke_width=config.STROKE_WIDTH,
        method='caption',
        size=(config.MAX_WIDTH or video_width - 100, None)
    )

    base_clip = base_clip.with_position(position)
    base_clip = base_clip.with_start(start_time)
    base_clip = base_clip.with_duration(duration)

    clips.append(base_clip)

    # Для кожного слова створюємо підсвічений клип
    if config.ENABLE_ANIMATION:
        for i, word_info in enumerate(words_group):
            word = word_info['word']
            word_start = word_info['start']
            word_end = word_info['end']

            # Текст до поточного слова (невидимий, для позиціювання)
            prefix = ' '.join([w['word'] for w in words_group[:i]])

            # Поточне слово (підсвічене)
            highlighted_word = word

            # Текст після поточного слова (невидимий)
            suffix = ' '.join([w['word'] for w in words_group[i+1:]])

            # Формуємо повний текст з підсвіченням
            if prefix and suffix:
                display_text = f"{prefix} {highlighted_word} {suffix}"
            elif prefix:
                display_text = f"{prefix} {highlighted_word}"
            elif suffix:
                display_text = f"{highlighted_word} {suffix}"
            else:
                display_text = highlighted_word

            # Створюємо clip з підсвіченим словом
            # Використовуємо HTML-подібний підхід з різними кольорами
            try:
                # Простий варіант: створюємо окремий clip для підсвіченого слова
                highlighted_clip = TextClip(
                    text=highlighted_word,
                    font=config.FONT_FAMILY,
                    font_size=config.FONT_SIZE,
                    color=config.HIGHLIGHT_COLOR,
                    stroke_color=config.STROKE_COLOR,
                    stroke_width=config.STROKE_WIDTH,
                    method='label'
                )

                # Позиціонуємо підсвічене слово
                # Це складно без точних метрик шрифту, тому використаємо простий підхід
                highlighted_clip = highlighted_clip.with_position(position)
                highlighted_clip = highlighted_clip.with_start(word_start)
                highlighted_clip = highlighted_clip.with_duration(word_end - word_start)
                highlighted_clip = highlighted_clip.with_opacity(0.0)  # Тимчасово приховано

                # TODO: Додати правильне позиціонування підсвіченого слова

            except Exception as e:
                print(f"⚠️ Помилка створення підсвіченого слова '{word}': {e}")
                continue

    return clips


def create_simple_animated_subtitles(words_timeline, video_width, video_height, clip_duration):
    """
    Створює прості анімовані субтитри (слова підсвічуються по одному)

    Args:
        words_timeline: Список слів з timing
        video_width: Ширина відео
        video_height: Висота відео
        clip_duration: Тривалість кліпу

    Returns:
        list: Список subtitle clips
    """
    subtitle_clips = []

    if not words_timeline:
        return subtitle_clips

    # Групуємо слова в фрази для відображення
    max_words_per_line = 5  # Максимум слів в одному рядку
    current_group = []
    current_start = 0

    for i, word_info in enumerate(words_timeline):
        if not current_group:
            current_start = word_info['start']

        current_group.append(word_info)

        # Якщо набрали достатньо слів або це останнє слово
        if len(current_group) >= max_words_per_line or i == len(words_timeline) - 1:
            # Тривалість групи - від початку першого до кінця останнього слова
            group_end = current_group[-1]['end']
            group_duration = group_end - current_start
            position = config.get_position(video_width, video_height)

            # Створюємо фразу з анімацією
            full_text = ' '.join([w['word'] for w in current_group])

            if config.ENABLE_ANIMATION:
                # TYPEWRITER MODE: Текст з'являється поступово, наче його друкують
                # Кожне нове слово додається до попередніх

                for word_idx, word_info in enumerate(current_group):
                    word_start = word_info['start']
                    word_end = word_info['end']

                    # Формуємо текст: всі слова до поточного включно
                    typed_text = ' '.join([w['word'] for w in current_group[:word_idx + 1]])

                    # Створюємо clip з накопичувальним текстом
                    typed_clip = TextClip(
                        text=typed_text,
                        font=config.FONT_FAMILY,
                        font_size=config.FONT_SIZE,
                        color=config.HIGHLIGHT_COLOR,  # Поточне слово жовте
                        stroke_color=config.STROKE_COLOR,
                        stroke_width=config.STROKE_WIDTH,
                        method='caption',
                        size=(config.MAX_WIDTH or video_width - 100, None)
                    )
                    typed_clip = typed_clip.with_position(position)
                    typed_clip = typed_clip.with_start(word_start)

                    # Clip показується від початку поточного слова до кінця групи
                    # (або до початку наступного слова для плавності)
                    if word_idx < len(current_group) - 1:
                        # Показуємо до початку наступного слова
                        typed_clip = typed_clip.with_duration(current_group[word_idx + 1]['start'] - word_start)
                    else:
                        # Останнє слово - показуємо до кінця групи
                        typed_clip = typed_clip.with_duration(group_end - word_start)

                    subtitle_clips.append(typed_clip)
            else:
                # NO ANIMATION: просто білий текст
                base_clip = TextClip(
                    text=full_text,
                    font=config.FONT_FAMILY,
                    font_size=config.FONT_SIZE,
                    color=config.TEXT_COLOR,
                    stroke_color=config.STROKE_COLOR,
                    stroke_width=config.STROKE_WIDTH,
                    method='caption',
                    size=(config.MAX_WIDTH or video_width - 100, None)
                )
                base_clip = base_clip.with_position(position)
                base_clip = base_clip.with_start(current_start)
                base_clip = base_clip.with_duration(group_duration)
                subtitle_clips.append(base_clip)

            # Очищаємо групу для наступної ітерації
            current_group = []

    return subtitle_clips


def add_animated_subtitles(video, transcript_json_path, clip_start_time=0, intro_duration=0):
    """
    Додає анімовані субтитри до відео

    Args:
        video: VideoFileClip об'єкт
        transcript_json_path: Шлях до JSON з транскриптом
        clip_start_time: Початок кліпу в оригінальному відео
        intro_duration: Тривалість інтро (субтитри починаються після цього часу)

    Returns:
        CompositeVideoClip: Відео з субтитрами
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
            video.duration - intro_duration,  # Тільки тривалість основного відео (без інтро)
            intro_duration=intro_duration
        )

        if not words_timeline:
            print("⚠️ Не вдалося створити timeline для слів, субтитри не додані")
            return video

        print(f"📝 Створено timeline для {len(words_timeline)} слів")

        # Створюємо анімовані субтитри
        subtitle_clips = create_simple_animated_subtitles(
            words_timeline,
            video.w,
            video.h,
            video.duration
        )

        print(f"✅ Створено {len(subtitle_clips)} subtitle clips")

        # Композитуємо відео з субтитрами
        final_video = CompositeVideoClip([video] + subtitle_clips)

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

        # Створюємо анімовані субтитри для інтро
        subtitle_clips = create_simple_animated_subtitles(
            words_timeline,
            intro_video.w,
            intro_video.h,
            intro_video.duration
        )

        print(f"✅ Створено {len(subtitle_clips)} subtitle clips для інтро")

        # Композитуємо інтро з субтитрами
        final_intro = CompositeVideoClip([intro_video] + subtitle_clips)

        return final_intro

    except Exception as e:
        print(f"❌ Помилка додавання субтитрів до інтро: {e}")
        import traceback
        traceback.print_exc()
        return intro_video
