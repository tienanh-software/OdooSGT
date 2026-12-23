
from clients.odoo_client import OdooClient


def main():
    odoo = OdooClient()

    total = 0

    for contact in odoo.get_contacts(page_size=5):
        print(contact)
        total += 1

    print("\nTổng số Contact:", total)


if __name__ == "__main__":
    main()
