#!/usr/bin/env python3
"""
MVP Part 1: sell-stack-photos
Interactive trading card posting using Hermes + xurl
"""

import sqlite3
import subprocess
import os
import sys
from pathlib import Path
from datetime import datetime

BASE_DIR = Path("/home/yollama/trading-cards")
DB_PATH = BASE_DIR / "trading_cards.db"
STACKS_DIR = BASE_DIR / "stacks"

XURL = "/home/yollama/.local/bin/xurl"


def run_xurl(args):
    """Run xurl with correct HOME env for default profile auth"""
    env = os.environ.copy()
    env["HOME"] = "/home/yollama"
    cmd = [XURL] + args
    return subprocess.run(cmd, capture_output=True, text=True, env=env)


def get_user_input():
    print("\n=== Trading Card Stack Poster (MVP Part 1) ===\n")
    stack_id = input("Stack ID: ").strip()
    date = input("Date (e.g. 05/22/2026): ").strip()
    price = input("Price per card (e.g. $1): ").strip()
    return stack_id, date, price


def ensure_stack_exists(stack_id):
    stack_dir = STACKS_DIR / f"stack-{stack_id}"
    if not stack_dir.exists():
        print(f"Error: Folder {stack_dir} does not exist.")
        sys.exit(1)
    return stack_dir


def get_photos(stack_dir):
    photos = []
    for f in sorted(stack_dir.iterdir()):
        if f.suffix.lower() in ['.jpg', '.jpeg', '.png', '.webp']:
            photos.append(f)
    return photos


def save_stack_to_db(stack_id, date, price):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO stacks (stack_id, date, price)
        VALUES (?, ?, ?)
    """, (int(stack_id), date, price))
    conn.commit()
    conn.close()


def wait_for_media(media_id, max_attempts=60):
    """Poll media status until ready or timeout"""
    import time, json
    for attempt in range(max_attempts):
        result = run_xurl(["--app", "my-app", "media", "status", media_id])
        try:
            data = json.loads(result.stdout)
            state = data.get("data", {}).get("processing_info", {}).get("state")
            if state == "succeeded":
                return True
            if state == "failed":
                print("Media processing failed on X's side")
                return False
        except:
            # Status not found or other error - for images this often means ready
            if "Not found" in result.stdout or result.returncode != 0:
                return True
            pass
        print(f"  Media still processing... (attempt {attempt+1}/{max_attempts})")
        time.sleep(3)
    print("Media processing timed out")
    return False


def prepare_image_for_upload(photo_path):
    """Convert image to clean RGB JPEG using ImageMagick"""
    import tempfile, subprocess
    temp_file = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False)
    temp_path = temp_file.name
    temp_file.close()

    # Convert to clean RGB JPEG, strip metadata, resize if needed
    cmd = [
        "convert",
        str(photo_path),
        "-colorspace", "sRGB",
        "-strip",
        "-resize", "1200x1200>",
        "-quality", "90",
        temp_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"ImageMagick conversion failed: {result.stderr}")
        return str(photo_path)  # fallback to original

    print(f"Image sanitized for upload: {temp_path}")
    return temp_path


def upload_media(photo_path):
    """Upload photo using xurl and return media_id"""
    prepared_path = prepare_image_for_upload(photo_path)
    result = run_xurl([
        "--app", "my-app", "media", "upload",
        "--category", "tweet_image", "--media-type", "image/jpeg",
        prepared_path
    ])

    if result.returncode != 0:
        print(f"Media upload failed for {photo_path}")
        print(result.stderr)
        return None

    import json
    output = result.stdout.strip()
    try:
        decoder = json.JSONDecoder()
        data, idx = decoder.raw_decode(output)
        media_id = data.get("data", {}).get("id") or data.get("id")
        if media_id:
            print(f"Media uploaded successfully! Media ID: {media_id}")
            print("Waiting for media processing to complete...")
            if wait_for_media(media_id):
                return media_id
            else:
                print("Media processing timed out or failed")
                return None
    except Exception as e:
        print(f"Could not parse media response: {e}")
        print("Raw output:", output)
        return None

    print("Upload response did not contain a media id")
    print(output)
    return None


def create_post_text(stack_id, date, price, photo_name):
    return f"""Stack {stack_id} {date}
Claim by replying
{price} each

⚠️ THIS IS ONLY A TEST - THESE ARE NOT FOR SALE ⚠️

Photo: {photo_name}"""


def post_to_x(text, media_id):
    result = run_xurl(["--app", "my-app", "post", text, "--media-id", media_id])

    print("=== Post command debug ===")
    print("Return code:", result.returncode)
    print("stdout:", result.stdout)
    print("stderr:", result.stderr)
    print("==========================")

    if result.returncode != 0:
        print("Post failed")
        return None

    import json
    try:
        data = json.loads(result.stdout)
        post_id = data.get("data", {}).get("id")
        return post_id
    except Exception as e:
        print("Could not parse post response:", e)
        return None


def main():
    stack_id, date, price = get_user_input()

    stack_dir = ensure_stack_exists(stack_id)
    photos = get_photos(stack_dir)

    if not photos:
        print(f"No photos found in {stack_dir}")
        return

    print(f"\nFound {len(photos)} photos in stack-{stack_id}")
    save_stack_to_db(stack_id, date, price)

    for photo in photos:
        print(f"\nProcessing: {photo.name}")

        media_id = upload_media(photo)
        if not media_id:
            print(f"  Skipping {photo.name} due to upload failure")
            continue

        text = create_post_text(stack_id, date, price, photo.name)
        post_id = post_to_x(text, media_id)

        if post_id:
            print(f"  Posted successfully! Post ID: {post_id}")
        else:
            print(f"  Post may have failed for {photo.name}")


if __name__ == "__main__":
    main()