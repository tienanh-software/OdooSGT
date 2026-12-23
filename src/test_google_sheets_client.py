
from clients.google_sheets_client import GoogleSheetsClient


def main():
    # Khởi tạo Google Sheets Client
    sheets = GoogleSheetsClient()

    # Đọc dữ liệu
    records = sheets.get_all_records()

    print("\nDanh sách Contact trong Google Sheets:")
    print(records)

    print("\nTổng số Contact:", len(records))

    # Kiểm tra tìm kiếm ID
    row = sheets.find_row_by_odoo_id(42)

    if row:
        print(f"Tìm thấy Odoo Contact ID 42 tại dòng {row}")
    else:
        print("Chưa tìm thấy Odoo Contact ID 42")


if __name__ == "__main__":
    main()

