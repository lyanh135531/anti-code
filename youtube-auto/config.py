"""
==========================================================
  YOUTUBE AUTO PIPELINE - CẤU HÌNH CHÍNH
==========================================================
  Điền API Keys vào file .env (xem .env.example)
  Hoặc điền trực tiếp vào phần "API KEYS" dưới đây
==========================================================
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file nếu có
load_dotenv()

# ============================================================
# API KEYS - Điền vào đây hoặc dùng file .env
# ============================================================
# AI providers
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_TEXT_MODEL = os.getenv("GEMINI_TEXT_MODEL", "gemini-3.1-flash-lite").strip()
CLOUDFLARE_ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
CLOUDFLARE_API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN", "").strip()
CLOUDFLARE_TEXT_MODEL = os.getenv(
    "CLOUDFLARE_TEXT_MODEL", "@cf/meta/llama-3.3-70b-instruct-fp8-fast"
).strip()
CLOUDFLARE_VERIFIER_MODEL = os.getenv(
    "CLOUDFLARE_VERIFIER_MODEL", "@cf/meta/llama-3.3-70b-instruct-fp8-fast"
).strip()
CLOUDFLARE_IMAGE_MODEL = os.getenv(
    "CLOUDFLARE_IMAGE_MODEL", "@cf/black-forest-labs/flux-2-klein-4b"
).strip()

# Facebook Page Reels
FACEBOOK_PAGE_ID = os.getenv("FACEBOOK_PAGE_ID", "").strip()
FACEBOOK_PAGE_ACCESS_TOKEN = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN", "").strip()
FACEBOOK_GRAPH_API_VERSION = os.getenv("FACEBOOK_GRAPH_API_VERSION", "v26.0").strip()

# ============================================================
# ĐƯỜNG DẪN THƯ MỤC
# ============================================================
BASE_DIR       = Path(__file__).parent
OUTPUT_DIR     = BASE_DIR / "output"
ASSETS_DIR     = BASE_DIR / "assets"
FONTS_DIR      = ASSETS_DIR / "fonts"
MUSIC_DIR      = ASSETS_DIR / "music"
LOGS_DIR       = BASE_DIR / "logs"

# Tự động tạo thư mục nếu chưa có
for d in [
    OUTPUT_DIR / "scripts", OUTPUT_DIR / "audio",
    OUTPUT_DIR / "images",  OUTPUT_DIR / "videos",
    OUTPUT_DIR / "thumbnails", OUTPUT_DIR / "shorts",
    FONTS_DIR, MUSIC_DIR, LOGS_DIR
]:
    d.mkdir(parents=True, exist_ok=True)

# ============================================================
# CÀI ĐẶT YOUTUBE SHORTS (9:16) — SẢN PHẨM DUY NHẤT
# ============================================================
SHORTS_WIDTH      = 1080
SHORTS_HEIGHT     = 1920
SHORTS_FPS        = 24
SHORTS_MAX_IMAGES = 9        # Số cảnh tối đa cho một Short
FADE_DURATION     = 0.5      # Giây fade chuyển cảnh
MUSIC_VOLUME      = 0.4     # Âm lượng nhạc nền cho Shorts

# Long-form is an independent entry point; these values do not alter Shorts.
LONG_WIDTH            = 1920
LONG_HEIGHT           = 1080
LONG_FPS              = 24
LONG_MIN_DURATION     = 300
LONG_MAX_DURATION     = 420
LONG_MIN_IMAGES       = 24
LONG_MAX_IMAGES       = 28
LONG_TARGET_IMAGES    = 24
LONG_MUSIC_VOLUME     = 0.10
LONG_PUBLISH_TIMEZONE = "America/New_York"
LONG_PUBLISH_HOUR     = 19
LONG_PUBLISH_WEEKDAYS = (2, 6)  # Wednesday, Sunday (Python weekday values)

# ============================================================
# CÀI ĐẶT SLEEP & AMBIENT BIBLE (1-2 GIỜ)
# ============================================================
SLEEP_WIDTH            = 1920
SLEEP_HEIGHT           = 1080
SLEEP_FPS              = 24
SLEEP_MIN_DURATION     = 3600   # 1 giờ (giây)
SLEEP_MAX_DURATION     = 7200   # 2 giờ (giây)
SLEEP_TARGET_DURATION  = int(os.getenv("SLEEP_TARGET_DURATION", "5400"))  # 1.5 giờ (90 phút)
SLEEP_MIN_IMAGES       = 4
SLEEP_MAX_IMAGES       = 6
SLEEP_IMAGE_DURATION   = 40.0   # Mỗi ảnh hiển thị 40 giây trong clip lặp nền
SLEEP_CROSSFADE        = 3.0    # 3 giây crossfade mượt mà
SLEEP_MUSIC_VOLUME     = 0.22   # Âm lượng nhạc thiền / tiếng mưa nhẹ nhàng
SLEEP_VOICE            = os.getenv("SLEEP_VOICE", "en-US-ChristopherNeural")  # Giọng nam Mỹ trầm ấm
SLEEP_TTS_RATE         = "-15%"
SLEEP_TTS_PITCH        = "-2Hz"
SLEEP_PUBLISH_TIMEZONE = "America/New_York"
SLEEP_PUBLISH_HOUR     = 21     # 21:00 (9:00 PM) NY time - trước giờ đi ngủ
SLEEP_PUBLISH_WEEKDAYS = (0, 1, 2, 3, 4, 5, 6) # Đăng mỗi ngày (Thứ Hai đến Chủ Nhật)

# Giữ lại các alias để không bị lỗi import cũ trong các module khác
FPS          = SHORTS_FPS
MAX_IMAGES   = SHORTS_MAX_IMAGES
VIDEO_WIDTH  = SHORTS_WIDTH
VIDEO_HEIGHT = SHORTS_HEIGHT

# ============================================================
# CÀI ĐẶT GIỌNG ĐỌC (Edge TTS - Microsoft, miễn phí)
# ============================================================
TTS_VOICE = "en-US-AndrewMultilingualNeural"
# Gợi ý giọng Nam (Male) tiếng Anh:
# "en-US-GuyNeural"         - Giọng nam Mỹ (Rất phổ biến, trầm ấm)
# "en-US-BrianNeural"       - Giọng nam Mỹ (Rõ ràng, chuyên nghiệp)
# "en-US-EricNeural"        - Giọng nam Mỹ (Trẻ trung)
# "en-GB-RyanNeural"        - Giọng nam Anh (Lịch lãm)
# "en-US-AndrewMultilingualNeural" - Giọng nam đa ngôn ngữ (Tốt)
# Gợi ý giọng Nữ (Female):
# "en-US-AriaNeural"       - Giọng nữ Mỹ (Mặc định)
# "en-GB-SoniaNeural"      - Giọng nữ Anh
# "en-AU-NatashaNeural"    - Giọng nữ Úc
TTS_RATE   = "-5%"    # Chậm hơn 5% cho dễ nghe
TTS_PITCH  = "+0Hz"

# ============================================================
# CÀI ĐẶT KÊNH YOUTUBE
# ============================================================
CHANNEL_NAME       = "Spiritus"   # Tên kênh của bạn
YOUTUBE_CATEGORY   = "27"                   # 27 = Education
YOUTUBE_LANGUAGE   = "en"
YOUTUBE_PRIVACY    = "public"               # "public", "unlisted", "private"
YOUTUBE_LICENSE    = "youtube"              # "youtube" hoặc "creativeCommon"

# Tags chung cho mọi video
BASE_TAGS = [
    "christianity", "jesus", "bible", "god", "faith",
    "christian", "scripture", "gospel", "holy spirit", "christ",
    "biblical", "prayer", "divine", "holy", "salvation"
]

# ============================================================
# CÀI ĐẶT THUMBNAIL
# ============================================================
THUMB_WIDTH   = 1280
THUMB_HEIGHT  = 720
THUMB_FONT_SIZE_TITLE  = 72
THUMB_FONT_SIZE_SUBTITLE = 36
THUMB_OVERLAY_ALPHA    = 140  # 0-255, độ tối của overlay

# Màu sắc thumbnail theo tôn giáo
RELIGION_COLORS = {
    "Buddhism":    {"primary": (255, 153, 0),   "secondary": (139, 69, 19)},   # Cam vàng
    "Christianity":{"primary": (30, 100, 200),  "secondary": (200, 150, 50)},  # Xanh vàng
    "Islam":       {"primary": (0, 128, 0),      "secondary": (200, 160, 0)},   # Xanh lá vàng
    "Hinduism":    {"primary": (220, 50, 50),    "secondary": (255, 140, 0)},   # Đỏ cam
    "World":       {"primary": (80, 50, 140),    "secondary": (200, 100, 50)},  # Tím cam
}

# ============================================================
# AI models are configured through environment variables above.

# ============================================================
# PHONG CÁCH TẠO ẢNH (IMAGE STYLE PRESETS)
# Options: "renaissance", "cinematic", "digital_art", "abstract_oil"
# ============================================================
IMAGE_STYLE_PRESET = os.getenv("IMAGE_STYLE_PRESET", "renaissance").strip()

# ============================================================
# CHỦ ĐỀ VIDEO
# ============================================================
TARGET_RELIGION = "Christianity"
