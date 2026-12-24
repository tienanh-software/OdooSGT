
from src.clients.odoo_client import OdooClient
from src.utils.deal_mapper import DealMapper


def main():
    print("\n========== TEST DEAL MAPPER ==========\n")

    # 1. Kết nối Odoo
    odoo = OdooClient()
    odoo.connect()

    # 2. Lấy danh sách Opportunity
    deals = odoo.get_opportunities(limit=5)

    if not deals:
        print("Không có Deal để kiểm thử.")
        return

    # 3. Lấy Deal đầu tiên
    deal_id = deals[0]["id"]
    deal = odoo.get_deal_by_id(deal_id)

    if not deal:
        print("Không lấy được thông tin Deal.")
        return

    # 4. Mapping dữ liệu
    mapper = DealMapper()
    mapped_deal = mapper.map_deal(deal)

    # 5. Hiển thị kết quả
    print("\n========== MAPPED DEAL ==========\n")

    for header in mapper.HEADERS:
        print(f"{header}: {mapped_deal.get(header, '')}")

    # 6. Kiểm tra số lượng cột
    assert len(mapped_deal) == 10
    assert mapped_deal["Deal ID"] == deal_id
    assert mapped_deal["Deal Name"] == deal["name"]

    print("\nTEST PASSED!")


if __name__ == "__main__":
    main()
