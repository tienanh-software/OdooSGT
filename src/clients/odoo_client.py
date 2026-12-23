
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
