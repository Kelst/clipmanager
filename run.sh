#!/bin/bash

# Скрипт для запуску clipManager з автоматичним завантаженням змінних середовища

# Кольори для виводу
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}🎬 Запуск clipManager...${NC}\n"

# Перевірка наявності .env файлу
if [ ! -f .env ]; then
    echo -e "${RED}❌ Файл .env не знайдено!${NC}"
    echo -e "${YELLOW}Створіть файл .env на основі .env.example${NC}"
    exit 1
fi

# Завантаження змінних з .env файлу
echo -e "${YELLOW}📦 Завантаження змінних середовища...${NC}"
export $(grep -v '^#' .env | xargs)

# Перевірка наявності ключів
if [ -z "$OPENAI_API_KEY" ]; then
    echo -e "${RED}❌ OPENAI_API_KEY не встановлено!${NC}"
    exit 1
fi

if [ -z "$GOOGLE_GEMINI_API_KEY" ]; then
    echo -e "${RED}❌ GOOGLE_GEMINI_API_KEY не встановлено!${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Ключі завантажено успішно!${NC}"
echo -e "${GREEN}✅ OpenAI API Key: ${OPENAI_API_KEY:0:20}...${NC}"
echo -e "${GREEN}✅ Gemini API Key: ${GOOGLE_GEMINI_API_KEY:0:20}...${NC}\n"

# Перевірка наявності Python пакетів
echo -e "${YELLOW}📦 Перевірка залежностей...${NC}"
if ! python3 -c "import moviepy" 2>/dev/null; then
    echo -e "${YELLOW}⚠️ Залежності не встановлено. Встановлюємо...${NC}"
    pip3 install -r requirements.txt
fi

# Перевірка FFmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo -e "${RED}❌ FFmpeg не встановлено!${NC}"
    echo -e "${YELLOW}Встановіть FFmpeg: brew install ffmpeg${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Всі залежності встановлено!${NC}\n"

# Запуск агента
echo -e "${GREEN}🚀 Запуск Clips Agent...${NC}\n"
python3 clips_agent.py
