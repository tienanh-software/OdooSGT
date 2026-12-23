
from clients.odoo_client import OdooClient
from clients.google_sheets_import_client import GoogleSheetsImportClient
from services.import_service import ImportService


def main():
    print("========== START IMPORT ==========")

    # Kết nối Odoo
    odoo = OdooClient()

    # Kết nối Google Sheets
    sheets = GoogleSheetsImportClient()

    # Khởi tạo Import Service
    importer = ImportService(
        odoo_client=odoo,
        sheets_client=sheets,
    )

    # Chạy Import
    importer.run_import()


if __name__ == "__main__":
    main()
