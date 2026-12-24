
import os
import xmlrpc.client

from dotenv import load_dotenv

load_dotenv()


class OdooClient:
    """
    Client giao tiếp với Odoo thông qua XML-RPC.
    """

    def __init__(self):
        self.url = os.getenv("ODOO_URL", "").rstrip("/")
        self.db = os.getenv("ODOO_DB")
        self.username = os.getenv("ODOO_USERNAME")
        self.password = os.getenv("ODOO_PASSWORD")

        self.uid = None
        self.common = None
        self.models = None

        self._validate_config()

    def _validate_config(self):
        required_configs = {
            "ODOO_URL": self.url,
            "ODOO_DB": self.db,
            "ODOO_USERNAME": self.username,
            "ODOO_PASSWORD": self.password,
        }

        missing = [
            key for key, value in required_configs.items()
            if not value
        ]

        if missing:
            raise ValueError(
                f"Missing Odoo configuration: {', '.join(missing)}"
            )

    def connect(self):
        """
        Kết nối và đăng nhập Odoo.
        """

        self.common = xmlrpc.client.ServerProxy(
            f"{self.url}/xmlrpc/2/common",
            allow_none=True
        )

        self.uid = self.common.authenticate(
            self.db,
            self.username,
            self.password,
            {}
        )

        if not self.uid:
            raise ConnectionError("Odoo authentication failed")

        self.models = xmlrpc.client.ServerProxy(
            f"{self.url}/xmlrpc/2/object",
            allow_none=True
        )

        print(f"Kết nối Odoo thành công! UID: {self.uid}")

        return True

    def get_opportunities(self, limit=5):
        """
        Lấy danh sách Opportunity từ Odoo.
        """

        if not self.uid or not self.models:
            self.connect()

        fields = [
            "id",
            "name",
            "type",
            "expected_revenue",
            "stage_id",
        ]

        deals = self.models.execute_kw(
            self.db,
            self.uid,
            self.password,
            "crm.lead",
            "search_read",
            [[("type", "=", "opportunity")]],
            {
                "fields": fields,
                "limit": limit,
                "order": "id asc",
            }
        )

        print(f"Tổng Deal lấy được: {len(deals)}")

        return deals

    def get_deal_by_id(self, deal_id):
        """
        Lấy thông tin chi tiết một Deal theo ID.
        """

        if not self.uid or not self.models:
            self.connect()

        fields = [
            "id",
            "name",
            "type",
            "expected_revenue",
            "probability",
            "stage_id",
            "user_id",
            "team_id",
            "partner_id",
            "create_date",
            "date_deadline",
            "write_date",
        ]

        result = self.models.execute_kw(
            self.db,
            self.uid,
            self.password,
            "crm.lead",
            "read",
            [[int(deal_id)]],
            {
                "fields": fields
            }
        )

        if not result:
            print(f"Không tìm thấy Deal ID: {deal_id}")
            return None

        deal = result[0]

        if deal.get("type") != "opportunity":
            print(f"ID {deal_id} không phải Opportunity.")
            return None

        print(f"Lấy Deal thành công: {deal.get('name')}")

        return deal
