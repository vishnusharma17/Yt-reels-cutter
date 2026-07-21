#!/usr/bin/env python3
import os
import ssl
import argparse
import subprocess
from moviepy import VideoFileClip, CompositeVideoClip, ImageClip
from PIL import Image, ImageDraw, ImageFont

ssl._create_default_https_context = ssl._create_unverified_context


# ------------------ CREATE SUBSCRIBE TEXT IMAGE ------------------
def create_text_image(text, width=1080, height=220):
    """Create transparent PNG with large SUBSCRIBE text (Pillow 10 compatible)."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    font_size = 150

    try:
        font = ImageFont.truetype(
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            font_size
        )
    except:
        font = ImageFont.load_default()

    # Pillow 10+ API
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    draw.text(
        ((width - text_w) / 2, (height - text_h) / 2),
        text,
        font=font,
        fill="white"
    )

    img_path = "subscribe_text.png"
    img.save(img_path)
    return img_path


# ------------------ DOWNLOAD ------------------
def download_youtube(url, output_dir="downloads"):
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "video_temp.mp4")

    print("[+] Downloading video...")

    cookies = ["--cookies", "cookies.txt"] if os.path.exists("cookies.txt") else []

    cmd = [
    "yt-dlp",
    *cookies,
    "--extractor-args", "youtube:player_client=android",
    "-f", "bv*+ba/best",
    "--merge-output-format", "mp4",
    "-o", output_path,
    url
]


    subprocess.run(cmd, check=True)

    # ---- SAFETY CHECK ----
    if os.path.getsize(output_path) < 500_000:
        raise RuntimeError(
            "❌ Downloaded file is NOT a valid video (audio-only). "
            "Try another URL or update yt-dlp."
        )

    return output_path

# ------------------ FORMAT VIDEO ------------------
def format_full_video(clip):
    TARGET_W, TARGET_H = 1080, 1920

    # ---- Crop video to 9:16 ----
    clip_ratio = clip.w / clip.h
    target_ratio = TARGET_W / TARGET_H

    if clip_ratio > target_ratio:
        new_w = int(clip.h * target_ratio)
        clip_cropped = clip.cropped(
            width=new_w, height=clip.h,
            x_center=clip.w // 2, y_center=clip.h // 2
        )
    else:
        new_h = int(clip.w / target_ratio)
        clip_cropped = clip.cropped(
            width=clip.w, height=new_h,
            x_center=clip.w // 2, y_center=clip.h // 2
        )

    clip_cropped = clip_cropped.resized(height=TARGET_H)
    clip_cropped = clip_cropped.with_duration(clip.duration)

    # ---------- PIL TEXT IMAGE ----------
    text_img = create_text_image("SUBSCRIBE", width=1080, height=220)
    text_clip = ImageClip(text_img).with_duration(clip.duration)

    # bottom position
    bottom_padding = 60
    y_pos = TARGET_H - 220 - bottom_padding

    text_clip = text_clip.with_position(("center", y_pos))

    # ---------- FINAL VIDEO ----------
    final = CompositeVideoClip(
        [clip_cropped, text_clip],
        size=(TARGET_W, TARGET_H)
    )

    return final


# ------------------ MAIN ------------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    args = parser.parse_args()

    video_path = download_youtube(args.url)
    clip = VideoFileClip(video_path)

    final_video = format_full_video(clip)

    os.makedirs("output", exist_ok=True)
    out_file = "output/final_shorts.mp4"

    final_video.write_videofile(
        out_file,
        codec="libx264",
        audio_codec="aac",
        fps=30
    )

    clip.close()
    final_video.close()

    print(f"\n[✓] SAVED → {out_file}\n")


if __name__ == "__main__":
    main()

# source venv/bin/activate
# python3 shorts_maker.py --url "https://www.youtube.com/shorts/8zkz2VreSds"
# python3 shorts_maker.py --url "https://www.youtube.com/shorts/8zkz2VreSds"
# yt-dlp \
# --extractor-args "youtube:player_client=android" \
# -f "bv*+ba/best" \
# https://www.youtube.com/shorts/xyzK27xtXyg

# yt-dlp -f "bv*+ba/best" --merge-output-format mp4 \
# "https://www.youtube.com/watch?v=_XhytWqyXVc"

