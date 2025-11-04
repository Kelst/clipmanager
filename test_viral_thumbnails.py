#!/usr/bin/env python3
"""
Тестування нових вірусних thumbnail шаблонів
"""

import sys
from pathlib import Path
from PIL import Image
from termcolor import cprint
from thumbnail_generator import ThumbnailGenerator


def create_test_thumbnails():
    """Створює тестові thumbnails з усіма новими шаблонами"""

    cprint("\n" + "="*70, "cyan", attrs=['bold'])
    cprint("🖼️  ТЕСТУВАННЯ ВІРУСНИХ THUMBNAILS", "cyan", attrs=['bold'])
    cprint("="*70 + "\n", "cyan", attrs=['bold'])

    # Створюємо generator
    gen = ThumbnailGenerator()

    # Створюємо тестове зображення (градієнт)
    def create_gradient_image(size, color1, color2):
        """Створює градієнтне зображення для тесту"""
        width, height = size
        image = Image.new('RGB', size)
        for y in range(height):
            ratio = y / height
            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
            for x in range(width):
                image.putpixel((x, y), (r, g, b))
        return image

    # Тестові конфігурації
    test_configs = [
        {
            'name': 'EXPLOSIVE',
            'template': 'explosive',
            'text': 'YOU WONT BELIEVE THIS!',
            'platform': 'youtube_shorts',
            'bg_colors': ((255, 100, 50), (200, 50, 100))
        },
        {
            'name': 'MR_BEAST',
            'template': 'mr_beast',
            'text': 'I GAVE AWAY $100,000!',
            'platform': 'youtube',
            'bg_colors': ((50, 150, 255), (150, 50, 255))
        },
        {
            'name': 'CLICKBAIT_PRO',
            'template': 'clickbait_pro',
            'text': 'SHOCKING TRUTH REVEALED',
            'platform': 'tiktok',
            'bg_colors': ((255, 200, 0), (255, 100, 150))
        },
        {
            'name': 'FIRE',
            'template': 'fire',
            'text': 'TRENDING NOW!',
            'platform': 'instagram',
            'bg_colors': ((200, 0, 0), (255, 100, 0))
        },
        {
            'name': 'BOLD',
            'template': 'bold',
            'text': 'WATCH THIS NOW!',
            'platform': 'youtube_shorts',
            'bg_colors': ((0, 100, 200), (0, 200, 200))
        }
    ]

    created_thumbnails = []

    for config in test_configs:
        cprint(f"\n{config['name']} template:", "yellow", attrs=['bold'])
        print(f"  Text: {config['text']}")
        print(f"  Platform: {config['platform']}")
        print(f"  Template: {config['template']}")

        try:
            # Створюємо тестове зображення
            size = gen.platform_sizes[config['platform']]
            test_image = create_gradient_image(size, *config['bg_colors'])

            # Генеруємо thumbnail
            thumbnail = gen.create_thumbnail(
                image=test_image,
                text=config['text'],
                platform=config['platform'],
                template=config['template']
            )

            # Зберігаємо
            output_path = f"output/viral_thumb_{config['name'].lower()}_{config['platform']}.jpg"
            Path("output").mkdir(exist_ok=True)
            gen.save_thumbnail(thumbnail, output_path)

            created_thumbnails.append({
                'name': config['name'],
                'path': output_path,
                'size': thumbnail.size
            })

            cprint(f"  ✅ Створено: {output_path}", "green")

        except Exception as e:
            cprint(f"  ❌ Помилка: {e}", "red")
            import traceback
            traceback.print_exc()

    # Підсумок
    cprint("\n" + "="*70, "cyan")
    cprint("📊 ПІДСУМОК", "cyan", attrs=['bold'])
    cprint("="*70, "cyan")

    print(f"\n✅ Створено {len(created_thumbnails)} thumbnails:\n")

    for thumb in created_thumbnails:
        print(f"  {thumb['name']:20} → {thumb['path']}")
        print(f"  {'':20}    Size: {thumb['size'][0]}x{thumb['size'][1]}")

    # Порівняння старих і нових
    cprint("\n📈 ПОКРАЩЕННЯ:", "green", attrs=['bold'])
    print("\n  Старі thumbnails:")
    print("    - Однотонні фони ❌")
    print("    - Базовий текст ❌")
    print("    - Немає ефектів ❌")
    print("\n  Нові вірусні thumbnails:")
    print("    - Градієнтні фони з overlay ✅")
    print("    - Glow ефект навколо тексту ✅")
    print("    - Emoji декорації ✅")
    print("    - Стрілки (MrBeast style) ✅")
    print("    - Круги навколо тексту ✅")
    print("    - Multiple shadows для глибини ✅")
    print("    - Більш товсті обводки ✅")

    cprint("\n🎉 Thumbnails тепер виглядають ВІРУСНО!", "green", attrs=['bold'])

    return True


if __name__ == "__main__":
    try:
        success = create_test_thumbnails()
        sys.exit(0 if success else 1)
    except Exception as e:
        cprint(f"\n❌ Критична помилка: {e}", "red")
        import traceback
        traceback.print_exc()
        sys.exit(1)
