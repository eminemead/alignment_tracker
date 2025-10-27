import pymysql
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# StarRocks connection parameters
HOST = os.getenv('STARROCKS_HOST')
PORT = int(os.getenv('STARROCKS_PORT', 9030))
USER = os.getenv('STARROCKS_USER')
PASSWORD = os.getenv('STARROCKS_PASSWORD')
DATABASE = os.getenv('STARROCKS_DATABASE')

print(f"Connecting to {HOST}:{PORT} as {USER} database {DATABASE}")

def get_schema_and_sample():
    """Query the table schema and get sample data"""
    connection = pymysql.connect(
        host=HOST,
        port=PORT,
        user=USER,
        password=PASSWORD,
        database=DATABASE
    )

    try:
        with connection.cursor() as cursor:
            # Get table schema
            cursor.execute("DESCRIBE feishu_onvo_team_meeting_info_1d_a")
            schema = cursor.fetchall()
            print("Table Schema:")
            for col in schema:
                print(f"{col[0]}: {col[1]}")

            # Get sample data (first 5 rows)
            cursor.execute("SELECT * FROM feishu_onvo_team_meeting_info_1d_a LIMIT 5")
            sample = cursor.fetchall()
            print("\nSample Data:")
            for row in sample:
                print(row)

    finally:
        connection.close()

if __name__ == "__main__":
    get_schema_and_sample()
