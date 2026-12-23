
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
STATE_FILE = BASE_DIR / "config" / "sync_state.json"


class SyncState:
    """
    Quản lý trạng thái đồng bộ dữ liệu.

    last_sync:
    Thời điểm đồng bộ gần nhất thành công.
    """

    def __init__(self):
        self.state_file = STATE_FILE

    def load(self):
        """
        Đọc trạng thái đồng bộ từ JSON.
        """

        if not self.state_file.exists():
            return {"last_sync": None}

        try:
            with self.state_file.open(
                "r",
                encoding="utf-8",
            ) as file:
                state = json.load(file)

            return {
                "last_sync": state.get("last_sync")
            }

        except (json.JSONDecodeError, OSError) as error:
            raise RuntimeError(
                f"Không thể đọc Sync State: {error}"
            ) from error

    def get_last_sync(self):
        """
        Lấy thời điểm đồng bộ gần nhất.
        """

        state = self.load()
        return state.get("last_sync")

    def save(self, last_sync):
        """
        Lưu mốc đồng bộ mới.

        Ghi file tạm trước, sau đó thay thế file chính
        để tránh file JSON bị ghi dở nếu chương trình lỗi.
        """

        self.state_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        state = {
            "last_sync": last_sync
        }

        temp_file = self.state_file.with_suffix(".tmp")

        try:
            with temp_file.open(
                "w",
                encoding="utf-8",
            ) as file:
                json.dump(
                    state,
                    file,
                    ensure_ascii=False,
                    indent=4,
                )

            temp_file.replace(self.state_file)

            print(f"Đã lưu last_sync: {last_sync}")

        except OSError as error:
            raise RuntimeError(
                f"Không thể lưu Sync State: {error}"
            ) from error
