
from clients.odoo_client import OdooClient


def main():
    odoo = OdooClient()

    print("\n========== ODOO CONFIG ==========")
    print("URL:", odoo.url)
    print("Database:", odoo.db)
    print("UID:", odoo.uid)

    print("\n========== SEARCH CUSTOM FIELDS ==========")

    fields = odoo.models.execute_kw(
        odoo.db,
        odoo.uid,
        odoo.password,
        "ir.model.fields",
        "search_read",
        [[
            "|",
            ("name", "ilike", "event"),
            ("field_description", "ilike", "event"),
        ]],
        {
            "fields": [
                "name",
                "field_description",
                "model",
                "state",
                "ttype",
            ],
            "limit": 100,
        },
    )

    if not fields:
        print("No Event fields found.")

    for field in fields:
        print(field)

    print("\n========== CHECK RES.PARTNER ==========")

    partner_fields = odoo.models.execute_kw(
        odoo.db,
        odoo.uid,
        odoo.password,
        "res.partner",
        "fields_get",
        [],
        {
            "attributes": ["string", "type", "relation"],
        },
    )

    for name, info in partner_fields.items():
        if "event" in name.lower():
            print(name, info)

    print("\n========== DEBUG COMPLETED ==========")


if __name__ == "__main__":
    main()
