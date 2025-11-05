"""
Subtitles Configuration
Налаштування субтитрів для відео
"""

# ============================================================================
# ОСНОВНІ НАЛАШТУВАННЯ
# ============================================================================

# Чи додавати субтитри взагалі
ENABLE_SUBTITLES = True

# Чи додавати анімацію (karaoke-style підсвічування слів)
ENABLE_ANIMATION = True

# Чи додавати субтитри на голосове інтро
SUBTITLES_ON_INTRO = True

# ============================================================================
# HOOK SYSTEM (Перші 3 секунди - Pattern Interrupt)
# ============================================================================

# Чи показувати AI-generated hook в перші 2-3 секунди (БЕЗ voice intro)
ENABLE_HOOK_SUBTITLE = False  # Вимкнено

# Тривалість показу hook (секунди)
HOOK_DISPLAY_DURATION = 2.5

# Стиль hook субтитрів (більший та яскравіший за звичайні)
HOOK_FONT_SIZE = 75  # Більший розмір для привернення уваги
HOOK_TEXT_COLOR = 'white'
HOOK_HIGHLIGHT_COLOR = 'yellow'  # Або 'red' для агресивнішого стилю
HOOK_STROKE_WIDTH = 4
HOOK_POSITION = 'center'  # 'top', 'center', 'bottom'

# Power Words список (підсвічуються окремо)
POWER_WORDS = [
    'secret', 'shocking', 'never', 'always', 'must', 'warning',
    'mistake', 'discover', 'reveal', 'crazy', 'insane', 'amazing',
    'incredible', 'exposed', 'truth', 'hidden', 'banned'
]

# Power Word styling (застосовується до слів з POWER_WORDS)
POWER_WORD_SCALE = 1.3  # Розмір множника (1.3 = на 30% більше)
POWER_WORD_COLOR = 'red'  # Колір для power words

# ============================================================================
# FLASH EFFECT (Pattern Interrupt)
# ============================================================================

# Чи додавати білий flash на початку відео (зупиняє скрол)
ENABLE_FLASH_EFFECT = True

# Час flash (секунди від початку)
FLASH_TIME = 0.1

# Тривалість flash (секунди)
FLASH_DURATION = 0.1

# Колір flash (білий за замовчуванням)
FLASH_COLOR = (255, 255, 255)  # RGB: білий

# ============================================================================
# ШРИФТ
# ============================================================================

FONT_FAMILY = 'Arial'  # Arial, Helvetica, Impact, Courier, Times-New-Roman
FONT_SIZE = 50  # Розмір шрифту в пікселях
FONT_WEIGHT = 'bold'  # 'normal' або 'bold'

# ============================================================================
# КОЛЬОРИ
# ============================================================================

# Колір тексту (до підсвічування)
TEXT_COLOR = 'white'

# Колір підсвіченого тексту (як маркером)
HIGHLIGHT_COLOR = 'yellow'  # yellow, orange, lime, cyan, magenta

# Колір обводки (stroke)
STROKE_COLOR = 'black'
STROKE_WIDTH = 0  # Вимкнено обводку (тестування)

# Прозорість (0.0 - повністю прозорий, 1.0 - непрозорий)
TEXT_OPACITY = 1.0

# ============================================================================
# ПОЗИЦІЯ НА ЕКРАНІ
# ============================================================================

# Preset позиції: 'top', 'center', 'bottom', 'custom'
POSITION_PRESET = 'bottom'

# Якщо POSITION_PRESET = 'custom', використовуйте ці значення:
# CUSTOM_POSITION = ('center', 100)  # (horizontal, vertical) в пікселях від краю
# horizontal: 'left', 'center', 'right' або число
# vertical: 'top', 'center', 'bottom' або число

# Відступи від країв (в пікселях)
MARGIN_TOP = 100
MARGIN_BOTTOM = 100
MARGIN_LEFT = 50
MARGIN_RIGHT = 50

# ============================================================================
# РОЗМІРИ ТА РОЗТАШУВАННЯ
# ============================================================================

# Максимальна ширина тексту (в пікселях, або None для авто)
MAX_WIDTH = 1000

# Вирівнювання тексту ('left', 'center', 'right')
TEXT_ALIGN = 'center'

# Кількість рядків одночасно (1-3)
MAX_LINES = 2

# Міжрядковий інтервал
LINE_SPACING = 1.2

# ============================================================================
# АНІМАЦІЯ
# ============================================================================

# Стиль анімації: 'word' (по словам) або 'character' (по буквам)
ANIMATION_STYLE = 'word'

# Швидкість анімації (секунди на слово/букву)
ANIMATION_SPEED = 0.3

# Ефект появи: 'fade' (плавно), 'instant' (миттєво), 'slide' (з боку)
APPEAR_EFFECT = 'fade'

# Тривалість ефекту появи (секунди)
APPEAR_DURATION = 0.2

# Стиль візуальних ефектів (NEW!)
# Options: 'typewriter', 'karaoke', 'pop_in', 'bounce', 'wave'
SUBTITLE_STYLE = 'karaoke'  # Рекомендовано 'karaoke' для найкращої engagement

# Візуальні hooks (NEW!)
ENABLE_COUNTDOWN_HOOK = False  # Countdown на початку відео
ENABLE_PROGRESS_BAR = True     # Progress bar вгорі (для вірусності)
ENABLE_EMOJI_REACTIONS = True  # Emoji reactions в ключові моменти (для вірусності)
ENABLE_THUMBNAIL_GENERATION = True  # Автоматична генерація thumbnails
ENABLE_BACKGROUND_MUSIC = True      # Фонова музика на основі mood

# TIER 2: Dynamic Text Effects
ENABLE_DYNAMIC_TEXT_EFFECTS = True  # Pulse, color flash, shake effects для power words

# TIER 2: Mid-Roll Hooks
ENABLE_MID_ROLL_HOOKS = True  # "Coming up", "Wait for it", "Best part" hooks для retention

# TIER 2: Pacing Analysis
ENABLE_PACING_ANALYSIS = True  # Energy detection, speed ramping, zoom cuts, B-roll suggestions

# TIER 2: Platform-Specific Duration Optimization
ENABLE_PLATFORM_OPTIMIZATION = True  # Auto-adjust clip duration based on target platform
TARGET_PLATFORM = 'youtube_shorts'  # 'tiktok', 'youtube_shorts', 'instagram', 'facebook', 'all'

# Platform duration rules (min, max) in seconds
PLATFORM_DURATION_RULES = {
    'tiktok': (7, 15),          # Short, punchy clips with multi-part support
    'youtube_shorts': (30, 60),  # Full-length viral moments
    'instagram': (15, 30),       # Trim to core viral content
    'facebook': (15, 45),        # Moderate length clips
    'all': (15, 60)              # Universal format (compromise)
}

# Налаштування фонової музики
BACKGROUND_MUSIC_MODE = 'auto'  # 'auto' (на основі sentiment), 'upbeat', 'chill', 'epic', 'funny', 'off'
BACKGROUND_MUSIC_VOLUME = 0.05  # Гучність музики (0.0 - 1.0), рекомендовано 0.05 (5%)

# ============================================================================
# ПЕРЕКЛАД СУБТИТРІВ (AI Translation)
# ============================================================================

# Чи вмикати переклад субтитрів
ENABLE_TRANSLATION = True  # За замовчуванням вимкнено (використовує оригінальну мову)

# Цільова мова для перекладу
# 'original' - не перекладати
# 'uk' - українська, 'en' - англійська, 'pl' - польська, 'ru' - російська
# 'es' - іспанська, 'de' - німецька, 'fr' - французька, 'cs' - чеська
TRANSLATION_TARGET_LANGUAGE = 'uk'

# Модель AI для перекладу
# 'claude-haiku' (швидко + дешево), 'claude-sonnet' (якісніше), 'gemini' (альтернатива)
TRANSLATION_MODEL = 'claude-haiku'

# Автоматичне визначення мови оригіналу
AUTO_DETECT_SOURCE_LANGUAGE = True

# Зберігати оригінальний transcript (поряд з перекладеним)
KEEP_ORIGINAL_TRANSCRIPT = True

# ============================================================================
# ТІНЬ ТА ЕФЕКТИ
# ============================================================================

# Чи додавати тінь
ENABLE_SHADOW = False  # Вимкнено для чистого karaoke стилю

# Налаштування тіні
SHADOW_OFFSET_X = 2  # Зміщення тіні по X
SHADOW_OFFSET_Y = 2  # Зміщення тіні по Y
SHADOW_BLUR = 5      # Розмиття тіні
SHADOW_COLOR = 'rgba(0,0,0,0.8)'

# Чи додавати фон під текст
ENABLE_BACKGROUND = False

# Колір фону під текстом
BACKGROUND_COLOR = 'rgba(0,0,0,0.5)'  # Напівпрозорий чорний
BACKGROUND_PADDING = 10  # Відступ фону від тексту

# ============================================================================
# PRESETS (ШВИДКІ НАЛАШТУВАННЯ)
# ============================================================================

PRESETS = {
    'tiktok': {
        'POSITION_PRESET': 'center',
        'FONT_SIZE': 80,
        'TEXT_COLOR': 'white',
        'HIGHLIGHT_COLOR': 'yellow',
        'STROKE_WIDTH': 4,
        'ENABLE_ANIMATION': True,
        'MAX_LINES': 2,
        'ENABLE_SHADOW': True
    },
    'youtube_shorts': {
        'POSITION_PRESET': 'bottom',
        'FONT_SIZE': 70,
        'TEXT_COLOR': 'white',
        'HIGHLIGHT_COLOR': 'yellow',
        'STROKE_WIDTH': 3,
        'ENABLE_ANIMATION': True,
        'MAX_LINES': 2,
        'MARGIN_BOTTOM': 150
    },
    'instagram_reels': {
        'POSITION_PRESET': 'center',
        'FONT_SIZE': 75,
        'TEXT_COLOR': 'white',
        'HIGHLIGHT_COLOR': 'orange',
        'STROKE_WIDTH': 3,
        'ENABLE_ANIMATION': True,
        'MAX_LINES': 1,
        'ENABLE_BACKGROUND': True
    },
    'minimal': {
        'POSITION_PRESET': 'bottom',
        'FONT_SIZE': 60,
        'TEXT_COLOR': 'white',
        'HIGHLIGHT_COLOR': 'white',
        'STROKE_WIDTH': 2,
        'ENABLE_ANIMATION': False,
        'ENABLE_SHADOW': False,
        'ENABLE_BACKGROUND': False
    },
    'facebook_reels': {
        'POSITION_PRESET': 'bottom',
        'FONT_SIZE': 75,
        'TEXT_COLOR': 'white',
        'HIGHLIGHT_COLOR': 'cyan',
        'STROKE_WIDTH': 3,
        'ENABLE_ANIMATION': True,
        'MAX_LINES': 2,
        'SUBTITLE_STYLE': 'pop_in'
    },
    'linkedin': {
        'POSITION_PRESET': 'bottom',
        'FONT_SIZE': 65,
        'TEXT_COLOR': 'white',
        'HIGHLIGHT_COLOR': '#0077B5',  # LinkedIn blue
        'STROKE_WIDTH': 2,
        'ENABLE_ANIMATION': True,
        'MAX_LINES': 2,
        'ENABLE_BACKGROUND': True,
        'SUBTITLE_STYLE': 'typewriter'
    },
    'viral_max': {
        # Максимальна вірусність - всі ефекти увімкнені
        'POSITION_PRESET': 'center',
        'FONT_SIZE': 85,
        'TEXT_COLOR': 'white',
        'HIGHLIGHT_COLOR': 'yellow',
        'STROKE_WIDTH': 4,
        'ENABLE_ANIMATION': True,
        'MAX_LINES': 2,
        'ENABLE_SHADOW': False,         # ❌ Без тіні (видалено)
        'SUBTITLE_STYLE': 'karaoke',    # ✅ Простий karaoke стиль
        'ENABLE_EMOJI_REACTIONS': True,      # ✅ Emoji на ключові слова
        'ENABLE_PROGRESS_BAR': True,         # ✅ Progress bar вгорі
        'ENABLE_THUMBNAIL_GENERATION': True, # ✅ Автоматичні thumbnails
        'ENABLE_BACKGROUND_MUSIC': True,     # ✅ Фонова музика
        'BACKGROUND_MUSIC_MODE': 'auto',     # ✅ Автоматичний вибір на основі sentiment
        'BACKGROUND_MUSIC_VOLUME': 0.05      # ✅ 5% гучності
    }
}

# Активний preset (або None для ручних налаштувань)
ACTIVE_PRESET = 'viral_max'

# ============================================================================
# ФУНКЦІЯ ДЛЯ ОТРИМАННЯ ПОЗИЦІЇ
# ============================================================================

def get_position(video_width=1080, video_height=1920):
    """
    Повертає позицію субтитрів на основі preset або custom налаштувань

    Returns:
        tuple: (horizontal, vertical) позиція для moviepy
    """
    preset = POSITION_PRESET

    if preset == 'top':
        return ('center', MARGIN_TOP)
    elif preset == 'center':
        return ('center', 'center')
    elif preset == 'bottom':
        return ('center', video_height - MARGIN_BOTTOM)
    elif preset == 'custom':
        return CUSTOM_POSITION if 'CUSTOM_POSITION' in globals() else ('center', 'center')
    else:
        return ('center', video_height - MARGIN_BOTTOM)

# ============================================================================
# ФУНКЦІЯ ДЛЯ ЗАСТОСУВАННЯ PRESET
# ============================================================================

def apply_preset(preset_name):
    """
    Застосовує preset налаштування

    Args:
        preset_name: Назва preset ('tiktok', 'youtube_shorts', 'instagram_reels', 'minimal')
    """
    if preset_name not in PRESETS:
        print(f"⚠️ Preset '{preset_name}' не знайдено. Доступні: {list(PRESETS.keys())}")
        return

    preset = PRESETS[preset_name]

    # Оновлюємо глобальні змінні
    globals().update(preset)

    print(f"✅ Застосовано preset: {preset_name}")

# ============================================================================
# ІНІЦІАЛІЗАЦІЯ
# ============================================================================

# Автоматично застосувати активний preset при імпорті
if ACTIVE_PRESET:
    apply_preset(ACTIVE_PRESET)
