
from src.services.deal_service import DealSyncService


def main():
    print("\n========== TEST DEAL SYNC SERVICE ==========\n")

    service = DealSyncService()

    # Deal ID 13 là Deal thật em đã kiểm tra ở bước trước
    result = service.sync_deal(13)

    print("\n========== SYNC RESULT ==========")

    for key, value in result.items():
        print(f"{key}: {value}")

    assert result["status"] == "success"

    print("\nTEST PASSED!")


if __name__ == "__main__":
    main()
