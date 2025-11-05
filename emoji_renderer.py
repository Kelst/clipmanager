"""
Emoji Renderer - Завантаження та рендеринг кольорових emoji
Використовує Twemoji PNG файли з CDN для надійного відображення
"""

import os
import hashlib
import requests
from pathlib import Path
from PIL import Image
from typing import Optional


# ============================================================================
# CONFIGURATION
# ============================================================================

# Twemoji CDN (Twitter's open-source emoji set)
TWEMOJI_CDN_BASE = "https://cdn.jsdelivr.net/gh/jdecked/twemoji@latest/assets/72x72"

# Local cache directory
EMOJI_CACHE_DIR = Path(__file__).parent / "emoji_cache"
EMOJI_CACHE_DIR.mkdir(exist_ok=True)

# Default emoji size
DEFAULT_EMOJI_SIZE = 140


# ============================================================================
# EMOJI UNICODE CONVERSION
# ============================================================================

def emoji_to_unicode_hex(emoji: str) -> str:
    """
    Конвертує emoji символ в hex codepoint для Twemoji CDN

    Args:
        emoji: Emoji символ (наприклад, '🔥')

    Returns:
        str: Hex codepoint (наприклад, '1f525')

    Examples:
        '🔥' -> '1f525'
        '👍' -> '1f44d'
        '❤️' -> '2764-fe0f'
    """
    # Remove variation selectors and joiners for cleaner lookup
    codepoints = []
    for char in emoji:
        code = ord(char)
        # Skip variation selectors (FE00-FE0F)
        if 0xFE00 <= code <= 0xFE0F:
            continue
        codepoints.append(f"{code:x}")

    return "-".join(codepoints)


# ============================================================================
# EMOJI DOWNLOAD & CACHE
# ============================================================================

def download_emoji_png(emoji: str, size: int = DEFAULT_EMOJI_SIZE) -> Optional[Image.Image]:
    """
    Завантажує PNG emoji з Twemoji CDN та кешує локально

    Args:
        emoji: Emoji символ
        size: Розмір emoji (буде resized до цього розміру)

    Returns:
        PIL.Image or None: Завантажений emoji image (RGBA format)
    """
    # Convert emoji to hex codepoint
    hex_code = emoji_to_unicode_hex(emoji)

    # Check cache first
    cache_path = EMOJI_CACHE_DIR / f"{hex_code}.png"

    if cache_path.exists():
        try:
            img = Image.open(cache_path)
            # Ensure RGBA mode
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
            # Resize to requested size
            img = img.resize((size, size), Image.Resampling.LANCZOS)
            return img
        except Exception as e:
            print(f"⚠️ Failed to load cached emoji {emoji}: {e}")

    # Download from CDN
    try:
        url = f"{TWEMOJI_CDN_BASE}/{hex_code}.png"

        response = requests.get(url, timeout=5)
        response.raise_for_status()

        # Save to cache
        with open(cache_path, 'wb') as f:
            f.write(response.content)

        # Load and resize
        img = Image.open(cache_path)
        # Ensure RGBA mode
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        img = img.resize((size, size), Image.Resampling.LANCZOS)

        print(f"  ✅ Downloaded emoji: {emoji} ({hex_code})")
        return img

    except requests.RequestException as e:
        print(f"  ⚠️ Failed to download emoji {emoji} from CDN: {e}")
        return None
    except Exception as e:
        print(f"  ⚠️ Error processing emoji {emoji}: {e}")
        return None


# ============================================================================
# FALLBACK: PILMOJI RENDERING
# ============================================================================

def render_emoji_with_pilmoji(emoji: str, size: int = DEFAULT_EMOJI_SIZE) -> Optional[Image.Image]:
    """
    Fallback: рендеринг emoji через Pilmoji (якщо CDN недоступний)

    Args:
        emoji: Emoji символ
        size: Розмір emoji

    Returns:
        PIL.Image or None: RGBA format image
    """
    try:
        from pilmoji import Pilmoji
        from PIL import ImageFont

        # Create blank image with transparent background
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))

        with Pilmoji(img) as pilmoji:
            # Try to load a good font
            try:
                font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', int(size * 0.7), index=0)
            except:
                font = ImageFont.load_default()

            # Render emoji
            pilmoji.text((size // 6, size // 6), emoji, font=font, emoji_scale_factor=1.0)

        # Ensure RGBA mode
        if img.mode != 'RGBA':
            img = img.convert('RGBA')

        return img

    except ImportError:
        print(f"  ⚠️ Pilmoji not available for fallback")
        return None
    except Exception as e:
        print(f"  ⚠️ Pilmoji rendering failed: {e}")
        return None


# ============================================================================
# MAIN: SMART EMOJI RENDERING
# ============================================================================

def get_emoji_image(emoji: str, size: int = DEFAULT_EMOJI_SIZE) -> Optional[Image.Image]:
    """
    Розумне завантаження emoji з пріоритетами:
    1. Twemoji PNG з CDN (кешовані локально)
    2. Fallback: Pilmoji рендеринг
    3. Fallback: None (skip emoji)

    Args:
        emoji: Emoji символ
        size: Розмір emoji

    Returns:
        PIL.Image or None
    """
    # Priority 1: Try Twemoji CDN (best quality, always works)
    img = download_emoji_png(emoji, size)
    if img:
        return img

    # Priority 2: Try Pilmoji fallback
    print(f"  ⚠️ CDN failed for {emoji}, trying Pilmoji fallback...")
    img = render_emoji_with_pilmoji(emoji, size)
    if img:
        return img

    # Priority 3: Give up
    print(f"  ❌ Failed to render emoji: {emoji}")
    return None


# ============================================================================
# BATCH DOWNLOAD (для першого запуску)
# ============================================================================

def preload_common_emoji():
    """
    Попередньо завантажує найпоширеніші emoji для швидкості
    """
    common_emoji = [
        # Mind-blowing / Shock
        '🤩', '😱', '🤯',

        # Energy / Hype
        '🔥', '💥', '⚡', '💪', '🚀',

        # Emotions - Positive
        '❤️', '👍', '✨', '😊', '😂', '🏆', '🎉',

        # Emotions - Negative
        '😨', '😰', '😬', '🕷️', '😢', '😭', '😠', '😤',

        # Money / Finance
        '💰', '💸', '💵',

        # Secrets / Knowledge
        '🤫', '🔍', '👀', '🧠', '💡', '🤔', '📚',

        # Warnings / Danger
        '⚠️', '☠️', '🚨', '❌', '💀',

        # Social / Trust
        '🫡', '🤝',

        # Performance / Achievement
        '🎯', '💯',

        # Time / Urgency
        '⏰', '📅', '⏳',

        # Misc Viral
        '😈'
    ]

    print(f"\n📦 Preloading {len(common_emoji)} common emoji...")

    success_count = 0
    for emoji in common_emoji:
        img = download_emoji_png(emoji)
        if img:
            success_count += 1

    print(f"✅ Preloaded {success_count}/{len(common_emoji)} emoji to cache")
    print(f"📁 Cache location: {EMOJI_CACHE_DIR}")


# ============================================================================
# CACHE MANAGEMENT
# ============================================================================

def clear_emoji_cache():
    """Очищує кеш emoji"""
    import shutil
    if EMOJI_CACHE_DIR.exists():
        shutil.rmtree(EMOJI_CACHE_DIR)
        EMOJI_CACHE_DIR.mkdir()
        print(f"✅ Emoji cache cleared")


def get_cache_size():
    """Повертає розмір кешу в MB"""
    total_size = sum(f.stat().st_size for f in EMOJI_CACHE_DIR.glob('*') if f.is_file())
    return total_size / (1024 * 1024)  # MB


def get_cache_stats():
    """Статистика кешу"""
    files = list(EMOJI_CACHE_DIR.glob('*.png'))
    size_mb = get_cache_size()

    print(f"\n📊 Emoji Cache Stats:")
    print(f"  📁 Location: {EMOJI_CACHE_DIR}")
    print(f"  📦 Cached emoji: {len(files)}")
    print(f"  💾 Size: {size_mb:.2f} MB")


# ============================================================================
# TEST
# ============================================================================

if __name__ == "__main__":
    print("🎨 Emoji Renderer Test")
    print("=" * 70)

    # Test single emoji
    print("\n📝 Test 1: Single emoji download")
    img = get_emoji_image('🔥', size=140)
    if img:
        print(f"✅ Successfully loaded: 🔥")
        print(f"   Size: {img.size}")

    # Test batch preload
    print("\n📝 Test 2: Batch preload")
    preload_common_emoji()

    # Show cache stats
    get_cache_stats()

    print("\n" + "=" * 70)
