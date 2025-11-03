# clipManager - AI Агент для Нарізання Відео

Автоматичний інструмент на базі AI для створення коротких кліпів з довгих відео з AI-згенерованими голосовими інтро.

## Що це таке?

**clipManager** - це AI-інструмент, який автоматично:
- Розділяє довгі відео на короткі кліпи (5-20 хвилин)
- Завантажує транскрипти з YouTube
- Аналізує контент за допомогою Google Gemini AI
- Генерує голосові інтро через OpenAI Text-to-Speech
- Створює готові відео для публікації

## Структура Проекту

```
clipManager/
├── clips_agent.py           # Основний файл агента
├── model_factory.py         # Фабрика AI моделей (Gemini)
├── requirements.txt         # Python залежності
├── .env.example            # Приклад змінних середовища
├── input/                  # Папка для вхідних відео
├── output/                 # Папка для готових кліпів
├── temp/                   # Тимчасові файли
└── youtube_materials/      # Транскрипти та превью
```

## Вимоги

### Системні залежності:

1. **Python 3.8+**
2. **FFmpeg** (для обробки відео):
   ```bash
   brew install ffmpeg
   ```

### API Ключі:

1. **OpenAI API** (для генерації голосу)
   - Отримати: https://platform.openai.com/api-keys

2. **Google Gemini API** (для аналізу транскриптів)
   - Отримати: https://makersuite.google.com/app/apikey

## Встановлення

### 1. Встановити Python залежності:

```bash
pip install -r requirements.txt
```

### 2. Налаштувати змінні середовища:

Створіть файл `.env` на основі `.env.example`:

```bash
cp .env.example .env
```

Відредагуйте `.env` та додайте свої API ключі:

```bash
OPENAI_API_KEY=your_openai_api_key_here
GOOGLE_GEMINI_API_KEY=your_google_gemini_api_key_here
```

### 3. Експортувати змінні середовища:

```bash
export OPENAI_API_KEY="ваш-ключ-openai"
export GOOGLE_GEMINI_API_KEY="ваш-ключ-gemini"
```

Або додайте їх до вашого `~/.zshrc` або `~/.bashrc`:

```bash
echo 'export OPENAI_API_KEY="ваш-ключ"' >> ~/.zshrc
echo 'export GOOGLE_GEMINI_API_KEY="ваш-ключ"' >> ~/.zshrc
source ~/.zshrc
```

## Використання

### Базове використання (без AI):

1. Покладіть відеофайли (`.mp4`, `.mov`, `.avi`, `.mkv`) в папку `input/`
2. Запустіть агента:
   ```bash
   python clips_agent.py
   ```
3. Готові кліпи з'являться в папці `output/`

### З YouTube обробкою та AI (розширений режим):

1. Відкрийте `clips_agent.py` та змініть:
   ```python
   PROCESS_YOUTUBE = True  # Увімкнути AI обробку
   ```

2. Назвіть ваші відеофайли за YouTube ID:
   ```
   input/dQw4w9WgXcQ.mp4  # де "dQw4w9WgXcQ" - це YouTube ID
   ```

3. Запустіть агента:
   ```bash
   python clips_agent.py
   ```

4. Агент автоматично:
   - Завантажить транскрипт з YouTube
   - Проаналізує контент за допомогою Gemini AI
   - Згенерує голосове інтро через OpenAI TTS
   - Додасть інтро до кожного кліпу
   - Збереже готові відео в `output/`

## Налаштування

### Параметри в `clips_agent.py`:

```python
# Тривалість кліпів
MIN_CLIP_DURATION = 300   # 5 хвилин (мінімум)
MAX_CLIP_DURATION = 1200  # 20 хвилин (максимум)

# AI налаштування
MODEL_TYPE = "gemini"               # Тип моделі
MODEL_NAME = "gemini-1.5-flash"     # Конкретна модель Gemini

# Налаштування голосу OpenAI TTS
VOICE_MODEL = "tts-1"               # Модель голосу
VOICE_NAME = "fable"                # Варіанти: alloy, echo, fable, onyx, nova, shimmer
VOICE_SPEED = 1.0                   # Швидкість (0.25 - 4.0)

# Режим обробки
PROCESS_YOUTUBE = False  # True = з AI, False = без AI
```

### Доступні голоси OpenAI:

- `alloy` - нейтральний
- `echo` - чоловічий
- `fable` - британський акцент
- `onyx` - глибокий чоловічий
- `nova` - жіночий
- `shimmer` - м'який жіночий

## Робочий процес

### Режим без AI (PROCESS_YOUTUBE = False):

```
1. Сканування папки input/
2. Визначення тривалості відео
3. Розділення на випадкові кліпи (5-20 хв)
4. Збереження в output/
```

### Режим з AI (PROCESS_YOUTUBE = True):

```
1. Сканування папки input/
2. Завантаження транскрипту YouTube
3. Завантаження превью YouTube
4. Розділення відео на кліпи
5. Для кожного кліпу:
   ├─ Витяг фрагмента транскрипту
   ├─ Аналіз за допомогою Gemini AI
   ├─ Генерація інтро тексту
   ├─ Створення голосового інтро (OpenAI TTS)
   ├─ Об'єднання голосу з відео
   └─ Збереження готового кліпу
6. Очищення тимчасових файлів
```

## Приклади

### Приклад 1: Проста нарізка відео

```bash
# 1. Покладіть відео в input/
cp ~/Downloads/long_video.mp4 input/

# 2. Запустіть
python clips_agent.py

# 3. Отримайте кліпи в output/
ls output/
# long_video_clip_1.mp4
# long_video_clip_2.mp4
# long_video_clip_3.mp4
```

### Приклад 2: YouTube відео з AI

```bash
# 1. Увімкніть AI режим у clips_agent.py
# PROCESS_YOUTUBE = True

# 2. Назвіть файл за YouTube ID
cp ~/Downloads/video.mp4 input/dQw4w9WgXcQ.mp4

# 3. Переконайтеся, що API ключі налаштовані
echo $OPENAI_API_KEY
echo $GOOGLE_GEMINI_API_KEY

# 4. Запустіть
python clips_agent.py

# 5. Перевірте результати
ls output/                    # Готові кліпи
ls youtube_materials/         # Транскрипти та превью
```

## Усунення Проблем

### Помилка: "OPENAI_API_KEY not found"

```bash
# Переконайтеся, що змінна експортована:
export OPENAI_API_KEY="ваш-ключ"
```

### Помилка: "GOOGLE_GEMINI_API_KEY not found"

```bash
# Експортуйте ключ Gemini:
export GOOGLE_GEMINI_API_KEY="ваш-ключ"
```

### Помилка: "ffmpeg not found" або "ffprobe not found"

```bash
# Встановіть FFmpeg:
brew install ffmpeg

# Перевірте встановлення:
ffmpeg -version
ffprobe -version
```

### Помилка: "No module named 'moviepy'"

```bash
# Встановіть залежності:
pip install -r requirements.txt
```

### Відео не обробляється

1. Перевірте формат відео (підтримуються: mp4, mov, avi, mkv)
2. Перевірте, що файл в папці `input/`
3. Перегляньте консольний вивід на наявність помилок
4. Переконайтеся, що FFmpeg встановлено правильно

### AI не генерує інтро

1. Перевірте, що `PROCESS_YOUTUBE = True`
2. Перевірте правильність YouTube ID у назві файлу
3. Переконайтеся, що обидва API ключі налаштовані
4. Перевірте інтернет-з'єднання

## Вартість використання API

### OpenAI TTS (Text-to-Speech):
- Модель `tts-1`: ~$0.015 за 1000 символів
- Приблизно $0.03-0.05 за одне інтро (2-3 речення)

### Google Gemini:
- `gemini-1.5-flash`: Безкоштовний рівень: 15 запитів/хвилину
- Дуже низька вартість для платного рівня

**Примітка**: Для тестування використовуйте безкоштовні рівні обох API.

## Технічні деталі

### Використовувані технології:

- **Python 3.8+** - основна мова
- **moviepy** - обробка відео
- **FFmpeg** - кодування відео
- **Google Gemini AI** - аналіз транскриптів
- **OpenAI TTS** - генерація голосу
- **YouTube Transcript API** - завантаження транскриптів

### Підтримувані формати:

- Відео: `.mp4`, `.mov`, `.avi`, `.mkv`
- Аудіо: `.mp3`, `.m4a`, `.aac`

## Поради для кращих результатів

1. **Використовуйте якісні довгі відео** (1+ година)
2. **Правильно називайте файли** YouTube ID для кращої організації
3. **Налаштуйте голос** під ваш контент (експериментуйте з різними голосами)
4. **Перевіряйте транскрипти** в `youtube_materials/` для розуміння якості
5. **Регулюйте тривалість** через `MIN_CLIP_DURATION` та `MAX_CLIP_DURATION`

## Ліцензія

Проект створено на основі Moon Dev's Video Splitter Agent.

## Підтримка

Якщо у вас виникли проблеми:

1. Перевірте вивід помилок у консолі
2. Переконайтеся, що всі залежності встановлені
3. Перевірте API ключі
4. Перегляньте цей README для прикладів

---

**Автор оригінального проекту**: Moon Dev
**Адаптовано для**: macOS з Google Gemini AI
**Версія**: 1.0
