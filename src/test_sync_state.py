
from services.sync_state import SyncState


def main():
    state = SyncState()

    # Đọc trạng thái hiện tại
    last_sync = state.get_last_sync()

    print("Last sync hiện tại:", last_sync)

    # Thử lưu một mốc thời gian
    test_time = "2026-12-23 20:00:00"

    state.save(test_time)

    # Đọc lại để xác nhận
    saved_time = state.get_last_sync()

    print("Last sync sau khi lưu:", saved_time)

    assert saved_time == test_time

    print("TEST SYNC STATE: PASSED")


if __name__ == "__main__":
    main()
