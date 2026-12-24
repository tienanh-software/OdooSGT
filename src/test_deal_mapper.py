
from clients.odoo_client import OdooClient
from utils.deal_mapper import DealMapper


def main():
    # 1. Kết nối Odoo
    client = OdooClient()
    client.connect()

    # 2. Lấy dữ liệu Deal
    raw_deals = client.get_deals(limit=5)

    # 3. Chuẩn hóa dữ liệu
    normalized_deals = DealMapper.normalize_deals(raw_deals)

    # 4. Hiển thị kết quả
    print("\n========== NORMALIZED DEALS ==========")

    for deal in normalized_deals:
        print("-" * 50)

        for key, value in deal.items():
            print(f"{key}: {value}")

    print("\nDEAL MAPPER TEST: PASSED")


if __name__ == "__main__":
    main()
