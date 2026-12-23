
import os
from pathlib import Path

import gspread
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials

# Đọc cấu hình từ file .env
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

credentials_file = BASE_DIR / os.getenv("GOOGLE_CREDENTIALS_FILE")
sheet_id = os.getenv("GOOGLE_SHEET_ID")

# Quyền truy cập Google Sheets và Google Drive
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

# Xác thực bằng Service Account
credentials = Credentials.from_service_account_file(
    credentials_file,
    scopes=SCOPES,
)

client = gspread.authorize(credentials)

# Mở Google Spreadsheet
spreadsheet = client.open_by_key(sheet_id)
worksheet = spreadsheet.sheet1

print("Kết nối Google Sheets thành công!")
print("Tên Spreadsheet:", spreadsheet.title)
print("Tên Worksheet:", worksheet.title)

# Đọc dữ liệu hiện có
records = worksheet.get_all_records()

print("Số dòng dữ liệu:", len(records))
