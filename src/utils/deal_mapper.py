
from datetime import datetime


class DealMapper:
    """
    Chuyển đổi dữ liệu Deal từ Odoo
    sang cấu trúc Google Sheets.
    """

    HEADERS = [
        "Deal ID",
        "Deal Name",
        "Amount",
        "Pipeline",
        "Deal Stage",
        "Owner",
        "Create Date",
        "Close Date",
        "Last Modified",
        "Associated Contact",
    ]

    @staticmethod
    def get_many2one_name(value):
        """
        Chuyển Many2one [id, name] thành name.
        """

        if isinstance(value, list) and len(value) >= 2:
            return value[1] or ""

        return ""

    @staticmethod
    def format_datetime(value):
        """
        Chuẩn hóa datetime.
        """

        if not value:
            return ""

        try:
            parsed = datetime.strptime(
                value,
                "%Y-%m-%d %H:%M:%S"
            )

            return parsed.strftime("%Y-%m-%d %H:%M:%S")

        except (ValueError, TypeError):
            return value

    @staticmethod
    def format_date(value):
        """
        Chuẩn hóa date.
        """

        if not value:
            return ""

        try:
            parsed = datetime.strptime(
                value,
                "%Y-%m-%d"
            )

            return parsed.strftime("%Y-%m-%d")

        except (ValueError, TypeError):
            return value

    def map_deal(self, deal):
        """
        Map một Deal từ Odoo sang Google Sheets.
        """

        mapped_deal = {
            "Deal ID": deal.get("id", ""),
            "Deal Name": deal.get("name", ""),
            "Amount": deal.get("expected_revenue") or 0,
            "Pipeline": self.get_many2one_name(
                deal.get("team_id")
            ),
            "Deal Stage": self.get_many2one_name(
                deal.get("stage_id")
            ),
            "Owner": self.get_many2one_name(
                deal.get("user_id")
            ),
            "Create Date": self.format_datetime(
                deal.get("create_date")
            ),
            "Close Date": self.format_date(
                deal.get("date_deadline")
            ),
            "Last Modified": self.format_datetime(
                deal.get("write_date")
            ),
            "Associated Contact": self.get_many2one_name(
                deal.get("partner_id")
            ),
        }

        return mapped_deal
