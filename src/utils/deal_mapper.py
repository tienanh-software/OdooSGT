
class DealMapper:
    """
    Chuyển dữ liệu thô từ Odoo thành dữ liệu chuẩn
    để đồng bộ sang Google Sheets.
    """

    @staticmethod
    def extract_many2one(value):
        """
        Xử lý field Many2one của Odoo.

        Ví dụ:
        [2, 'Mitchell Admin'] -> 'Mitchell Admin'
        False -> ''
        """

        if not value:
            return ""

        if isinstance(value, (list, tuple)) and len(value) >= 2:
            return value[1] or ""

        return ""

    @classmethod
    def normalize_deal(cls, deal):
        """
        Chuẩn hóa một Deal từ Odoo.
        """

        return {
            "Deal ID": deal.get("id", ""),
            "Deal Name": deal.get("name") or "",
            "Amount": deal.get("expected_revenue") or 0,
            "Pipeline": cls.extract_many2one(
                deal.get("team_id")
            ),
            "Deal Stage": cls.extract_many2one(
                deal.get("stage_id")
            ),
            "Owner": cls.extract_many2one(
                deal.get("user_id")
            ),
            "Create Date": deal.get("create_date") or "",
            "Close Date": deal.get("date_deadline") or "",
            "Last Modified": deal.get("write_date") or "",
            "Associated Contact": cls.extract_many2one(
                deal.get("partner_id")
            ),
        }

    @classmethod
    def normalize_deals(cls, deals):
        """
        Chuẩn hóa danh sách Deal.
        """

        return [
            cls.normalize_deal(deal)
            for deal in deals
        ]
