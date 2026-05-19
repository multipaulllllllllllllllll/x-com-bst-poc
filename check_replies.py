#!/usr/bin/env python3
"""
Check for replies/claims on a trading card stack post.
If replies found, save details to claims.csv with columns:
username, datetime, reply, postid, post_text
"""

import subprocess
import os
import json
import csv
from pathlib import Path
from datetime import datetime

BASE_DIR = Path("/home/yollama/trading-cards")
DB_PATH = BASE_DIR / "trading_cards.db"
CLAIMS_CSV = BASE_DIR / "claims.csv"

XURL = "/home/yollama/.local/bin/xurl"


def run_xurl(args):
    env = os.environ.copy()
    env["HOME"] = "/home/yollama"
    cmd = [XURL] + args
    return subprocess.run(cmd, capture_output=True, text=True, env=env)


def get_username_from_id(user_id):
    """Given a numeric user ID, return the username (screen name)"""
    result = run_xurl(["--app", "my-app", f"/2/users/{user_id}"])
    if result.returncode != 0:
        return None
    try:
        data = json.loads(result.stdout)
        return data.get("data", {}).get("username")
    except Exception:
        return None


def get_post_text(post_id):
    """Fetch the original tweet text given post ID"""
    result = run_xurl(["--app", "my-app", "read", post_id])
    if result.returncode != 0:
        return ""
    try:
        data = json.loads(result.stdout)
        return data.get("data", {}).get("text", "")
    except Exception:
        return ""  # fallback


def check_replies(post_id):
    """Search for replies using conversation_id and return list of repliers with usernames"""
    query = f"conversation_id:{post_id}"
    result = run_xurl(["--app", "my-app", "search", query, "-n", "20"])

    if result.returncode != 0:
        print("Search failed:", result.stderr)
        return []

    try:
        data = json.loads(result.stdout)
    except:
        print("Could not parse search results")
        print(result.stdout)
        return []

    replies = []
    tweets = data.get("data", []) if isinstance(data.get("data"), list) else []
    if not tweets and "data" in data:
        tweets = [data["data"]] if isinstance(data["data"], dict) else []

    for tweet in tweets:
        author_id = tweet.get("author_id")
        text = tweet.get("text", "")
        created = tweet.get("created_at", "")
        username = None
        if author_id:
            username = get_username_from_id(author_id)
        replies.append({
            "post_id": post_id,
            "replier_id": author_id,
            "replier_username": username,
            "reply_text": text,
            "created_at": created
        })

    return replies


def save_claims_to_csv(replies, post_text):
    if not replies:
        return

    file_exists = CLAIMS_CSV.exists()

    with open(CLAIMS_CSV, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "username", "datetime", "reply", "postid", "post_text"
        ])
        if not file_exists:
            writer.writeheader()
        for r in replies:
            writer.writerow({
                "username": r.get("replier_username") or "",
                "datetime": r.get("created_at") or "",
                "reply": r.get("reply_text") or "",
                "postid": r.get("post_id") or "",
                "post_text": post_text
            })

    print(f"Saved {len(replies)} claim(s) to {CLAIMS_CSV}")


def main():
    print("\n=== Check Replies / Claims ===\n")
    post_id = input("Post ID to check: ").strip()
    if not post_id:
        print("Post ID required.")
        return

    # Fetch original post text
    post_text = get_post_text(post_id)
    if post_text:
        print(f"Original post text: {post_text[:80]}{'...' if len(post_text) > 80 else ''}")
    else:
        print("Warning: could not fetch original post text.")

    print(f"\nSearching for replies to post {post_id}...")
    replies = check_replies(post_id)

    if replies:
        print(f"\nFound {len(replies)} reply/replies:")
        for r in replies:
            print(f"  - Replier ID: {r['replier_id']}")
            if r['replier_username']:
                print(f"    Username: @{r['replier_username']}")
            else:
                print(f"    Username: (could not resolve)")
            print(f"    Text: {r['reply_text'][:80]}...")
        save_claims_to_csv(replies, post_text)
    else:
        print("No replies found.")


if __name__ == "__main__":
    main()