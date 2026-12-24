
from clients.odoo_client import OdooClient


def main():
    client = OdooClient()
    client.test_connection()


if __name__ == "__main__":
    main()
