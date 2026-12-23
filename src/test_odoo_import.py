
from clients.odoo_client import OdooClient


def main():
    odoo = OdooClient()

    print("\n========== TEST EMAIL ==========")

    contacts = odoo.find_contact_by_email(
        "minh.nguyen@techviet.example.com"
    )
    print(contacts)

    print("\n========== TEST PHONE ==========")

    contacts = odoo.find_contact_by_phone(
        "+84 28 3822 1234"
    )
    print(contacts)

    print("\n========== TEST COMPANY ==========")

    companies = odoo.find_company(
        "TechViet Solutions"
    )
    print(companies)

    print("\n========== TEST COUNTRY ==========")

    countries = odoo.find_country("Vietnam")
    print(countries)

    print("\n========== TEST COMPLETED ==========")


if __name__ == "__main__":
    main()
