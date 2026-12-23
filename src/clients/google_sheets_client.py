
import os
from pathlib import Path

import gspread
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials


# Xác định thư mục gốc của project
BASE_DIR = Path(__file__).resolve().parents[2]

# Đọc cấu hình từ .env
load_dotenv(BASE_DIR / ".env")


class GoogleSheetsClient:
    """
    Client chịu trách nhiệm giao tiếp với Google Sheets.
    """

    HEADERS = [
        "Odoo Contact ID",
        "Name",
        "Email",
        "Phone",
        "Company",
        "Last Updated",
    ]

    def get_existing_rows(self):
        """
        Đọc Sheet một lần và tạo bảng tra cứu:
        Odoo Contact ID -> số dòng.
        """

        records = self.get_all_records()

        row_map = {}

        for row_number, record in enumerate(records, start=2):
            odoo_id = record.get("Odoo Contact ID")

            if odoo_id not in (None, ""):
                key = str(odoo_id).strip()

                if key in row_map:
                    raise ValueError(
                        f"Google Sheet đang có Odoo ID bị trùng: {key}"
                    )

                row_map[key] = row_number

        return row_map

    def __init__(self):
        """
        Khởi tạo kết nối Google Sheets.
        """

        credentials_path = os.getenv("GOOGLE_CREDENTIALS_FILE")
        spreadsheet_id = os.getenv("GOOGLE_SHEET_ID")
        worksheet_name = os.getenv(
            "GOOGLE_WORKSHEET_NAME",
            "Odoo Contacts Sync"
        )

        if not credentials_path:
            raise ValueError("Thiếu GOOGLE_CREDENTIALS_FILE trong .env")

        if not spreadsheet_id:
            raise ValueError("Thiếu GOOGLE_SHEET_ID trong .env")

        credentials_file = BASE_DIR / credentials_path

        if not credentials_file.exists():
            raise FileNotFoundError(
                f"Không tìm thấy Service Account: {credentials_file}"
            )

        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive",
        ]

        credentials = Credentials.from_service_account_file(
            str(credentials_file),
            scopes=scopes,
        )

        self.client = gspread.authorize(credentials)

        self.spreadsheet = self.client.open_by_key(spreadsheet_id)
        self.worksheet = self.spreadsheet.worksheet(worksheet_name)

        self._ensure_headers()

        print(
            f"Đã kết nối Google Sheet: {self.spreadsheet.title}"
        )

    def _ensure_headers(self):
        """
        Đảm bảo dòng đầu tiên chứa đúng tên các cột.
        Không tự ý ghi đè nếu Sheet đã có cấu trúc khác.
        """

        first_row = self.worksheet.row_values(1)

        if not first_row:
            self.worksheet.update(
                values=[self.HEADERS],
                range_name="A1:F1",
            )
            return

        if first_row != self.HEADERS:
            raise ValueError(
                "Header Google Sheet không đúng cấu trúc yêu cầu.\n"
                f"Hiện tại: {first_row}\n"
                f"Yêu cầu: {self.HEADERS}"
            )

    def get_all_records(self):
        """
        Đọc toàn bộ Contact từ Google Sheets.
        """

        return self.worksheet.get_all_records()

    def find_row_by_odoo_id(self, odoo_id):
        """
        Tìm số dòng dựa trên Odoo Contact ID.

        Trả về:
        - Số dòng nếu tìm thấy.
        - None nếu không tìm thấy.
        """

        records = self.get_all_records()

        for row_number, record in enumerate(records, start=2):
            if str(record["Odoo Contact ID"]) == str(odoo_id):
                return row_number

        return None

    def append_record(self, contact):
        """
        Thêm một Contact mới vào Google Sheets.
        """

        values = [
            contact.get("id", ""),
            contact.get("name", ""),
            contact.get("email", ""),
            contact.get("phone", ""),
            contact.get("company", ""),
            contact.get("write_date", ""),
        ]

        self.worksheet.append_row(
            values,
            value_input_option="USER_ENTERED",
        )

    def update_record(self, row_number, contact):
        """
        Cập nhật Contact tại dòng được chỉ định.
        """

        values = [[
            contact.get("id", ""),
            contact.get("name", ""),
            contact.get("email", ""),
            contact.get("phone", ""),
            contact.get("company", ""),
            contact.get("write_date", ""),
        ]]

        self.worksheet.update(
            values=values,
            range_name=f"A{row_number}:F{row_number}",
        )
