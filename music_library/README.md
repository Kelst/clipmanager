# 🎵 Music Library - Royalty-Free Background Music

Ця папка містить фонову музику для ваших вірусних кліпів. Музика автоматично підбирається на основі настрою (mood) контенту.

## 📁 Структура

```
music_library/
├── upbeat/        # Енергійна, швидка музика (для excitement, motivation)
├── chill/         # Спокійна, розслаблююча музика (для calm content)
├── epic/          # Драматична, епічна музика (для wow-моменти)
├── funny/         # Кумедна, легка музика (для humor, fun)
└── metadata.json  # Метадані про треки
```

## 🎼 Як Додати Музику

### 1. Завантажте Royalty-Free Треки

**Безкоштовні джерела:**

- **Pixabay Music** (найкраще): https://pixabay.com/music/
  - Повністю безкоштовно для комерційного використання
  - Не потрібна атрибуція
  - Формат: MP3

- **YouTube Audio Library**: https://www.youtube.com/audiolibrary
  - Безкоштовні треки (перевіряйте ліцензію)
  - Деякі потребують атрибуції

- **Free Music Archive**: https://freemusicarchive.org/
  - Велика колекція
  - Перевіряйте ліцензію кожного треку

- **Incompetech**: https://incompetech.com/music/
  - Безкоштовно з атрибуцією

### 2. Розмістіть Файли по Категоріях

Скопіюйте MP3 файли в відповідні папки:

```bash
# Приклад:
cp ~/Downloads/energetic-rock.mp3 music_library/upbeat/
cp ~/Downloads/calm-piano.mp3 music_library/chill/
cp ~/Downloads/epic-trailer.mp3 music_library/epic/
cp ~/Downloads/funny-ukulele.mp3 music_library/funny/
```

### 3. Оновіть metadata.json (Опціонально)

Якщо хочете додати детальну інформацію про треки:

```json
{
  "upbeat/energetic-rock.mp3": {
    "name": "Energetic Rock",
    "duration": 120,
    "bpm": 140,
    "tags": ["rock", "energy", "motivation"],
    "author": "Artist Name",
    "license": "CC0"
  }
}
```

## 🎯 Як Працює Auto-Mood Selection

Music Manager автоматично вибирає музику на основі:

1. **Sentiment Analysis** транскрипту (positive/negative/exciting)
2. **Dominant Emotion** (excitement, joy, calm, etc.)
3. **Virality Score** (високий score = більш енергійна музика)

**Mapping Mood → Category:**
- `excitement`, `surprise` → **upbeat**
- `joy`, `positive` → **chill** або **upbeat**
- `neutral`, `calm` → **chill**
- `fear`, `anger` → **epic**
- Якщо є keywords "funny", "laugh" → **funny**

## 📝 Рекомендовані Треки для Початку

### Upbeat (3-5 треків)
- 🎸 Енергійний рок (120-160 BPM)
- 🎹 Електронна танцювальна музика (EDM)
- 🥁 Hip-hop біти

### Chill (3-5 треків)
- 🎹 Lo-fi / Chillhop
- 🎻 Ambient / Piano
- 🌊 Спокійна акустика

### Epic (2-4 треки)
- 🎺 Cinematic / Trailer music
- ⚔️ Orchestral epic
- 🚀 Dramatic build-ups

### Funny (2-4 треки)
- 🎸 Ukulele / Whistle tunes
- 🎪 Playful / Quirky music
- 😄 Comedy / Goofy sounds

## ⚖️ Ліцензії та Атрибуція

**Завжди перевіряйте ліцензію!**

- ✅ **CC0 / Public Domain** - можна використовувати без обмежень
- ✅ **CC BY** - потрібна атрибуція (вказати автора)
- ⚠️ **CC BY-NC** - тільки для некомерційного використання
- ❌ **Copyrighted** - НЕ використовуйте без дозволу

## 🔊 Технічні Вимоги

- **Формат**: MP3, WAV, або M4A
- **Якість**: Мінімум 128 kbps (рекомендовано 256-320 kbps)
- **Довжина**: 1-3 хвилини (буде loop при потребі)
- **Нормалізація**: Буде автоматично застосована (-14 LUFS для соцмереж)

## 💡 Поради

1. **Не використовуйте занадто популярну музику** - може бути copyright strike
2. **Тримайте колекцію різноманітною** - різні BPM, стилі, настрої
3. **Тестуйте треки** перед використанням на платформі
4. **Зберігайте оригінальні назви** або перейменуйте зрозуміло
5. **Створіть backup** колекції музики

## 🚀 Швидкий Старт

```bash
# 1. Завантажте 2-3 треки з Pixabay
# 2. Розмістіть по папках
# 3. Запустіть проєкт - музика підбереться автоматично!

python clips_agent.py  # Музика буде додана автоматично
```

---

**Питання?** Перевірте документацію music_manager.py для деталей роботи.
