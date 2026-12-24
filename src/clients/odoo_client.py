
import os
import xmlrpc.client
from pathlib import Path

from dotenv import load_dotenv


# Xác định thư mục gốc project
BASE_DIR = Path(__file__).resolve().parents[2]

# Đọc file .env
load_dotenv(BASE_DIR / ".env")


class OdooClient:
    """
    Client chịu trách nhiệm kết nối và đọc dữ liệu Odoo CRM.
    """

    MODEL = "crm.lead"

    FIELDS = [
        "id",
        "name",
        "expected_revenue",
        "team_id",
        "stage_id",
        "user_id",
        "create_date",
        "date_deadline",
        "write_date",
        "partner_id",
    ]

    def __init__(self):
        self.url = os.getenv("ODOO_URL", "").rstrip("/")
        self.db = os.getenv("ODOO_DB")
        self.username = os.getenv("ODOO_USERNAME")
        self.password = os.getenv("ODOO_PASSWORD")

        if not all([
            self.url,
            self.db,
            self.username,
            self.password
        ]):
            raise ValueError("Thiếu cấu hình Odoo trong file .env")

        self.common = xmlrpc.client.ServerProxy(
            f"{self.url}/xmlrpc/2/common"
        )

        self.models = xmlrpc.client.ServerProxy(
            f"{self.url}/xmlrpc/2/object"
        )

        self.uid = None

    def connect(self):
        """
        Xác thực tài khoản với Odoo.
        """

        self.uid = self.common.authenticate(
            self.db,
            self.username,
            self.password,
            {}
        )

        if not self.uid:
            raise ConnectionError("Không thể xác thực Odoo!")

        print(f"Kết nối Odoo thành công! UID: {self.uid}")

        return self.uid

    def get_deals(self, limit=100, offset=0):
        """
        Đọc danh sách Deal từ crm.lead.
        """

        if not self.uid:
            raise ConnectionError("Chưa kết nối Odoo!")

        domain = [
            ("type", "=", "opportunity")
        ]

        deals = self.models.execute_kw(
            self.db,
            self.uid,
            self.password,
            self.MODEL,
            "search_read",
            [domain],
            {
                "fields": self.FIELDS,
                "limit": limit,
                "offset": offset,
                "order": "id asc"
            }
        )

        return deals

    def test_connection(self):
        """
        Kiểm tra kết nối và đọc thử Deal.
        """

        self.connect()

        deals = self.get_deals(limit=5)

        print("\n========== ODOO DEALS ==========")

        print(f"Tổng Deal đọc thử: {len(deals)}")

        for deal in deals:
            print("-" * 40)

            print("ID:", deal["id"])
            print("Name:", deal["name"])
            print("Amount:", deal["expected_revenue"])
            print("Stage:", deal["stage_id"])
            print("Owner:", deal["user_id"])
            print("Customer:", deal["partner_id"])

        print("\nODOO CONNECTION TEST: PASSED")


if __name__ == "__main__":
    client = OdooClient()
    client.test_connection()
