# Trading Card Stack Sales Bot

A simple tool to post trading card stacks on X (Twitter) and track interest from potential buyers.

## How it works (simple steps)

1. **Make a folder for your stack** inside the `stacks/` folder
   - Example: `stacks/my-awesome-stack/`
2. **Put your card photos** in that folder (JPG, PNG, etc.)
3. **Run the posting tool** - it will:
   - Clean up your photos (remove private info, standardize format)
   - Post each photo to X with a message like:
     ```
     Stack 1 May 22, 2026
     Claim by replying
     $1 each

     ⚠️ THIS IS ONLY A TEST - THESE ARE NOT FOR SALE ⚠️

     Photo: front.jpg
     ```
4. **Check for replies** - people can reply to claim cards. Run the checker to see who's interested and save their responses.

## Setting up (one-time)

### What you need
- A free X (Twitter) account
- The `xurl` command line tool (already set up on your computer if you're using Hermes)
- ImageMagick (for processing photos - usually already installed)
- Python 3 (already installed on most computers)

### First run
1. Make sure you can post to X with `xurl`:
   ```bash
   xurl whoami
   ```
   Should show your account info (not an error).

2. Make sure ImageMagick works:
   ```bash
   convert --version
   ```
   Should show version info (not an error).

## Using the tool

### Adding your first stack
```
# 1. Create a stack folder
mkdir -p stacks/my-first-stack

# 2. Copy your card photos into that folder
cp /path/to/your/photos/* stacks/my-first-stack/

# 3. Go to the project folder
cd trading-cards

# 4. Run the poster
python3 sell_stack_photos.py
```

The tool will ask:
- **Stack ID**: Use a number (like 1 for your first stack)
- **Date**: When you're listing the cards (e.g., 05/22/2026)
- **Price**: How much each card costs (e.g., $1)

It will then post each photo to X.

### Checking who wants your cards
After people have had time to reply:
```bash
python3 check_replies.py
```
It will ask for:
- **Post ID**: The long number from your original post (you can get this from X)
- **Stack ID** (optional): If you give it, the tool will fill in the date and price automatically

It will save replies to `claims.csv` with:
- **username**: Who replied (their X handle)
- **datetime**: When they replied
- **reply**: What they said
- **postid**: Which post they replied to
- **post_text**: What your original post said

## What the tool does with your photos
To make sure X accepts your images, the tool automatically:
- Turns them into standard JPG format
- Removes private information (like where/when the photo was taken)
- Makes sure they're not too big (resizes if needed)
- Keeps them looking good while making them easy to upload

## Privacy and safety
- **No secrets in this code**: All your X account info stays in your existing `xurl` setup
- **Test mode disclaimer**: Every post says "THIS IS ONLY A TEST" so people know it's not real yet
- **Only local files**: The tool only reads from and writes to folders in this project
- **You control what's shared**: Only the photos you put in `stacks/` get posted

## Example: What you'll see
After setting up, your folders might look like:
```
trading-cards/
├── stacks/
│   └── my-first-stack/
│       ├── card1-front.jpg
│       ├── card1-back.jpg
│       └── card2.jpg
├── sell_stack_photos.py
├── check_replies.py
├── trading_cards.db          (keeps track of your stacks)
├── claims.csv                (fills up as people reply)
└── README.md
```

## When you're ready to go live
When you've tested everything and are ready to sell for real:
1. Remove the "THIS IS ONLY A TEST" line from `sell_stack_photos.py` (look for the emoji warning)
2. Consider adding payment instructions to your posts
3. You might want to track actual sales separately from interest

## Need help?
- If posts fail: Check that `xurl whoami` works
- If image errors: Make sure `convert` command works (ImageMagick)
- The tools print helpful error messages when things go wrong

This tool is meant to be simple, safe, and easy to use for anyone who wants to test interest in their trading card stacks before setting up a full store.