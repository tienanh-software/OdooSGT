from utils.logger import get_logger

logger = get_logger("TestLogger")

logger.info("TEST INFO - Logging hoạt động")
logger.warning("TEST WARNING - Kiểm tra file")
logger.error("TEST ERROR - Kiểm tra lỗi")

print("Đã chạy test logger.")