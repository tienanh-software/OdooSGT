
import os
from pathlib import Path

import gspread
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials


# Xác định thư mục gốc của project
BASE_DIR = Path(__file__).resolve().parents[2]

# Đọc cấu hình từ .env
load_dotenv(BASE_DIR / ".env")


class GoogleSheetsImportClient:
    """
    Client chuyên đọc dữ liệu từ Google Sheets
    và cập nhật kết quả Import vào Odoo.

    Worksheet mặc định: Sales Import.
    Không can thiệp vào worksheet Export của Task 1.
    """

    HEADERS = [
        "firstname",
        "lastname",
        "email",
        "phone",
        "mobilephone",
        "jobtitle",
        "company",
        "website",
        "country",
        "event",
        "event_location",
        "status",
        "odoo_contact_id",
        "error_message",
        "retry_count",
    ]

    def __init__(self):
        """Khởi tạo kết nối Google Sheets."""

        credentials_path = os.getenv("GOOGLE_CREDENTIALS_FILE")
        spreadsheet_id = os.getenv("GOOGLE_SHEET_ID")

        worksheet_name = os.getenv(
            "GOOGLE_IMPORT_WORKSHEET_NAME",
            "Sales Import",
        )

        if not credentials_path:
            raise ValueError(
                "Thiếu GOOGLE_CREDENTIALS_FILE trong .env"
            )

        if not spreadsheet_id:
            raise ValueError(
                "Thiếu GOOGLE_SHEET_ID trong .env"
            )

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

        self.worksheet = self.spreadsheet.worksheet(
            worksheet_name
        )

        self._validate_headers()

        print(
            f"Đã kết nối worksheet Import: {worksheet_name}"
        )

    def _validate_headers(self):
        """
        Kiểm tra header của worksheet.

        Không tự động ghi đè header để tránh
        làm mất cấu trúc dữ liệu hiện có.
        """

        first_row = self.worksheet.row_values(1)

        actual_headers = [
            str(header).strip()
            for header in first_row
        ]

        if actual_headers != self.HEADERS:
            raise ValueError(
                "Header của worksheet Import không đúng.\n"
                f"Hiện tại: {actual_headers}\n"
                f"Yêu cầu: {self.HEADERS}"
            )

    def get_all_records(self):
        """Đọc toàn bộ dữ liệu Import."""

        return self.worksheet.get_all_records()

    
    def _normalize_record(self, record):
        """
        Chuẩn hóa dữ liệu đọc từ Google Sheets.
        """

        text_fields = [
            "firstname",
            "lastname",
            "email",
            "phone",
            "mobilephone",
            "jobtitle",
            "company",
            "website",
            "country",
            "event",
            "event_location",
            "status",
            "odoo_contact_id",
            "error_message",
        ]

        normalized = {}

        for field in text_fields:
            value = record.get(field)

            if value is None or value == 0:
                normalized[field] = ""
            else:
                value = str(value).strip()

                # Loại bỏ dữ liệu placeholder
                if value.lower() in ("none", "null", "[link removed]"):
                    value = ""

                normalized[field] = value

        retry_value = record.get("retry_count")

        if retry_value in (None, ""):
            normalized["retry_count"] = 0
        else:
            try:
                normalized["retry_count"] = int(float(retry_value))
            except (ValueError, TypeError):
                raise ValueError(
                    f"retry_count không hợp lệ: {retry_value}"
                )

        normalized["status"] = normalized["status"].upper()

        return normalized

    def get_new_records(self):
        """
        Lấy các dòng có status = NEW.
        """

        records = self.get_all_records()
        new_records = []

        for row_number, record in enumerate(records, start=2):

            normalized = self._normalize_record(record)

            if normalized["status"] == "NEW":
                new_records.append({
                    "row_number": row_number,
                    "data": normalized,
                })

        return new_records

    def update_import_result(
        self,
        row_number,
        status,
        odoo_contact_id="",
        error_message="",
        retry_count=0,
    ):
        """
        Cập nhật kết quả Import vào Google Sheets.

        Cột L: status
        Cột M: odoo_contact_id
        Cột N: error_message
        Cột O: retry_count
        """

        values = [[
            status,
            odoo_contact_id,
            error_message,
            retry_count,
        ]]

        self.worksheet.update(
            values=values,
            range_name=f"L{row_number}:O{row_number}",
        )

    def update_status(
        self,
        row_number,
        status,
    ):
        """Chỉ cập nhật trạng thái của một dòng."""

        self.worksheet.update_cell(
            row_number,
            12,
            status,
        )
