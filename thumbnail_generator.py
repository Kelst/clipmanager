"""
Thumbnail Generator - Автоматична генерація привабливих обкладинок для відео

Створює clickbait thumbnails з текстовими накладками для соціальних мереж.
Підтримує різні платформи та мультимовність.
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from typing import Optional, Tuple, Dict
from pathlib import Path
import random


class ThumbnailGenerator:
    """
    Генератор thumbnails для вірусних відео
    """

    def __init__(self):
        """Ініціалізація generator з шаблонами"""

        # Розміри для різних платформ
        self.platform_sizes = {
            'youtube': (1280, 720),      # 16:9
            'youtube_shorts': (1080, 1920),  # 9:16
            'tiktok': (1080, 1920),       # 9:16
            'instagram': (1080, 1920),    # 9:16 (Reels)
            'instagram_post': (1080, 1080),  # 1:1
            'custom': (1920, 1080)        # Custom
        }

        # Шаблони дизайну
        self.templates = {
            'bold': {
                'text_color': (255, 255, 0),  # Yellow
                'outline_color': (0, 0, 0),    # Black
                'outline_width': 6,
                'shadow_offset': (4, 4),
                'font_size_multiplier': 0.12   # % від висоти
            },
            'modern': {
                'text_color': (255, 255, 255),
                'outline_color': (0, 0, 0),
                'outline_width': 4,
                'shadow_offset': (2, 2),
                'font_size_multiplier': 0.10
            },
            'minimal': {
                'text_color': (255, 255, 255),
                'outline_color': (50, 50, 50),
                'outline_width': 2,
                'shadow_offset': (1, 1),
                'font_size_multiplier': 0.08
            },
            'fire': {
                'text_color': (255, 100, 0),   # Orange-red
                'outline_color': (139, 0, 0),  # Dark red
                'outline_width': 8,
                'shadow_offset': (5, 5),
                'font_size_multiplier': 0.13
            },
            'explosive': {
                'text_color': (255, 255, 0),   # Yellow
                'outline_color': (0, 0, 0),    # Black
                'outline_width': 10,
                'shadow_offset': (6, 6),
                'font_size_multiplier': 0.14,
                'use_gradient': True,
                'add_emoji': True,
                'add_glow': True
            },
            'mr_beast': {
                'text_color': (255, 50, 50),   # Red
                'outline_color': (0, 0, 0),    # Black
                'outline_width': 12,
                'shadow_offset': (8, 8),
                'font_size_multiplier': 0.15,
                'use_gradient': True,
                'add_arrows': True,
                'add_glow': True
            },
            'clickbait_pro': {
                'text_color': (255, 215, 0),   # Gold
                'outline_color': (0, 0, 0),    # Black
                'outline_width': 10,
                'shadow_offset': (7, 7),
                'font_size_multiplier': 0.13,
                'use_gradient': True,
                'add_emoji': True,
                'add_circles': True,
                'add_glow': True
            }
        }

    def extract_frame_from_video(self, video_path: str, timestamp: float = None) -> Image.Image:
        """
        Витягує кадр з відео

        Args:
            video_path: Шлях до відео
            timestamp: Час кадру (секунди). Якщо None - середина відео

        Returns:
            PIL Image
        """
        try:
            from moviepy import VideoFileClip
        except ImportError:
            raise ImportError("MoviePy required. Install: pip install moviepy")

        video = VideoFileClip(video_path)

        # Якщо timestamp не вказаний - беремо середину
        if timestamp is None:
            timestamp = video.duration / 2

        # Витягуємо frame
        frame = video.get_frame(timestamp)

        # Конвертуємо numpy array в PIL Image
        image = Image.fromarray(frame)

        video.close()

        return image

    def create_thumbnail(
        self,
        image: Image.Image,
        text: str,
        platform: str = 'youtube',
        template: str = 'bold',
        custom_size: Tuple[int, int] = None
    ) -> Image.Image:
        """
        Створює thumbnail з текстовим накладенням

        Args:
            image: Вхідне зображення (PIL Image або шлях)
            text: Текст для накладення
            platform: 'youtube' | 'tiktok' | 'instagram' | 'custom'
            template: 'bold' | 'modern' | 'minimal' | 'fire'
            custom_size: Кастомний розмір (width, height)

        Returns:
            PIL Image з thumbnail
        """
        # Якщо це шлях до файлу - завантажуємо
        if isinstance(image, str):
            image = Image.open(image)

        # Визначаємо розмір
        if custom_size:
            target_size = custom_size
        else:
            target_size = self.platform_sizes.get(platform, self.platform_sizes['youtube'])

        # Resize і crop до потрібного розміру
        image = self._smart_resize_and_crop(image, target_size)

        # Покращуємо якість зображення
        image = self._enhance_image(image)

        # Отримуємо template
        template_config = self.templates.get(template, self.templates['bold'])

        # Додаємо темний градієнт overlay для кращого контрасту (для вірусних templates)
        if template_config.get('use_gradient', False):
            image = self._apply_gradient_overlay(image)

        # Додаємо текст з усіма ефектами
        image = self._add_text_overlay(image, text, template_config)

        return image

    def _smart_resize_and_crop(self, image: Image.Image, target_size: Tuple[int, int]) -> Image.Image:
        """
        Розумний resize з центруванням

        Args:
            image: Вхідне зображення
            target_size: Цільовий розмір (width, height)

        Returns:
            Обрізане та scaled зображення
        """
        img_width, img_height = image.size
        target_width, target_height = target_size

        # Рахуємо aspect ratios
        img_ratio = img_width / img_height
        target_ratio = target_width / target_height

        # Підбираємо scale щоб покрити цільовий розмір
        if img_ratio > target_ratio:
            # Зображення ширше ніж потрібно - scale by height
            scale = target_height / img_height
            new_width = int(img_width * scale)
            new_height = target_height
        else:
            # Зображення вище ніж потрібно - scale by width
            scale = target_width / img_width
            new_width = target_width
            new_height = int(img_height * scale)

        # Resize
        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Crop до центру
        left = (new_width - target_width) // 2
        top = (new_height - target_height) // 2
        right = left + target_width
        bottom = top + target_height

        image = image.crop((left, top, right, bottom))

        return image

    def _enhance_image(self, image: Image.Image) -> Image.Image:
        """
        Покращує якість зображення (brightness, contrast, sharpness)

        Args:
            image: Вхідне зображення

        Returns:
            Покращене зображення
        """
        # Трохи більше контрасту
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.2)

        # Трохи більше насиченості
        enhancer = ImageEnhance.Color(image)
        image = enhancer.enhance(1.1)

        # Трохи чіткості
        enhancer = ImageEnhance.Sharpness(image)
        image = enhancer.enhance(1.1)

        return image

    def _create_gradient_background(self, size: Tuple[int, int], color1: Tuple[int, int, int], color2: Tuple[int, int, int]) -> Image.Image:
        """
        Створює градієнтний фон

        Args:
            size: Розмір зображення (width, height)
            color1: Початковий колір RGB
            color2: Кінцевий колір RGB

        Returns:
            Зображення з градієнтом
        """
        width, height = size
        gradient = Image.new('RGB', size)
        draw = ImageDraw.Draw(gradient)

        for y in range(height):
            # Розраховуємо колір для кожної лінії
            ratio = y / height
            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)

            draw.line([(0, y), (width, y)], fill=(r, g, b))

        return gradient

    def _apply_gradient_overlay(self, image: Image.Image) -> Image.Image:
        """
        Додає темний градієнт зверху та знизу для кращого контрасту з текстом

        Args:
            image: Вхідне зображення

        Returns:
            Зображення з градієнтом
        """
        width, height = image.size
        overlay = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        # Темний градієнт зверху
        gradient_height = height // 3
        for y in range(gradient_height):
            alpha = int(120 * (1 - y / gradient_height))
            draw.line([(0, y), (width, y)], fill=(0, 0, 0, alpha))

        # Темний градієнт знизу
        for y in range(gradient_height):
            alpha = int(120 * (y / gradient_height))
            draw.line([(0, height - y - 1), (width, height - y - 1)], fill=(0, 0, 0, alpha))

        # Композитуємо
        image = image.convert('RGBA')
        image = Image.alpha_composite(image, overlay)
        return image.convert('RGB')

    def _add_glow_effect(self, image: Image.Image, text_bbox: Tuple[int, int, int, int], color: Tuple[int, int, int]) -> Image.Image:
        """
        Додає glow ефект навколо тексту

        Args:
            image: Зображення
            text_bbox: Bounding box тексту (left, top, right, bottom)
            color: Колір glow

        Returns:
            Зображення з glow
        """
        # Створюємо glow layer
        glow_layer = Image.new('RGBA', image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(glow_layer)

        # Малюємо glow (ellipse навколо тексту)
        left, top, right, bottom = text_bbox
        margin = 40
        draw.ellipse(
            [left - margin, top - margin, right + margin, bottom + margin],
            fill=(*color, 80)  # Напівпрозорий
        )

        # Blur для гладкого glow
        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=30))

        # Композитуємо
        image = image.convert('RGBA')
        image = Image.alpha_composite(image, glow_layer)
        return image.convert('RGB')

    def _add_emoji_decorations(self, draw: ImageDraw.Draw, text_bbox: Tuple[int, int, int, int], font_size: int):
        """
        Додає emoji декорації навколо тексту

        Args:
            draw: ImageDraw object
            text_bbox: Bounding box тексту
            font_size: Розмір шрифту
        """
        emojis = ['🔥', '💯', '🚀', '⚡']
        emoji_size = font_size // 2

        try:
            # Пробуємо завантажити emoji шрифт
            emoji_font = ImageFont.truetype("Apple Color Emoji.ttc", emoji_size)
        except:
            # Fallback - без emoji
            return

        left, top, right, bottom = text_bbox

        # Emoji зліва
        draw.text((left - emoji_size - 20, top), emojis[0], font=emoji_font, embedded_color=True)

        # Emoji справа
        draw.text((right + 20, top), emojis[1], font=emoji_font, embedded_color=True)

    def _add_arrow_decorations(self, draw: ImageDraw.Draw, text_bbox: Tuple[int, int, int, int]):
        """
        Додає стрілки (MrBeast style)

        Args:
            draw: ImageDraw object
            text_bbox: Bounding box тексту
        """
        left, top, right, bottom = text_bbox

        # Червона стрілка вказує на текст
        arrow_points = [
            (left - 100, top + 30),
            (left - 50, top - 20),
            (left - 30, top + 10)
        ]
        draw.polygon(arrow_points, fill=(255, 0, 0))

    def _add_circle_decorations(self, draw: ImageDraw.Draw, text_bbox: Tuple[int, int, int, int]):
        """
        Додає круги навколо ключових слів (clickbait style)

        Args:
            draw: ImageDraw object
            text_bbox: Bounding box тексту
        """
        left, top, right, bottom = text_bbox

        # Червоне коло
        circle_center = ((left + right) // 2, (top + bottom) // 2)
        circle_radius = max(right - left, bottom - top) // 2 + 30

        # Намалювати коло (outline)
        for width in range(8):
            draw.ellipse(
                [
                    circle_center[0] - circle_radius - width,
                    circle_center[1] - circle_radius - width,
                    circle_center[0] + circle_radius + width,
                    circle_center[1] + circle_radius + width
                ],
                outline=(255, 0, 0)
            )

    def _add_text_overlay(self, image: Image.Image, text: str, template_config: Dict) -> Image.Image:
        """
        Додає текстове накладення на зображення з усіма ефектами

        Args:
            image: Зображення
            text: Текст
            template_config: Конфігурація template

        Returns:
            Зображення з текстом
        """
        draw = ImageDraw.Draw(image)
        img_width, img_height = image.size

        # Розмір шрифту
        font_size = int(img_height * template_config['font_size_multiplier'])

        # Завантажуємо шрифт
        try:
            # Пробуємо Arial Bold (найкраще для thumbnails)
            font = ImageFont.truetype("Arial Bold.ttf", font_size)
        except:
            try:
                font = ImageFont.truetype("Arial.ttf", font_size)
            except:
                # Fallback на default
                font = ImageFont.load_default()

        # Розумне розбиття тексту на лінії з перевіркою ширини
        words = text.split()
        lines = []
        current_line = []

        max_text_width = img_width - 100  # Відступи зліва і справа

        for word in words:
            # Пробуємо додати слово до поточного рядка
            test_line = ' '.join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=font)
            line_width = bbox[2] - bbox[0]

            if line_width > max_text_width and current_line:
                # Рядок занадто довгий - зберігаємо поточний і починаємо новий
                lines.append(' '.join(current_line))
                current_line = [word]
            else:
                current_line.append(word)

        if current_line:
            lines.append(' '.join(current_line))

        # Якщо текст все ще занадто великий - зменшуємо шрифт
        max_attempts = 5
        attempt = 0
        while attempt < max_attempts:
            all_fit = True
            for line in lines:
                bbox = draw.textbbox((0, 0), line, font=font)
                line_width = bbox[2] - bbox[0]
                if line_width > max_text_width:
                    all_fit = False
                    break

            if all_fit:
                break

            # Зменшуємо шрифт на 10%
            font_size = int(font_size * 0.9)
            try:
                font = ImageFont.truetype("Arial Bold.ttf", font_size)
            except:
                try:
                    font = ImageFont.truetype("Arial.ttf", font_size)
                except:
                    font = ImageFont.load_default()

            attempt += 1

        # Обчислюємо загальний bounding box для всього тексту
        all_text_bbox = None
        y_offset = img_height * 0.2  # Трохи згори

        # Спочатку обчислюємо bbox для glow
        temp_y = y_offset
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            x = (img_width - text_width) // 2

            line_bbox = (x, temp_y, x + text_width, temp_y + text_height)

            if all_text_bbox is None:
                all_text_bbox = line_bbox
            else:
                all_text_bbox = (
                    min(all_text_bbox[0], line_bbox[0]),
                    min(all_text_bbox[1], line_bbox[1]),
                    max(all_text_bbox[2], line_bbox[2]),
                    max(all_text_bbox[3], line_bbox[3])
                )

            temp_y += text_height + 20

        # Додаємо glow ефект якщо потрібно
        if template_config.get('add_glow', False) and all_text_bbox:
            image = self._add_glow_effect(image, all_text_bbox, template_config['text_color'])
            # Оновлюємо draw після glow
            draw = ImageDraw.Draw(image)

        # Тепер малюємо текст
        y_offset = img_height * 0.2

        for line in lines:
            # Отримуємо bbox тексту
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]

            # Позиція (центр по горизонталі)
            x = (img_width - text_width) // 2
            y = int(y_offset)

            # Малюємо тінь (більш інтенсивна)
            shadow_offset = template_config['shadow_offset']
            for i in range(3):  # Multiple shadows для глибини
                draw.text(
                    (x + shadow_offset[0] + i, y + shadow_offset[1] + i),
                    line,
                    font=font,
                    fill=(0, 0, 0, 200)
                )

            # Малюємо outline (обведення)
            outline_width = template_config['outline_width']
            outline_color = template_config['outline_color']

            for adj_x in range(-outline_width, outline_width + 1):
                for adj_y in range(-outline_width, outline_width + 1):
                    draw.text((x + adj_x, y + adj_y), line, font=font, fill=outline_color)

            # Малюємо основний текст
            draw.text(
                (x, y),
                line,
                font=font,
                fill=template_config['text_color']
            )

            # Зміщуємо Y для наступної лінії
            y_offset += text_height + 20

        # Додаємо декорації після тексту
        if all_text_bbox:
            if template_config.get('add_emoji', False):
                self._add_emoji_decorations(draw, all_text_bbox, font_size)

            if template_config.get('add_arrows', False):
                self._add_arrow_decorations(draw, all_text_bbox)

            if template_config.get('add_circles', False):
                self._add_circle_decorations(draw, all_text_bbox)

        return image

    def save_thumbnail(self, image: Image.Image, output_path: str, quality: int = 95):
        """
        Зберігає thumbnail

        Args:
            image: PIL Image
            output_path: Шлях для збереження
            quality: Якість JPEG (1-100)
        """
        # Конвертуємо в RGB якщо потрібно (для JPEG)
        if image.mode in ('RGBA', 'LA', 'P'):
            # Створюємо білий фон
            background = Image.new('RGB', image.size, (255, 255, 255))
            if image.mode == 'RGBA' or image.mode == 'LA':
                background.paste(image, mask=image.split()[-1])  # Alpha channel
            else:
                background.paste(image)
            image = background

        # Зберігаємо
        image.save(output_path, 'JPEG', quality=quality, optimize=True)
        print(f"✅ Thumbnail saved: {output_path}")


# ========================
# AI TEXT GENERATION
# ========================

def generate_clickbait_text(transcript_text: str, lang_code: str = 'en', max_length: int = 60) -> str:
    """
    Генерує clickbait текст для thumbnail за допомогою AI

    Args:
        transcript_text: Текст транскрипту
        lang_code: Код мови
        max_length: Максимальна довжина

    Returns:
        Clickbait текст
    """
    # Імпортуємо model_factory
    try:
        from model_factory import get_model
        from language_config import get_power_words
    except ImportError:
        # Fallback - простий варіант
        return transcript_text[:max_length].upper()

    # Power words для мови
    power_words = get_power_words(lang_code, 3)

    # Промпт для AI
    prompt = f"""Generate a VERY SHORT (max {max_length} characters) clickbait thumbnail text based on this content.

Language: {lang_code}
Content: {transcript_text[:500]}

Requirements:
- Maximum {max_length} characters
- Use power words: {', '.join(power_words)}
- Make it ATTENTION-GRABBING and VIRAL
- Use CAPS for emphasis
- Include numbers or questions if relevant

Examples (English):
- "SHOCKING: This Changes EVERYTHING!"
- "You WON'T BELIEVE What Happened..."
- "EXPOSED: The TRUTH About..."

Generate ONE line only:"""

    try:
        model = get_model()
        response = model.generate(prompt, max_tokens=30, temperature=0.9)

        # Очищуємо response
        text = response.strip().strip('"').strip("'")

        # Обрізаємо якщо занадто довгий
        if len(text) > max_length:
            text = text[:max_length-3] + "..."

        return text
    except Exception as e:
        print(f"⚠️  AI generation failed: {e}")
        # Fallback
        return transcript_text[:max_length].upper()


# ========================
# HELPER FUNCTIONS
# ========================

def create_thumbnail_from_video(
    video_path: str,
    output_path: str,
    text: Optional[str] = None,
    timestamp: Optional[float] = None,
    platform: str = 'youtube',
    template: str = 'bold',
    auto_text: bool = False
) -> str:
    """
    Швидка функція створення thumbnail з відео

    Args:
        video_path: Шлях до відео
        output_path: Шлях для збереження thumbnail
        text: Текст для накладення (якщо None - auto-generate)
        timestamp: Час кадру (якщо None - середина)
        platform: Платформа
        template: Шаблон дизайну
        auto_text: Генерувати текст через AI

    Returns:
        Шлях до збереженого thumbnail

    Example:
        >>> thumbnail_path = create_thumbnail_from_video(
        ...     "clip.mp4",
        ...     "thumbnail.jpg",
        ...     text="AMAZING Discovery!",
        ...     platform="youtube"
        ... )
    """
    generator = ThumbnailGenerator()

    # Витягуємо кадр
    frame = generator.extract_frame_from_video(video_path, timestamp)

    # Генеруємо текст якщо потрібно
    if auto_text or text is None:
        # Тут можна було б витягти транскрипт, але для простоти використаємо default
        text = "WATCH THIS!"

    # Створюємо thumbnail
    thumbnail = generator.create_thumbnail(frame, text, platform, template)

    # Зберігаємо
    generator.save_thumbnail(thumbnail, output_path)

    return output_path


if __name__ == "__main__":
    print("🖼️  Thumbnail Generator")
    print("=" * 60)

    print("\n📊 Supported Platforms:")
    generator = ThumbnailGenerator()
    for platform, size in generator.platform_sizes.items():
        print(f"  - {platform}: {size[0]}x{size[1]}")

    print("\n🎨 Available Templates:")
    for template_name in generator.templates.keys():
        print(f"  - {template_name}")

    print("\n💡 Usage Example:")
    print("""
    from thumbnail_generator import create_thumbnail_from_video

    # Створити thumbnail з відео
    create_thumbnail_from_video(
        video_path="my_clip.mp4",
        output_path="thumbnail.jpg",
        text="SHOCKING RESULT!",
        platform="youtube",
        template="fire"
    )
    """)

    print("\n⚠️  Note: For actual thumbnail generation, you need a video file.")
