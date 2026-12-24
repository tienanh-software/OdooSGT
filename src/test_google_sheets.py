
from clients.google_sheets_client import GoogleSheetsClient


def main():
    client = GoogleSheetsClient()
    client.test_connection()


if __name__ == "__main__":
    main()
