# Швидкий Старт clipManager

## Крок 1: Встановити залежності

```bash
# Встановити FFmpeg (якщо ще не встановлено)
brew install ffmpeg

# Встановити Python пакети
pip install -r requirements.txt
```

## Крок 2: Налаштувати API ключі

### Отримати ключі:
1. **OpenAI API**: https://platform.openai.com/api-keys
2. **Google Gemini API**: https://makersuite.google.com/app/apikey

### Експортувати ключі:

```bash
export OPENAI_API_KEY="sk-ваш-ключ-тут"
export GOOGLE_GEMINI_API_KEY="ваш-gemini-ключ-тут"
```

**Або** додати в `~/.zshrc`:

```bash
echo 'export OPENAI_API_KEY="ваш-ключ"' >> ~/.zshrc
echo 'export GOOGLE_GEMINI_API_KEY="ваш-ключ"' >> ~/.zshrc
source ~/.zshrc
```

## Крок 3: Запустити проект

### Базовий режим (без AI):

```bash
# 1. Покласти відео в папку input/
cp ~/Downloads/video.mp4 input/

# 2. Запустити агента
python clips_agent.py

# 3. Готові кліпи будуть в output/
```

### З AI обробкою:

```bash
# 1. Відкрити clips_agent.py та змінити:
#    PROCESS_YOUTUBE = True

# 2. Назвати файл за YouTube ID (наприклад: dQw4w9WgXcQ.mp4)
cp ~/Downloads/video.mp4 input/VIDEO_ID.mp4

# 3. Запустити
python clips_agent.py

# 4. Результат:
#    - Кліпи в output/
#    - Транскрипти в youtube_materials/
```

## Перевірка встановлення

```bash
# Перевірити FFmpeg
ffmpeg -version

# Перевірити Python пакети
pip list | grep -E "moviepy|openai|google-generativeai"

# Перевірити API ключі
echo $OPENAI_API_KEY
echo $GOOGLE_GEMINI_API_KEY
```

## Типові проблеми

### "No module named 'moviepy'"
```bash
pip install -r requirements.txt
```

### "ffmpeg not found"
```bash
brew install ffmpeg
```

### "API key not found"
```bash
# Перевірити експорт:
echo $OPENAI_API_KEY

# Якщо порожньо - експортувати знову
export OPENAI_API_KEY="ваш-ключ"
```

## Налаштування

Всі параметри в [clips_agent.py](clips_agent.py:106-112):

```python
MODEL_TYPE = "gemini"              # AI модель
MODEL_NAME = "gemini-1.5-flash"    # Версія моделі
VOICE_NAME = "fable"               # Голос (alloy, echo, fable, onyx, nova, shimmer)
MIN_CLIP_DURATION = 300            # Мінімум 5 хв
MAX_CLIP_DURATION = 1200           # Максимум 20 хв
PROCESS_YOUTUBE = False            # AI режим (True/False)
```

## Додаткова інформація

Детальна документація: [README.md](README.md)

---

**Успіхів!** 🎬
