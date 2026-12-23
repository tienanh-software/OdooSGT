
from clients.odoo_client import OdooClient


def main():
    odoo = OdooClient()

    print("\n========== CHECK ODOO CONTACT FIELDS ==========")

    # Lấy danh sách các trường của model res.partner
    fields = odoo.models.execute_kw(
        odoo.db,
        odoo.uid,
        odoo.password,
        "res.partner",
        "fields_get",
        [],
        {
            "attributes": [
                "string",
                "type",
                "relation",
                "required",
            ]
        },
    )

    # Các trường Google Sheets cần mapping
    required_fields = [
        "name",
        "firstname",
        "lastname",
        "email",
        "phone",
        "mobile",
        "function",
        "parent_id",
        "website",
        "country_id",
        "event",
        "event_location",
        "x_event",
        "x_event_location",
    ]

    print("\n--- FIELD MAPPING ---")

    for field_name in required_fields:
        field_info = fields.get(field_name)

        if field_info:
            print(
                f"[AVAILABLE] {field_name}"
                f" | Label: {field_info.get('string')}"
                f" | Type: {field_info.get('type')}"
                f" | Relation: {field_info.get('relation')}"
            )
        else:
            print(f"[NOT FOUND] {field_name}")

    # Đọc thử 5 Contact hiện có
    print("\n--- SAMPLE CONTACTS ---")

    contacts = odoo.models.execute_kw(
        odoo.db,
        odoo.uid,
        odoo.password,
        "res.partner",
        "search_read",
        [[("is_company", "=", False)]],
        {
            "fields": [
                "id",
                "name",
                "email",
                "phone",
                "mobile",
                "function",
                "parent_id",
                "website",
                "country_id",
            ],
            "limit": 5,
        },
    )

    for contact in contacts:
        print(contact)

    print("\n========== CHECK COMPLETED ==========")


if __name__ == "__main__":
    main()
