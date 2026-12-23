
from services.sync_service import ContactSyncService


def main():
    sync_service = ContactSyncService()
    sync_service.sync_contacts()


if __name__ == "__main__":
    main()
