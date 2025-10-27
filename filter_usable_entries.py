import pymysql
import pandas as pd
import re
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Connection parameters
HOST = os.getenv('STARROCKS_HOST')
PORT = int(os.getenv('STARROCKS_PORT', 9030))
USER = os.getenv('STARROCKS_USER')
PASSWORD = os.getenv('STARROCKS_PASSWORD')
DATABASE = os.getenv('STARROCKS_DATABASE')

def is_chinese(text):
    """Check if text contains significant Chinese characters"""
    if not text:
        return False
    chinese_chars = re.findall(r'[\u4e00-\u9fff]', text)
    return len(chinese_chars) / len(text.replace(' ', '')) > 0.1

def is_usable_entry(row):
    """Define criteria for usable entries"""
    # Based on schema: meeting_summary contains the text
    meeting_summary = row.get('meeting_summary') or ''
    start_time = row.get('start_time')
    end_time = row.get('end_time')

    # Calculate duration in minutes
    duration_minutes = 0
    if start_time and end_time and isinstance(start_time, datetime) and isinstance(end_time, datetime):
        duration = end_time - start_time
        duration_minutes = duration.total_seconds() / 60

    # Criteria
    has_text = bool(meeting_summary)
    text_length = len(str(meeting_summary).replace(' ', ''))
    min_length = 200  # Minimum characters
    min_duration = 5  # Minimum minutes
    is_chinese_text = is_chinese(str(meeting_summary))

    return has_text and text_length >= min_length and duration_minutes >= min_duration and is_chinese_text

def filter_and_export():
    """Filter usable entries and export to CSV"""
    connection = pymysql.connect(
        host=HOST,
        port=PORT,
        user=USER,
        password=PASSWORD,
        database=DATABASE
    )

    try:
        # Load data into pandas (for large tables, consider chunking)
        df = pd.read_sql("SELECT * FROM feishu_onvo_team_meeting_info_1d_a", connection)

        # Apply filters
        usable_df = df[df.apply(is_usable_entry, axis=1)]

        # Export to CSV
        usable_df.to_csv('usable_meetings.csv', index=False)
        print(f"Filtered {len(usable_df)} usable entries out of {len(df)} total")

    finally:
        connection.close()

if __name__ == "__main__":
    filter_and_export()
