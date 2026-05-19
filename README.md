# Trading Card Stack Sales Bot

A simple tool to post trading card stacks on X (Twitter) and track interest.

## How it works

1. You create a folder for your card stack (like `stacks/stack-1/`)
2. You put photos of the cards in that folder
3. You run the tool to post each photo to X with a standard message
4. The tool watches for replies (people claiming cards) and saves them to a CSV file

## Setup

### Prerequisites
- You need to have the `xurl` command line tool installed and configured for your X account
- You need ImageMagick installed (for image processing)
- You need Python 3 installed

### First-time setup
1. Clone or copy this repository to your computer
2. Make sure `xurl` is configured for your X account (run `xurl whoami` to test)
3. Make sure ImageMagick is installed (`convert --version` should work)

## Usage

### Adding a new stack
1. Create a folder inside `stacks/` for your stack, for example:
   ```
   stacks/
   └── stack-1/
       ├── main.jpg
       ├── A1.jpg
       └── A2.jpg
   ```
   Put your card photos in this folder (any .jpg, .jpeg, .png, or .webp files)

2. Run the posting tool:
   ```bash
   cd /path/to/this/project
   python3 sell_stack_photos.py
   ```

3. The tool will ask you for:
   - Stack ID (e.g., 1 for stack-1)
   - Date (e.g., 05/22/2026)
   - Price per card (e.g., $1)

4. For each photo, the tool will:
   - Clean up the image (remove metadata, standardize format)
   - Upload it to X
   - Post it with a message like:
     ```
     Stack 1 05/22/2026
     Claim by replying
     $1 each

     ⚠️ THIS IS ONLY A TEST - THESE ARE NOT FOR SALE ⚠️

     Photo: A1.jpg
     ```

### Checking for claims (replies)
After posting, people can reply to your post to claim cards. To check for replies:

```bash
python3 check_replies.py
```

The tool will ask for:
- The Post ID (from your original post)
- Optional: Stack ID (to look up date/price from database)

It will then:
- Search for replies to your post
- For each reply, find the username of the person who replied
- Save the results to `claims.csv` with columns:
  - username (the replier's X handle)
  - datetime (when they replied)
  - reply (what they said)
  - postid (the original post ID)
  - post_text (the text of your original post)

## Files in this project

- `sell_stack_photos.py`: The main tool for posting card stacks
- `check_replies.py`: Tool to check for and record replies/claims
- `trading_cards.db`: SQLite database that stores stack information (date, price)
- `claims.csv`: CSV file that records all claimed cards (created automatically)
- `stacks/`: Folder where you put your card stack folders

## How it handles images
To avoid problems with X's image processing, the tool automatically:
- Converts images to RGB JPEG format
- Strips metadata (like camera info, GPS, etc.)
- Resizes large images to fit within 1200x1200 pixels
- Sets quality to 90% (good balance of quality and file size)

## Safety notes
- The posts include a clear disclaimer: "THIS IS ONLY A TEST - THESE ARE NOT FOR SALE"
- No API keys or secrets are stored in this repository
- All authentication is handled by your pre-configured `xurl` tool
- The tool only reads from and writes to the local project directory

## Example workflow
```
# 1. Prepare your stack
mkdir -p stacks/stack-2
cp /path/to/your/card/photos/* stacks/stack-2/

# 2. Post the stack
cd trading-cards
python3 sell_stack_photos.py
#   Enter: Stack ID=2, Date=05/23/2026, Price=$2

# 3. Later, check for claims
python3 check_replies.py
#   Enter the Post ID from the previous step
#   (Optional) Enter Stack ID=2 to get date/price from database
```

## Troubleshooting
- If posts fail: Check that `xurl whoami` works and shows your account
- If image uploads fail: Make sure ImageMagick is installed (`which convert`)
- If you get authentication errors: Run `xurl auth status` to check your xurl setup
- For detailed error messages: The scripts print debug information when they run

## License
This project is open source and available for anyone to use and modify.