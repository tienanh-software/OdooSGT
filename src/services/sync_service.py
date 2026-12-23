
from datetime import datetime, timezone

from clients.odoo_client import OdooClient
from clients.google_sheets_client import GoogleSheetsClient
from services.sync_state import SyncState


class ContactSyncService:
    """
    Đồng bộ Contact từ Odoo sang Google Sheets.

    - Chống trùng bằng Odoo Contact ID.
    - Chỉ đọc Contact thay đổi kể từ last_sync.
    - Chỉ lưu last_sync nếu không có lỗi.
    """

    def __init__(self):
        self.odoo = OdooClient()
        self.sheets = GoogleSheetsClient()
        self.state = SyncState()

        self.stats = {
            "read": 0,
            "created": 0,
            "updated": 0,
            "errors": 0,
        }

    def sync_contacts(self):
        print("\n========== START CONTACT SYNC ==========")

        # Đọc mốc đồng bộ gần nhất
        last_sync = self.state.get_last_sync()

        print(f"Last sync: {last_sync or 'Chưa có'}")

        # Ghi nhận thời điểm bắt đầu đồng bộ theo UTC.
        # Odoo lưu write_date theo UTC.
        sync_started_at = datetime.now(
            timezone.utc
        ).strftime("%Y-%m-%d %H:%M:%S")

        try:
            # Lấy danh sách ID và dòng hiện có trên Google Sheets
            row_map = self.sheets.get_existing_rows()

            # Xác định dòng tiếp theo để thêm Contact mới
            next_row = len(self.sheets.get_all_records()) + 2

            # Chỉ đọc Contact mới hoặc thay đổi
            contacts = self.odoo.get_contacts(
                page_size=5,
                last_sync=last_sync,
            )

            for contact in contacts:
                self.stats["read"] += 1

                odoo_id = str(contact["id"])

                try:
                    row_number = row_map.get(odoo_id)

                    if row_number is None:
                        # Contact chưa có trên Google Sheets
                        self.sheets.append_record(contact)

                        row_map[odoo_id] = next_row
                        next_row += 1

                        self.stats["created"] += 1

                        print(
                            f"[CREATE] Contact ID {odoo_id} "
                            f"- {contact['name']}"
                        )

                    else:
                        # Contact đã tồn tại -> cập nhật
                        self.sheets.update_record(
                            row_number,
                            contact,
                        )

                        self.stats["updated"] += 1

                        print(
                            f"[UPDATE] Contact ID {odoo_id} "
                            f"- {contact['name']}"
                        )

                except Exception as error:
                    self.stats["errors"] += 1

                    print(
                        f"[ERROR] Contact ID {odoo_id}: {error}"
                    )

            # Chỉ lưu mốc mới nếu không có lỗi
            if self.stats["errors"] == 0:
                self.state.save(sync_started_at)
                print("Incremental Sync hoàn tất!")

            else:
                print(
                    "Có lỗi xảy ra. "
                    "Giữ nguyên last_sync để thử lại lần sau."
                )

        except Exception as error:
            self.stats["errors"] += 1

            print(f"[FATAL ERROR] Không thể đồng bộ: {error}")

        finally:
            self.print_summary()

    def print_summary(self):
        print("\n========== SYNC SUMMARY ==========")
        print(f"Total read   : {self.stats['read']}")
        print(f"Created      : {self.stats['created']}")
        print(f"Updated      : {self.stats['updated']}")
        print(f"Errors       : {self.stats['errors']}")
        print("==================================")
