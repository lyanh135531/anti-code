"""
==========================================================
  MODULE: SHORTS MAKER
  Tạo YouTube Shorts (1080x1920, dưới 60 giây) từ video chính
==========================================================
"""

import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


def create_shorts_from_video(
    main_video_path:  str | Path,
    audio_path:       str | Path,
    output_path:      str | Path,
    max_duration:     float = 58.0,
    W: int = 1080,
    H: int = 1920,
    fps: int = 24,
    channel_name: str = "Sacred Wisdom Daily",
    music_path:   str | Path = None,
    music_volume: float = 0.10,
) -> str:
    """
    Tạo YouTube Shorts 9:16 từ video 16:9 chính.
    Crop ảnh giữa + thêm blur background + audio ngắn.
    
    Args:
        main_video_path: Video gốc 1920x1080
        audio_path:      Audio ngắn (từ shorts script)
        output_path:     Đường dẫn lưu shorts
        max_duration:    Thời lượng tối đa (< 60s)
        
    Returns:
        Đường dẫn file shorts
    """
    try:
        from moviepy import (
            VideoFileClip, AudioFileClip, VideoClip,
            CompositeVideoClip, ColorClip, vfx, CompositeAudioClip, afx
        )
        import numpy as np
        from PIL import Image, ImageFilter, ImageDraw, ImageFont
    except ImportError as e:
        raise ImportError(f"Import lỗi khi dựng Shorts: {e}") from e

    output_path = Path(output_path)
    logger.info(f"Tạo Shorts: {output_path.name}")

    # ── 1. Load main video ────────────────────────────────
    main_clip = VideoFileClip(str(main_video_path))
    main_dur  = min(main_clip.duration, max_duration)

    # ── 2. Load shorts audio ──────────────────────────────
    shorts_audio = AudioFileClip(str(audio_path))
    audio_dur    = min(shorts_audio.duration, max_duration)
    final_dur    = min(main_dur, audio_dur)

    shorts_audio = shorts_audio.subclipped(0, final_dur)

    # ── 2b. Ghép nhạc nền ──────────────────────────────────
    if music_path and os.path.exists(music_path):
        try:
            music_clip = AudioFileClip(str(music_path)).with_volume_scaled(music_volume)
            if music_clip.duration < final_dur:
                music_clip = music_clip.with_effects([afx.AudioLoop(duration=final_dur)]).subclipped(0, final_dur)
            else:
                music_clip = music_clip.subclipped(0, final_dur)
            shorts_audio = CompositeAudioClip([shorts_audio, music_clip])
            logger.info(f"Đã thêm nhạc nền cho Shorts.")
        except Exception as e:
            logger.warning(f"Không thể thêm nhạc nền vào Shorts: {e}")

    # ── 3. Tạo video Shorts bằng PIL frame-by-frame ───────
    # Lấy video gốc 1920x1080 và tạo layout 1080x1920:
    #   - Top 60%: Crop giữa video gốc → 1080x1152
    #   - Bottom 40%: Blur version của video + text overlay

    main_clip_trimmed = main_clip.subclipped(0, final_dur)

    def make_shorts_frame(t):
        # Lấy frame gốc
        src_frame = main_clip_trimmed.get_frame(t)  # (1080, 1920, 3)
        src_pil   = Image.fromarray(src_frame.astype(np.uint8))

        # Vertical canvas
        canvas = Image.new("RGB", (W, H), (0, 0, 0))

        # ── Phần trên: Crop center của video gốc ───────────
        # Crop 1920x1080 → 1080x607 (giữ tỷ lệ 16:9, chiều ngang = 1080)
        crop_w = W                          # 1080
        crop_h = int(W * 9 / 16)           # 607
        src_w, src_h = src_pil.size        # 1920, 1080

        left   = (src_w - crop_w) // 2
        top    = (src_h - crop_h) // 2
        cropped = src_pil.crop((left, top, left + crop_w, top + crop_h))

        # Scale lên để lấp 60% chiều cao canvas
        top_h   = int(H * 0.6)             # 1152
        cropped = cropped.resize((W, top_h), Image.LANCZOS)
        canvas.paste(cropped, (0, 0))

        # ── Phần dưới: Blur background ─────────────────────
        bottom_h = H - top_h               # 768
        blur_src = src_pil.resize((W, bottom_h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(15))
        # Tối blur
        from PIL import ImageEnhance
        blur_src = ImageEnhance.Brightness(blur_src).enhance(0.4)
        canvas.paste(blur_src, (0, top_h))

        # ── Separator line ─────────────────────────────────
        draw = ImageDraw.Draw(canvas)
        draw.rectangle([(0, top_h - 3), (W, top_h + 3)], fill=(255, 200, 50))

        # ── Channel name ───────────────────────────────────
        from config import FONTS_DIR
        font_ch_path = FONTS_DIR / "arialbd.ttf"
        try:
            if font_ch_path.exists():
                font_ch = ImageFont.truetype(str(font_ch_path), 32)
            elif os.name == 'nt' and os.path.exists("C:/Windows/Fonts/arialbd.ttf"):
                font_ch = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 32)
            else:
                font_ch = ImageFont.load_default()
        except Exception:
            font_ch = ImageFont.load_default()

        ch_text = f"| {channel_name}"
        draw.text((W//2 - 120, top_h + 30), ch_text, font=font_ch, fill=(255, 220, 100))

        # ── Shorts label ───────────────────────────────────
        font_sub_path = FONTS_DIR / "arial.ttf"
        try:
            if font_sub_path.exists():
                font_sub = ImageFont.truetype(str(font_sub_path), 26)
            elif os.name == 'nt' and os.path.exists("C:/Windows/Fonts/arial.ttf"):
                font_sub = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 26)
            else:
                font_sub = ImageFont.load_default()
        except Exception:
            font_sub = ImageFont.load_default()

        draw.text((W//2 - 80, H - 120), "👍 Like & Follow", font=font_sub, fill=(200, 200, 200))

        return np.array(canvas, dtype=np.uint8)

    # Tạo VideoClip
    shorts_clip = VideoClip(make_shorts_frame, duration=final_dur).with_fps(fps)
    shorts_clip = shorts_clip.with_audio(shorts_audio)

    # Fade in/out
    shorts_clip = shorts_clip.with_effects([vfx.FadeIn(0.5), vfx.FadeOut(0.5)])

    # ── 4. Export ──────────────────────────────────────────
    logger.info(f"Đang export Shorts ({final_dur:.1f}s)...")
    shorts_clip.write_videofile(
        str(output_path),
        codec         = "libx264",
        audio_codec   = "aac",
        bitrate       = "4000k",    # Shorts cần bitrate cao hơn
        audio_bitrate = "128k",
        preset        = "fast",
        logger        = None
    )

    if music_path and os.path.exists(music_path):
        try:
            music_clip.close()
        except: pass
    
    try:
        shorts_audio.close()
    except: pass

    main_clip.close()
    shorts_clip.close()
    main_clip_trimmed.close()

    size_mb = output_path.stat().st_size / 1024 / 1024
    logger.info(f"✅ Shorts hoàn thành: {output_path.name} ({size_mb:.1f} MB)")
    return str(output_path)


def create_shorts_from_images(
    image_paths:  list[str],
    audio_path:   str | Path,
    output_path:  str | Path,
    channel_name: str = "Sacred Wisdom",
    fps: int     = 24,
    W: int       = 1080,
    H: int       = 1920,
    vtt_path:    str = None,
    music_path:   str | Path = None,
    music_volume: float = 0.15,
    scene_lines: list[str] | None = None,
    bible_reference: str | None = None,
) -> str:
    """Render narration-led portrait shots, phrase captions and a ducked score."""
    from bisect import bisect_right
    from contextlib import ExitStack
    from tempfile import TemporaryDirectory
    import numpy as np
    from moviepy import AudioFileClip, AudioClip, VideoClip, CompositeAudioClip, concatenate_audioclips, afx
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    from config import FONTS_DIR
    from modules.subtitle_parser import align_scene_timing, parse_srt_to_phrases

    if not image_paths or (scene_lines is not None and len(scene_lines) != len(image_paths)):
        raise ValueError("Expected one image per spoken scene")
    phrases = parse_srt_to_phrases(vtt_path)
    with ExitStack() as stack:
        voice = stack.enter_context(AudioFileClip(str(audio_path)))
        duration = min(59.0, voice.duration)
        if scene_lines is None:
            starts = [i * duration / len(image_paths) for i in range(len(image_paths))]
            captions = phrases
        else:
            starts, captions = align_scene_timing(scene_lines, phrases)
            if starts[-1] >= duration or captions[-1].end > duration + 0.10:
                raise ValueError("Storyboard runs beyond narration duration")
        soundtrack = voice.subclipped(0, duration)
        if scene_lines and len(starts) > 1:
            # Hold the preceding image for a breath before the closing reflection.
            cut = starts[-1]
            pause = min(.55, 59.0 - duration)
            if pause > 0:
                silence = AudioClip(lambda t: np.zeros(np.shape(t) + (voice.nchannels,)),
                                    duration=pause, fps=voice.fps)
                soundtrack = concatenate_audioclips([voice.subclipped(0, cut), silence,
                                                      voice.subclipped(cut, duration)])
                for cue in captions:
                    if cue.start >= cut:
                        cue.start += pause
                        cue.end += pause
                starts[-1] += pause
                duration += pause
        ends = starts[1:] + [duration]
        frames = []
        for path in image_paths:
            with Image.open(path) as image:
                frames.append(ImageOps.fit(image.convert("RGB"), (W, H), method=Image.Resampling.LANCZOS))

        font = ImageFont.truetype(str(FONTS_DIR / "arialbd.ttf"), max(12, round(W * .055)))
        reference_font = font.font_variant(size=max(12, round(W * .037)))
        caption_starts = [c.start for c in captions]
        caption_layers = []
        for cue in captions:
            layer = Image.new("RGBA", (W, H // 3))
            draw = ImageDraw.Draw(layer)
            lines = [""]
            for word in cue.words:
                candidate = (lines[-1] + " " + word.word).strip()
                if lines[-1] and draw.textlength(candidate, font=font) > W * .77:
                    lines.append(word.word)
                else:
                    lines[-1] = candidate
            draw.multiline_text((W * .47, layer.height / 2), "\n".join(lines), font=font,
                                fill="white", stroke_width=max(1, round(W / 420)),
                                stroke_fill="#211912", anchor="mm", align="center", spacing=5)
            box = layer.getbbox()
            caption_layers.append((layer.crop(box), (box[0], round(H * .53) + box[1])))

        def make_frame(t):
            index = bisect_right(starts, t) - 1
            frame = frames[index]
            if index != len(frames) - 1:
                progress = (t - starts[index]) / (ends[index] - starts[index])
                inset = .028 * (progress if index % 2 == 0 else 1 - progress)
                frame = frame.resize((W, H), Image.Resampling.BICUBIC,
                                     box=(W * inset, H * inset, W * (1-inset), H * (1-inset)))
            else:
                frame = frame.copy()
                if bible_reference:
                    ImageDraw.Draw(frame).text((W * .47, H * .77), bible_reference,
                                               font=reference_font, fill="#fff2d6", anchor="mm",
                                               stroke_width=max(1, W // 480), stroke_fill="#211912")
            cue = bisect_right(caption_starts, t) - 1
            if cue >= 0 and t < captions[cue].end:
                layer, pos = caption_layers[cue]
                frame.paste(layer, pos, layer)
            return np.asarray(frame)

        if music_path and Path(music_path).is_file():
            music = stack.enter_context(AudioFileClip(str(music_path)))
            bed = music.with_effects([afx.AudioLoop(duration=duration)])
            # A short attack and slow release keep the score steady between syllables.
            step = .04
            times = np.arange(0, duration, step)
            samples = soundtrack.to_soundarray(fps=4000)
            gains = []
            level = .35
            for i in range(len(times)):
                window = samples[i*160:(i+1)*160]
                speaking = window.size and np.sqrt(np.mean(window ** 2)) > .012
                target = .26 if speaking else .70
                level += (target - level) * (.8 if speaking else .09)
                gains.append(level * music_volume)

            def duck(get_frame, t):
                gain = np.interp(t, times, gains)
                return get_frame(t) * (gain if np.ndim(t) == 0 else gain[:, None])

            soundtrack = CompositeAudioClip([soundtrack, bed.transform(duck)])
        clip = stack.enter_context(VideoClip(make_frame, duration=duration).with_fps(fps))
        with TemporaryDirectory() as temp:
            mixed_audio = str(Path(temp) / "mix.m4a")
            soundtrack.write_audiofile(
                mixed_audio, fps=48000, codec="aac", bitrate="192k", logger=None,
                ffmpeg_params=["-af", "loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", "48000"],
            )
            clip.write_videofile(str(output_path), codec="libx264", audio=mixed_audio,
                                 audio_codec="copy", bitrate="6000k", preset="medium", logger=None)
    return str(output_path)
