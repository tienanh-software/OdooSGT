
import os

import gspread
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials

from src.utils.deal_mapper import DealMapper

load_dotenv()


class GoogleSheetsClient:
    """
    Client chịu trách nhiệm giao tiếp với Google Sheets.
    """

    def __init__(self):
        self.credentials_file = os.getenv(
            "GOOGLE_CREDENTIALS_FILE",
            "config/service-account.json"
        )

        self.spreadsheet_id = os.getenv("GOOGLE_SHEET_ID")
        self.worksheet_name = os.getenv(
            "GOOGLE_WORKSHEET_NAME",
            "Deal"
        )

        self.client = None
        self.spreadsheet = None
        self.worksheet = None

        self._validate_config()

    def _validate_config(self):
        required_configs = {
            "GOOGLE_CREDENTIALS_FILE": self.credentials_file,
            "GOOGLE_SHEET_ID": self.spreadsheet_id,
            "GOOGLE_WORKSHEET_NAME": self.worksheet_name,
        }

        missing = [
            key for key, value in required_configs.items()
            if not value
        ]

        if missing:
            raise ValueError(
                f"Missing Google configuration: {', '.join(missing)}"
            )

        if not os.path.exists(self.credentials_file):
            raise FileNotFoundError(
                f"Credentials file not found: {self.credentials_file}"
            )

    def connect(self):
        """
        Kết nối Google Sheets bằng Service Account.
        """

        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive",
        ]

        credentials = Credentials.from_service_account_file(
            self.credentials_file,
            scopes=scopes
        )

        self.client = gspread.authorize(credentials)

        self.spreadsheet = self.client.open_by_key(
            self.spreadsheet_id
        )

        self.worksheet = self.spreadsheet.worksheet(
            self.worksheet_name
        )

        print(
            f"Kết nối Google Sheets thành công: "
            f"{self.spreadsheet.title}"
        )

        print(f"Worksheet: {self.worksheet.title}")

        return True

    def ensure_headers(self):
        """
        Tạo header nếu worksheet chưa có dữ liệu.
        """

        if not self.worksheet:
            self.connect()

        current_headers = self.worksheet.row_values(1)

        if not current_headers:
            self.worksheet.update(
                range_name="A1",
                values=[DealMapper.HEADERS]
            )

            print("Đã tạo Google Sheets headers.")

        elif current_headers != DealMapper.HEADERS:
            raise ValueError(
                "Google Sheets headers không khớp với DealMapper. "
                "Vui lòng kiểm tra lại worksheet."
            )

        else:
            print("Google Sheets headers đã tồn tại.")

    def upsert_deal(self, mapped_deal):
        """
        Thêm mới hoặc cập nhật Deal theo Deal ID.
        """

        if not self.worksheet:
            self.connect()

        self.ensure_headers()

        deal_id = str(mapped_deal.get("Deal ID", ""))

        if not deal_id:
            raise ValueError("Deal ID không được để trống.")

        headers = DealMapper.HEADERS

        row_values = [
            mapped_deal.get(header, "")
            for header in headers
        ]

        # Lấy toàn bộ dữ liệu hiện tại
        all_values = self.worksheet.get_all_values()

        # Tìm Deal ID trong cột đầu tiên
        existing_row = None

        for row_number, row in enumerate(all_values[1:], start=2):
            if row and str(row[0]) == deal_id:
                existing_row = row_number
                break

        if existing_row:
            self.worksheet.update(
                range_name=f"A{existing_row}:J{existing_row}",
                values=[row_values]
            )

            print(f"Đã cập nhật Deal ID: {deal_id}")

            return "UPDATED"

        else:
            self.worksheet.append_row(
                row_values,
                value_input_option="USER_ENTERED"
            )

            print(f"Đã thêm Deal ID: {deal_id}")

            return "INSERTED"
