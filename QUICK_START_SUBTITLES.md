# 🚀 Швидкий старт: Анімовані субтитри

## 3 простих кроки до анімованих субтитрів

### Крок 1: Виберіть стиль субтитрів

Відредагуйте [subtitles_config.py](subtitles_config.py):

```python
# Виберіть готовий preset:
ACTIVE_PRESET = 'youtube_shorts'  # Або 'tiktok', 'instagram_reels', 'minimal'
```

**Доступні presets:**
- `youtube_shorts` - внизу екрану, жовте підсвічування
- `tiktok` - по центру, великий шрифт
- `instagram_reels` - з фоном під текстом
- `minimal` - без анімації, мінімалістичний

### Крок 2: Покладіть відео

```bash
# Назвіть файл за YouTube ID відео
cp ~/Downloads/video.mp4 input/dQw4w9WgXcQ.mp4
```

### Крок 3: Запустіть

```bash
./run.sh
```

**Готово!** 🎉

Відео з анімованими субтитрами буде в папці `output/`

---

## ⚙️ Базові налаштування

### Змінити колір підсвічування:

```python
HIGHLIGHT_COLOR = 'orange'  # yellow, orange, lime, cyan, magenta
```

### Перемістити субтитри:

```python
POSITION_PRESET = 'top'     # Зверху
POSITION_PRESET = 'center'  # По центру
POSITION_PRESET = 'bottom'  # Знизу (за замовчуванням)
```

### Змінити розмір:

```python
FONT_SIZE = 80  # Більше = більший текст (за замовчуванням 70)
```

### Вимкнути анімацію:

```python
ENABLE_ANIMATION = False  # Звичайні субтитри без підсвічування
```

### Вимкнути субтитри на інтро:

```python
SUBTITLES_ON_INTRO = False
```

---

## 🎯 Популярні комбінації

### TikTok вірусний стиль:
```python
ACTIVE_PRESET = 'tiktok'
HIGHLIGHT_COLOR = 'yellow'
```

### YouTube Shorts професійний:
```python
ACTIVE_PRESET = 'youtube_shorts'
HIGHLIGHT_COLOR = 'orange'
MARGIN_BOTTOM = 180  # Більше відступ знизу
```

### Instagram Reels з фоном:
```python
ACTIVE_PRESET = 'instagram_reels'
ENABLE_BACKGROUND = True
BACKGROUND_COLOR = 'rgba(0,0,0,0.6)'
```

---

## 📚 Детальна документація

- **Повний гайд:** [ANIMATED_SUBTITLES_GUIDE.md](ANIMATED_SUBTITLES_GUIDE.md)
- **Технічні деталі:** [SUBTITLES_UPDATE_SUMMARY.md](SUBTITLES_UPDATE_SUMMARY.md)
- **Конфігурація:** [subtitles_config.py](subtitles_config.py)

---

## ✨ Фічі

- ✅ Karaoke-ефект (слова підсвічуються коли їх читають)
- ✅ Субтитри на голосовому інтро
- ✅ Автоматична синхронізація з YouTube transcript
- ✅ Готові presets для всіх платформ
- ✅ Повна кастомізація (колір, позиція, розмір, анімація)
- ✅ Працює на macOS

**Створюйте вірусний контент з професійними субтитрами!** 🚀
