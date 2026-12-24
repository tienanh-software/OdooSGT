
from src.clients.odoo_client import OdooClient
from src.clients.google_sheets_client import GoogleSheetsClient
from src.utils.deal_mapper import DealMapper


def main():
    print("\n========== TEST GOOGLE SHEETS ==========\n")

    # 1. Kết nối Odoo
    odoo = OdooClient()
    odoo.connect()

    # 2. Lấy danh sách Opportunity
    deals = odoo.get_opportunities(limit=5)

    if not deals:
        print("Không có Deal để kiểm thử.")
        return

    # 3. Lấy Deal đầu tiên
    deal_id = deals[0]["id"]
    deal = odoo.get_deal_by_id(deal_id)

    if not deal:
        print("Không lấy được Deal.")
        return

    # 4. Mapping dữ liệu
    mapper = DealMapper()
    mapped_deal = mapper.map_deal(deal)

    # 5. Kết nối Google Sheets
    google = GoogleSheetsClient()
    google.connect()

    # 6. Kiểm tra headers
    google.ensure_headers()

    # 7. Upsert Deal
    result = google.upsert_deal(mapped_deal)

    print("\n========== TEST SUMMARY ==========")
    print(f"Deal ID: {deal_id}")
    print(f"Deal Name: {deal['name']}")
    print(f"Google Sheets Result: {result}")

    print("\nTEST PASSED!")


if __name__ == "__main__":
    main()
