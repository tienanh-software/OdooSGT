
import os
from pathlib import Path
from decimal import Decimal, InvalidOperation
import gspread
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials
from datetime import datetime

# Xác định thư mục gốc project
BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


class GoogleSheetsClient:
    """
    Client chịu trách nhiệm giao tiếp với Google Sheets.
    """

    SCOPES = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]

    HEADERS = [
        "Deal ID",
        "Deal Name",
        "Amount",
        "Pipeline",
        "Deal Stage",
        "Owner",
        "Create Date",
        "Close Date",
        "Last Modified",
        "Associated Contact",
    ]

    def __init__(self):
        credentials_file = os.getenv(
            "GOOGLE_CREDENTIALS_FILE"
        )

        self.sheet_id = os.getenv("GOOGLE_SHEET_ID")

        self.worksheet_name = os.getenv(
            "GOOGLE_WORKSHEET_NAME",
            "Deals"
        )

        if not credentials_file or not self.sheet_id:
            raise ValueError(
                "Thiếu cấu hình Google Sheets trong .env"
            )

        self.credentials_path = BASE_DIR / credentials_file

        self.client = None
        self.spreadsheet = None
        self.worksheet = None

    def connect(self):
        """
        Xác thực Service Account và mở Spreadsheet.
        """

        if not self.credentials_path.exists():
            raise FileNotFoundError(
                f"Không tìm thấy credentials: {self.credentials_path}"
            )

        credentials = Credentials.from_service_account_file(
            str(self.credentials_path),
            scopes=self.SCOPES
        )

        self.client = gspread.authorize(credentials)

        self.spreadsheet = self.client.open_by_key(
            self.sheet_id
        )

        print(
            f"Kết nối Google Sheets thành công: "
            f"{self.spreadsheet.title}"
        )

        return self.spreadsheet

    def get_or_create_worksheet(self):
        """
        Lấy worksheet nếu tồn tại,
        nếu chưa có thì tạo mới.
        """

        if not self.spreadsheet:
            raise ConnectionError(
                "Chưa kết nối Google Spreadsheet!"
            )

        try:
            self.worksheet = self.spreadsheet.worksheet(
                self.worksheet_name
            )

            print(
                f"Đã tìm thấy worksheet: {self.worksheet_name}"
            )

        except gspread.WorksheetNotFound:
            self.worksheet = self.spreadsheet.add_worksheet(
                title=self.worksheet_name,
                rows=1000,
                cols=len(self.HEADERS)
            )

            print(
                f"Đã tạo worksheet: {self.worksheet_name}"
            )

        return self.worksheet

    def setup_headers(self):
        """
        Tạo Header cho worksheet nếu chưa có.
        """

        if not self.worksheet:
            raise ConnectionError(
                "Chưa khởi tạo worksheet!"
            )

        current_headers = self.worksheet.row_values(1)

        if current_headers != self.HEADERS:
            self.worksheet.update(
                range_name="A1:J1",
                values=[self.HEADERS]
            )

            print("Đã thiết lập Header thành công!")

        else:
            print("Header đã tồn tại, bỏ qua.")

    def test_connection(self):
        """
        Kiểm tra toàn bộ kết nối Google Sheets.
        """

        self.connect()
        self.get_or_create_worksheet()
        self.setup_headers()

        print("\nGOOGLE SHEETS CONNECTION TEST: PASSED")

    def get_header_index(self):
        """
        Tạo mapping tên cột -> vị trí cột.
        """

        headers = self.worksheet.row_values(1)

        return {
            header: index
            for index, header in enumerate(headers)
        }

    def get_deal_rows(self):
        """
        Đọc dữ liệu hiện có và tạo dictionary theo Deal ID.
        """

        records = self.worksheet.get_all_values()

        existing_deals = {}

        for row_number, row in enumerate(records[1:], start=2):
            if not row or not row[0]:
                continue

            deal_id = str(row[0]).strip()

            if deal_id in existing_deals:
                raise ValueError(
                    f"Duplicate Deal ID trong Google Sheets: {deal_id}"
                )

            existing_deals[deal_id] = {
                "row_number": row_number,
                "values": row[:len(self.HEADERS)]
            }

        return existing_deals

    def upsert_deals(self, deals):
        """
        Insert Deal mới, Update Deal thay đổi,
        Skip Deal không thay đổi.
        """

        if not self.worksheet:
            raise ConnectionError(
                "Chưa khởi tạo worksheet!"
            )

        existing_deals = self.get_deal_rows()

        updates = []
        inserts = []

        stats = {
            "inserted": 0,
            "updated": 0,
            "skipped": 0
        }

        processed_ids = set()

        for deal in deals:
            values = [
                deal.get(header, "")
                for header in self.HEADERS
            ]

            deal_id = str(deal.get("Deal ID", "")).strip()

            if not deal_id:
                continue

            # Chống xử lý trùng Deal ID trong cùng một lần sync
            if deal_id in processed_ids:
                continue

            processed_ids.add(deal_id)

            new_values = [
                str(value) if value is not None else ""
                for value in values
            ]

            if deal_id in existing_deals:
                old_record = existing_deals[deal_id]

                old_values = old_record["values"]

                old_values = old_values + [""] * (len(self.HEADERS) - len(old_values))

                old_normalized = [
                    self.normalize_cell_value(header, value)
                    for header, value in zip(self.HEADERS, old_values)
                ]

                new_normalized = [
                    self.normalize_cell_value(header, value)
                    for header, value in zip(self.HEADERS, values)
                ]

                if old_normalized == new_normalized:
                    stats["skipped"] += 1
                    continue


                row_number = old_record["row_number"]

                updates.append({
                    "range": f"A{row_number}:J{row_number}",
                    "values": [new_values]
                })

                stats["updated"] += 1

            else:
                inserts.append(new_values)
                stats["inserted"] += 1

        # Ghi các Deal cần Update
        if updates:
            self.worksheet.batch_update(
                updates,
                value_input_option="USER_ENTERED"
            )

        # Ghi các Deal mới
        if inserts:
            self.worksheet.append_rows(
                inserts,
                value_input_option="USER_ENTERED"
            )

        return stats


    def get_or_create_summary_worksheet(self):
        try:
            summary = self.spreadsheet.worksheet("Summary")
            print("Đã tìm thấy worksheet: Summary")
        except gspread.WorksheetNotFound:
            summary = self.spreadsheet.add_worksheet(
                title="Summary",
                rows=100,
                cols=10
            )
            print("Đã tạo worksheet: Summary")

        return summary

    def update_summary(self):
        if not self.spreadsheet:
            raise ConnectionError("Chưa kết nối Google Spreadsheet!")

        summary = self.get_or_create_summary_worksheet()

        deals_sheet = self.worksheet_name

        values = [
            ["ODOO CRM - DEALS SUMMARY", ""],
            ["", ""],
            ["Metric", "Value"],
            ["Total Deals", f"=COUNTA('{deals_sheet}'!A2:A)"],
            ["Total Amount", f"=SUM('{deals_sheet}'!C2:C)"],
            ["Won Deals", f'=COUNTIF(\'{deals_sheet}\'!E2:E,"Won")'],
            ["Lost Deals", f'=COUNTIF(\'{deals_sheet}\'!E2:E,"Lost")'],
            ["Conversion Rate", "=IFERROR(B6/(B6+B7),0)"],
        ]

        summary.update(
            range_name="A1:B8",
            values=values,
            value_input_option="USER_ENTERED"
        )

        stage_formula = (
            f'=QUERY(\'{deals_sheet}\'!E2:E,'
            '"select Col1, count(Col1) '
            'where Col1 is not null '
            'group by Col1 '
            "label Col1 'Deal Stage', count(Col1) 'Total'\",0)"
        )

        summary.update(
            range_name="D3",
            values=[[stage_formula]],
            value_input_option="USER_ENTERED"
        )

        summary.format("A1:B1", {
            "textFormat": {"bold": True, "fontSize": 14}
        })
        summary.format("A3:B3", {
            "textFormat": {"bold": True}
        })
        summary.format("D3:E3", {
            "textFormat": {"bold": True}
        })
        summary.format("B8", {
            "numberFormat": {
                "type": "PERCENT",
                "pattern": "0.00%"
            }
        })

        print("Summary Dashboard đã được cập nhật!")
    
    @staticmethod
    def normalize_cell_value(header, value):
        if value is None or str(value).strip() == "":
            return ""

        value = str(value).strip()

        # Chuẩn hóa Amount
        if header == "Amount":
            try:
                number = Decimal(
                    value.replace(",", "")
                )
                return format(number.normalize(), "f")
            except InvalidOperation:
                return value

        # Chuẩn hóa các trường ngày giờ
        if header in [
            "Create Date",
            "Close Date",
            "Last Modified"
        ]:
            date_formats = [
                "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%d %H:%M:%S.%f",
            ]

            for date_format in date_formats:
                try:
                    parsed_date = datetime.strptime(
                        value, date_format
                    )
                    return parsed_date.strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
                except ValueError:
                    continue

        return value

if __name__ == "__main__":
    client = GoogleSheetsClient()
    client.test_connection()
