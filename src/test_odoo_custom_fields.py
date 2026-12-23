
from clients.odoo_client import OdooClient


def main():
    odoo = OdooClient()

    fields = odoo.models.execute_kw(
        odoo.db,
        odoo.uid,
        odoo.password,
        "res.partner",
        "fields_get",
        [["x_event", "x_event_location"]],
        {
            "attributes": [
                "string",
                "type",
                "readonly",
            ]
        },
    )

    print("\n========== CUSTOM FIELDS ==========")

    for field_name, info in fields.items():
        print(
            f"{field_name}: "
            f"Label={info.get('string')}, "
            f"Type={info.get('type')}, "
            f"Readonly={info.get('readonly')}"
        )


if __name__ == "__main__":
    main()
