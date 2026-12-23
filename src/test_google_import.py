
from clients.google_sheets_import_client import (
    GoogleSheetsImportClient,
)


def main():
    sheets = GoogleSheetsImportClient()

    records = sheets.get_new_records()

    print("\n========== NEW RECORDS ==========")

    for record in records:
        print("Row:", record["row_number"])
        print("Data:", record["data"])
        print("--------------------------------")

    print("\nTotal NEW records:", len(records))


if __name__ == "__main__":
    main()
