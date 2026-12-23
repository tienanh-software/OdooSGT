
from clients.odoo_client import OdooClient
from services.sync_state import SyncState

odoo = OdooClient()
state = SyncState()

last_sync = state.get_last_sync()

contact = odoo.models.execute_kw(
    odoo.db,
    odoo.uid,
    odoo.password,
    "res.partner",
    "read",
    [[7]],
    {
        "fields": [
            "id",
            "name",
            "phone",
            "write_date",
        ]
    },
)

print("\n========== INCREMENTAL DEBUG ==========")
print("Last sync:", last_sync)

if contact:
    print("Contact ID:", contact[0]["id"])
    print("Name:", contact[0]["name"])
    print("Phone:", contact[0]["phone"])
    print("Write date:", contact[0]["write_date"])

    if contact[0]["write_date"] > last_sync:
        print("RESULT: Contact SHOULD be synchronized")
    else:
        print("RESULT: Contact is NOT newer than last_sync")
else:
    print("Không tìm thấy Contact ID 7")

print("=======================================")
