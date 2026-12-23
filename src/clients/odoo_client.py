
import os
import xmlrpc.client
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


class OdooClient:
    FIELDS = [
        "id",
        "name",
        "email",
        "phone",
        "is_company",
        "parent_id",
        "write_date",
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
            self.password,
        ]):
            raise ValueError("Thiếu cấu hình Odoo trong file .env")

        common = xmlrpc.client.ServerProxy(
            f"{self.url}/xmlrpc/2/common",
            allow_none=True,
        )

        self.uid = common.authenticate(
            self.db,
            self.username,
            self.password,
            {},
        )

        if not self.uid:
            raise ConnectionError("Đăng nhập Odoo thất bại")

        self.models = xmlrpc.client.ServerProxy(
            f"{self.url}/xmlrpc/2/object",
            allow_none=True,
        )

        print(f"Kết nối Odoo thành công! UID: {self.uid}")

    def get_contacts(self, page_size=5, last_sync=None):
        """
        Đọc Contact theo từng trang.

        Nếu last_sync có giá trị:
        Chỉ lấy Contact có write_date lớn hơn last_sync.

        Nếu last_sync là None:
        Lấy toàn bộ Contact.
        """

        domain = [
            ("is_company", "=", False),
        ]

        if last_sync:
            domain.append(
                ("write_date", ">", last_sync)
            )

        offset = 0

        while True:
            contacts = self.models.execute_kw(
                self.db,
                self.uid,
                self.password,
                "res.partner",
                "search_read",
                [domain],
                {
                    "fields": self.FIELDS,
                    "limit": page_size,
                    "offset": offset,
                    "order": "id asc",
                },
            )

            if not contacts:
                break

            print(
                f"Đã đọc {len(contacts)} Contact "
                f"tại offset {offset}"
            )

            for contact in contacts:
                parent = contact.get("parent_id")

                yield {
                    "id": contact.get("id"),
                    "name": contact.get("name") or "",
                    "email": contact.get("email") or "",
                    "phone": contact.get("phone") or "",
                    "company": parent[1] if parent else "",
                    "write_date": contact.get("write_date") or "",
                }

            offset += len(contacts)

    # ============================================================
    # TASK 2: GOOGLE SHEETS -> ODOO
    # ============================================================

    def find_contact_by_email(self, email):
        """
        Tìm Contact theo email.
        Trả về danh sách kết quả để kiểm tra trùng lặp.
        """

        if not email:
            return []

        return self.models.execute_kw(
            self.db,
            self.uid,
            self.password,
            "res.partner",
            "search_read",
            [[
                ("is_company", "=", False),
                ("email", "=", email.strip()),
            ]],
            {
                "fields": ["id", "name", "email", "phone"],
                "limit": 2,
            },
        )

    def find_contact_by_phone(self, phone):
        """
        Tìm Contact theo số điện thoại.
        Trả về danh sách kết quả để kiểm tra trùng lặp.
        """

        if not phone:
            return []

        return self.models.execute_kw(
            self.db,
            self.uid,
            self.password,
            "res.partner",
            "search_read",
            [[
                ("is_company", "=", False),
                ("phone", "=", phone.strip()),
            ]],
            {
                "fields": ["id", "name", "email", "phone"],
                "limit": 2,
            },
        )

    def find_company(self, company_name):
        """
        Tìm Company theo tên chính xác.
        Không tự động tạo Company.
        """

        if not company_name:
            return []

        return self.models.execute_kw(
            self.db,
            self.uid,
            self.password,
            "res.partner",
            "search_read",
            [[
                ("is_company", "=", True),
                ("name", "=", company_name.strip()),
            ]],
            {
                "fields": ["id", "name"],
                "limit": 2,
            },
        )

    def find_country(self, country_name):
        """
        Tìm quốc gia theo tên chính xác.
        """

        if not country_name:
            return []

        return self.models.execute_kw(
            self.db,
            self.uid,
            self.password,
            "res.country",
            "search_read",
            [[
                ("name", "=", country_name.strip()),
            ]],
            {
                "fields": ["id", "name", "code"],
                "limit": 2,
            },
        )

    def create_contact(self, values):
        """
        Tạo Contact mới trong Odoo.
        Trả về ID Contact vừa tạo.
        """

        return self.models.execute_kw(
            self.db,
            self.uid,
            self.password,
            "res.partner",
            "create",
            [values],
        )

    def update_contact(self, contact_id, values):
        """
        Cập nhật Contact đã tồn tại trong Odoo.
        """

        return self.models.execute_kw(
            self.db,
            self.uid,
            self.password,
            "res.partner",
            "write",
            [[contact_id], values],
        )
