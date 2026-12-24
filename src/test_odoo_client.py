
from src.clients.odoo_client import OdooClient


def main():
    print("\n========== TEST ODOO CLIENT ==========\n")

    odoo = OdooClient()

    # 1. Kết nối Odoo
    odoo.connect()

    # 2. Lấy danh sách Opportunity thật
    deals = odoo.get_opportunities(limit=5)

    if not deals:
        print("Odoo không có Opportunity nào.")
        return

    print("\n========== OPPORTUNITY LIST ==========\n")

    for deal in deals:
        print(
            f"ID: {deal['id']} | "
            f"Name: {deal['name']} | "
            f"Stage: {deal['stage_id']}"
        )

    # 3. Lấy ID của Deal đầu tiên
    first_deal_id = deals[0]["id"]

    print(f"\nĐang truy vấn chi tiết Deal ID: {first_deal_id}")

    # 4. Lấy thông tin đầy đủ
    deal = odoo.get_deal_by_id(first_deal_id)

    if deal:
        print("\n========== DEAL INFORMATION ==========\n")

        for key, value in deal.items():
            print(f"{key}: {value}")

        print("\nTEST PASSED!")
    else:
        print("\nTEST FAILED!")


if __name__ == "__main__":
    main()
