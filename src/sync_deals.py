
from clients.odoo_client import OdooClient
from clients.google_sheets_client import GoogleSheetsClient
from utils.deal_mapper import DealMapper
from utils.logger import get_logger


logger = get_logger()


def main():
    print("\n========== ODOO TO GOOGLE SHEETS SYNC ==========\n")
    logger.info("=" * 50)
    logger.info("START ODOO TO GOOGLE SHEETS SYNC")

    try:
        # 1. Connect Odoo
        odoo = OdooClient()
        odoo.connect()
        logger.info("Odoo connection successful")

        # 2. Get deals
        raw_deals = odoo.get_deals(limit=1000)
        print(f"Tổng Deal lấy từ Odoo: {len(raw_deals)}")
        logger.info("Total deals fetched from Odoo: %s", len(raw_deals))

        # 3. Mapping
        normalized_deals = DealMapper.normalize_deals(raw_deals)
        print("Data Mapping: COMPLETED")
        logger.info("Deal data mapping completed")

        # 4. Connect Google Sheets
        google = GoogleSheetsClient()
        google.connect()
        google.get_or_create_worksheet()
        google.setup_headers()
        logger.info("Google Sheets connection successful")

        # 5. Upsert deals
        stats = google.upsert_deals(normalized_deals)
        logger.info(
            "Sync result | Total: %s | Inserted: %s | Updated: %s | Skipped: %s",
            len(normalized_deals),
            stats["inserted"],
            stats["updated"],
            stats["skipped"]
        )

        # 6. Update Summary
        google.update_summary()
        logger.info("Summary dashboard updated successfully")

        print("\n========== SYNC SUMMARY ==========")
        print(f"Total:   {len(normalized_deals)}")
        print(f"Inserted: {stats['inserted']}")
        print(f"Updated:  {stats['updated']}")
        print(f"Skipped:  {stats['skipped']}")
        print("\nSYNC COMPLETED!")

        logger.info("SYNC COMPLETED SUCCESSFULLY")

    except Exception:
        logger.exception("SYNC FAILED")
        print("\nSYNC FAILED! Vui lòng kiểm tra logs/sync.log")
        raise

    finally:
        logger.info("END SYNC PROCESS")


if __name__ == "__main__":
    main()
