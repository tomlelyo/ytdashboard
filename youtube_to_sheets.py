#!/usr/bin/env python3
"""
YouTube Stats to Google Sheets Automation
Fetches YouTube channel statistics and writes them to a Google Sheet
"""

import os
from datetime import datetime, timedelta
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import gspread
from gspread.exceptions import WorksheetNotFound

# Configuration from environment variables
YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
CHANNEL_ID = os.getenv('YOUTUBE_CHANNEL_ID')
GOOGLE_SHEETS_CREDENTIALS = os.getenv('GOOGLE_SHEETS_CREDENTIALS')  # JSON string
SPREADSHEET_ID = os.getenv('GOOGLE_SPREADSHEET_ID')


def get_youtube_service():
    """Initialize YouTube API service"""
    return build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)


def get_sheets_client():
    """Initialize Google Sheets client"""
    import json
    creds_dict = json.loads(GOOGLE_SHEETS_CREDENTIALS)
    credentials = service_account.Credentials.from_service_account_info(
        creds_dict,
        scopes=['https://www.googleapis.com/auth/spreadsheets']
    )
    return gspread.authorize(credentials)


def get_channel_stats(youtube):
    """Fetch basic channel statistics"""
    try:
        request = youtube.channels().list(
            part='statistics,snippet',
            id=CHANNEL_ID
        )
        response = request.execute()

        if not response['items']:
            raise ValueError(f"Channel not found: {CHANNEL_ID}")

        channel = response['items'][0]
        stats = channel['statistics']
        snippet = channel['snippet']

        return {
            'channel_name': snippet['title'],
            'subscriber_count': int(stats.get('subscriberCount', 0)),
            'total_views': int(stats.get('viewCount', 0)),
            'total_videos': int(stats.get('videoCount', 0))
        }
    except HttpError as e:
        print(f"Error fetching channel stats: {e}")
        raise


def get_weekly_analytics(youtube):
    """
    Fetch analytics for the past week
    Note: This uses YouTube Data API v3 which has limited analytics.
    For detailed analytics, you'd need YouTube Analytics API with OAuth2.
    This is a simplified version that gets recent video performance.
    """
    try:
        # Get videos from the past week
        week_ago = (datetime.utcnow() - timedelta(days=7)).isoformat() + 'Z'

        request = youtube.search().list(
            part='id',
            channelId=CHANNEL_ID,
            publishedAfter=week_ago,
            type='video',
            maxResults=50
        )
        response = request.execute()

        video_ids = [item['id']['videoId'] for item in response.get('items', [])]

        if not video_ids:
            return {
                'weekly_views': 0,
                'weekly_videos_published': 0,
                'avg_views_per_video': 0
            }

        # Get stats for these videos
        video_request = youtube.videos().list(
            part='statistics',
            id=','.join(video_ids)
        )
        video_response = video_request.execute()

        total_views = sum(
            int(video['statistics'].get('viewCount', 0))
            for video in video_response.get('items', [])
        )

        return {
            'weekly_videos_published': len(video_ids),
            'weekly_new_video_views': total_views,
            'avg_views_per_new_video': total_views // len(video_ids) if video_ids else 0
        }
    except HttpError as e:
        print(f"Error fetching weekly analytics: {e}")
        return {
            'weekly_videos_published': 0,
            'weekly_new_video_views': 0,
            'avg_views_per_new_video': 0
        }


def get_top_videos(youtube, max_results=10):
    """Fetch top performing videos by view count"""
    try:
        # Get recent videos
        request = youtube.search().list(
            part='id',
            channelId=CHANNEL_ID,
            type='video',
            order='viewCount',
            maxResults=max_results
        )
        response = request.execute()

        video_ids = [item['id']['videoId'] for item in response.get('items', [])]

        if not video_ids:
            return []

        # Get detailed stats
        video_request = youtube.videos().list(
            part='statistics,snippet,contentDetails',
            id=','.join(video_ids)
        )
        video_response = video_request.execute()

        top_videos = []
        for video in video_response.get('items', []):
            stats = video['statistics']
            snippet = video['snippet']

            top_videos.append({
                'title': snippet['title'],
                'views': int(stats.get('viewCount', 0)),
                'likes': int(stats.get('likeCount', 0)),
                'comments': int(stats.get('commentCount', 0)),
                'published': snippet['publishedAt'][:10]  # Date only
            })

        return sorted(top_videos, key=lambda x: x['views'], reverse=True)
    except HttpError as e:
        print(f"Error fetching top videos: {e}")
        return []


def write_to_sheets(gc, data):
    """Write data to Google Sheets"""
    try:
        spreadsheet = gc.open_by_key(SPREADSHEET_ID)

        # Get or create "Channel Stats" worksheet
        try:
            stats_sheet = spreadsheet.worksheet("Channel Stats")
        except WorksheetNotFound:
            stats_sheet = spreadsheet.add_worksheet(title="Channel Stats", rows="1000", cols="20")
            # Add headers
            stats_sheet.append_row([
                'Date',
                'Channel Name',
                'Subscribers',
                'Total Views',
                'Total Videos',
                'Weekly New Videos',
                'Weekly New Video Views',
                'Avg Views Per New Video'
            ])

        # Append channel stats
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        stats_sheet.append_row([
            timestamp,
            data['channel_stats']['channel_name'],
            data['channel_stats']['subscriber_count'],
            data['channel_stats']['total_views'],
            data['channel_stats']['total_videos'],
            data['weekly_analytics']['weekly_videos_published'],
            data['weekly_analytics']['weekly_new_video_views'],
            data['weekly_analytics']['avg_views_per_new_video']
        ])

        # Get or create "Top Videos" worksheet
        try:
            top_videos_sheet = spreadsheet.worksheet("Top Videos")
        except WorksheetNotFound:
            top_videos_sheet = spreadsheet.add_worksheet(title="Top Videos", rows="1000", cols="20")
            # Add headers
            top_videos_sheet.append_row([
                'Date Updated',
                'Video Title',
                'Views',
                'Likes',
                'Comments',
                'Published Date'
            ])

        # Clear previous top videos data (optional - comment out to keep history)
        # top_videos_sheet.clear()
        # top_videos_sheet.append_row(['Date Updated', 'Video Title', 'Views', 'Likes', 'Comments', 'Published Date'])

        # Append top videos
        for video in data['top_videos']:
            top_videos_sheet.append_row([
                timestamp,
                video['title'],
                video['views'],
                video['likes'],
                video['comments'],
                video['published']
            ])

        print(f"✅ Successfully updated Google Sheet: {SPREADSHEET_ID}")
        print(f"   - Channel Stats: {data['channel_stats']['subscriber_count']:,} subscribers, {data['channel_stats']['total_views']:,} views")
        print(f"   - Weekly: {data['weekly_analytics']['weekly_videos_published']} new videos")
        print(f"   - Top Videos: {len(data['top_videos'])} videos logged")

    except Exception as e:
        print(f"❌ Error writing to Google Sheets: {e}")
        raise


def main():
    """Main execution function"""
    print("🚀 Starting YouTube Stats Update...")
    print(f"⏰ Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Validate environment variables
    required_vars = ['YOUTUBE_API_KEY', 'YOUTUBE_CHANNEL_ID', 'GOOGLE_SHEETS_CREDENTIALS', 'GOOGLE_SPREADSHEET_ID']
    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("Please check your .env file or GitHub Secrets configuration")
        return 1

    try:
        # Initialize services
        print("🔌 Connecting to YouTube API...")
        youtube = get_youtube_service()

        print("📊 Fetching channel statistics...")
        channel_stats = get_channel_stats(youtube)

        print("📈 Fetching weekly analytics...")
        weekly_analytics = get_weekly_analytics(youtube)

        print("🏆 Fetching top videos...")
        top_videos = get_top_videos(youtube)

        # Prepare data
        data = {
            'channel_stats': channel_stats,
            'weekly_analytics': weekly_analytics,
            'top_videos': top_videos
        }

        # Write to Google Sheets
        print("📝 Writing to Google Sheets...")
        gc = get_sheets_client()
        write_to_sheets(gc, data)

        print("\n✨ All done! Check your Google Sheet for updated stats.")
        return 0

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    import sys
    sys.exit(main())
