
from src.clients.odoo_client import OdooClient
from src.clients.google_sheets_client import GoogleSheetsClient
from src.utils.deal_mapper import DealMapper


class DealSyncService:
    """
    Điều phối quá trình đồng bộ Deal:
    Odoo -> Mapper -> Google Sheets.
    """

    def __init__(self):
        self.odoo = OdooClient()
        self.google = GoogleSheetsClient()
        self.mapper = DealMapper()

    def sync_deal(self, deal_id):
        """
        Đồng bộ một Deal theo ID.
        """

        print("\n========== START DEAL SYNC ==========")
        print(f"Deal ID: {deal_id}")

        # 1. Kết nối Odoo
        self.odoo.connect()

        # 2. Lấy Deal mới nhất từ Odoo
        deal = self.odoo.get_deal_by_id(deal_id)

        if not deal:
            print("Deal không tồn tại hoặc không phải Opportunity.")

            return {
                "status": "skipped",
                "deal_id": deal_id,
                "message": "Deal not found or not an opportunity"
            }

        # 3. Mapping dữ liệu
        mapped_deal = self.mapper.map_deal(deal)

        print("Deal mapping completed.")

        # 4. Kết nối Google Sheets
        self.google.connect()

        # 5. Upsert Deal
        result = self.google.upsert_deal(mapped_deal)

        print("========== DEAL SYNC COMPLETED ==========\n")

        return {
            "status": "success",
            "deal_id": deal_id,
            "deal_name": deal.get("name"),
            "google_sheets_action": result,
            "message": "Deal synchronized successfully"
        }
