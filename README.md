# YouTube Stats to Google Sheets Automation

Automatically fetch your YouTube channel statistics and update a Google Sheet every week. No more manual data entry!

## What This Does

This automation:
- ✅ Fetches your YouTube channel stats (subscribers, views, video count)
- ✅ Tracks weekly performance (new videos, views on new content)
- ✅ Logs your top-performing videos
- ✅ Writes everything to a Google Sheet automatically
- ✅ Runs every Monday at 9 AM UTC (customizable)
- ✅ Can also be triggered manually anytime

## Quick Start

### Step 1: Get YouTube API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select an existing one)
3. Click "Enable APIs and Services"
4. Search for "YouTube Data API v3" and enable it
5. Go to "Credentials" → "Create Credentials" → "API Key"
6. Copy your API key (save it for later)

**Optional but recommended:** Click on your API key and restrict it:
   - API restrictions: Select "YouTube Data API v3"
   - Save

### Step 2: Find Your YouTube Channel ID

**Method 1 - From YouTube Studio:**
1. Go to [YouTube Studio](https://studio.youtube.com/)
2. Click "Settings" (bottom left)
3. Click "Channel" → "Advanced settings"
4. Your Channel ID is listed there

**Method 2 - From Your Channel URL:**
1. Go to your YouTube channel
2. Look at the URL:
   - If it's `youtube.com/channel/UC...`, the part after `/channel/` is your Channel ID
   - If it's `youtube.com/@YourName`, click "About" tab and the URL will show your Channel ID

### Step 3: Set Up Google Sheets API

1. Go back to [Google Cloud Console](https://console.cloud.google.com/) (same project as Step 1)
2. Click "Enable APIs and Services"
3. Search for "Google Sheets API" and enable it
4. Go to "Credentials" → "Create Credentials" → "Service Account"
5. Fill in:
   - Service account name: `youtube-stats-bot` (or any name you like)
   - Click "Create and Continue"
   - Skip the optional steps, click "Done"
6. Click on the service account you just created
7. Go to "Keys" tab → "Add Key" → "Create new key"
8. Choose "JSON" format and download the file
9. **Important:** Open the JSON file in a text editor and copy its entire contents (you'll need this later)

### Step 4: Create Your Google Sheet

1. Go to [Google Sheets](https://sheets.google.com/)
2. Create a new blank spreadsheet
3. Name it something like "YouTube Stats Dashboard"
4. Copy the Spreadsheet ID from the URL:
   - URL looks like: `https://docs.google.com/spreadsheets/d/1abc...xyz/edit`
   - The ID is the part between `/d/` and `/edit`
5. **Important:** Share the sheet with your service account:
   - Click "Share" button
   - Paste the email from your service account JSON file (it looks like `youtube-stats-bot@project-name.iam.gserviceaccount.com`)
   - Give it "Editor" access
   - Uncheck "Notify people"
   - Click "Share"

### Step 5: Configure GitHub Secrets

1. Go to your GitHub repository
2. Click "Settings" → "Secrets and variables" → "Actions"
3. Click "New repository secret" and add these 4 secrets:

**Secret 1: YOUTUBE_API_KEY**
- Name: `YOUTUBE_API_KEY`
- Value: Your API key from Step 1

**Secret 2: YOUTUBE_CHANNEL_ID**
- Name: `YOUTUBE_CHANNEL_ID`
- Value: Your Channel ID from Step 2

**Secret 3: GOOGLE_SHEETS_CREDENTIALS**
- Name: `GOOGLE_SHEETS_CREDENTIALS`
- Value: The entire JSON content from Step 3 (paste the whole thing, including curly braces)

**Secret 4: GOOGLE_SPREADSHEET_ID**
- Name: `GOOGLE_SPREADSHEET_ID`
- Value: Your Spreadsheet ID from Step 4

### Step 6: Test It!

1. Go to "Actions" tab in your GitHub repository
2. Click "Weekly YouTube Stats Update" workflow
3. Click "Run workflow" → "Run workflow"
4. Wait about 30 seconds
5. Check your Google Sheet - it should have new data!

## What You'll See in Your Google Sheet

The automation creates two sheets:

### Sheet 1: Channel Stats
Tracks your overall channel performance over time:
- Date/Time of update
- Channel name
- Subscriber count
- Total views
- Total videos
- Weekly metrics (new videos published, views on new content)

### Sheet 2: Top Videos
Logs your best-performing videos:
- Date/Time of update
- Video title
- View count
- Likes
- Comments
- Published date

## Customization

### Change the Schedule

Edit `.github/workflows/weekly-update.yml`:

```yaml
# Currently runs every Monday at 9 AM UTC
schedule:
  - cron: '0 9 * * 1'

# Examples:
# Every day at midnight: '0 0 * * *'
# Every Sunday at 6 PM: '0 18 * * 0'
# Twice a week (Mon & Thu at 10 AM): '0 10 * * 1,4'
```

Use [crontab.guru](https://crontab.guru/) to create custom schedules.

### Adjust Top Videos Count

Edit `youtube_to_sheets.py`, line where `get_top_videos` is called:

```python
# Change max_results to get more/fewer top videos
top_videos = get_top_videos(youtube, max_results=20)  # Default is 10
```

## Local Testing (Optional)

Want to test the script on your computer?

1. Install Python 3.11 or newer
2. Clone this repository
3. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
4. Edit `.env` and fill in your credentials
5. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
6. Run the script:
   ```bash
   python youtube_to_sheets.py
   ```

## Troubleshooting

### "Channel not found" error
- Double-check your Channel ID
- Make sure the YouTube Data API v3 is enabled

### "Permission denied" or "Spreadsheet not found"
- Make sure you shared the Google Sheet with your service account email
- Verify the Spreadsheet ID is correct

### "Invalid API key" error
- Check that your API key is correct in GitHub Secrets
- Verify the YouTube Data API v3 is enabled for your project

### Workflow not running automatically
- Check that the GitHub Actions workflow file is on your main branch
- Workflows may take up to 15 minutes after the scheduled time to run

### "Quota exceeded" error
- YouTube API has daily quotas (10,000 units/day for free tier)
- Each run uses about 5-10 units
- If you hit the limit, wait until the next day or request a quota increase

## API Costs

- **YouTube Data API:** Free tier includes 10,000 units/day (this script uses ~5-10 units per run)
- **Google Sheets API:** Free tier includes 60 read requests/minute per user
- **GitHub Actions:** Free for public repositories, 2,000 minutes/month for private repos

Running this once per week costs $0 in normal usage.

## Privacy & Security

- Your API credentials are stored securely in GitHub Secrets
- The service account only has access to the specific Google Sheet you shared
- No data is stored or transmitted anywhere except to your Google Sheet
- All code is open source and auditable

## Support

If you run into issues:
1. Check the "Actions" tab for error messages
2. Verify all 4 GitHub Secrets are set correctly
3. Make sure the Google Sheet is shared with your service account
4. Check that both APIs are enabled in Google Cloud Console

## License

MIT License - feel free to modify and use as you like!
