
import logging
from pathlib import Path
from logging.handlers import RotatingFileHandler


# Xác định thư mục gốc của project
BASE_DIR = Path(__file__).resolve().parents[2]

# Thư mục lưu log
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "import.log"


def get_logger(name="odoo_google_sync"):
    """
    Tạo logger ghi log ra Terminal và file.
    """

    logger = logging.getLogger(name)

    # Tránh tạo handler trùng lặp
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    logger.propagate = False

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Ghi log ra Terminal
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Ghi log ra file, giới hạn 1 MB
    # Khi đầy sẽ tạo file backup, tối đa 3 file backup.
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )

    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
