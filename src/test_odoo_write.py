
from clients.odoo_client import OdooClient

odoo = OdooClient()

contact_id = 7
test_phone = "4416952334999"

# Đọc trước khi cập nhật
before = odoo.models.execute_kw(
    odoo.db,
    odoo.uid,
    odoo.password,
    "res.partner",
    "read",
    [[contact_id]],
    {"fields": ["id", "name", "phone", "write_date"]},
)

print("\nBEFORE:")
print(before)

# Cập nhật Phone
result = odoo.models.execute_kw(
    odoo.db,
    odoo.uid,
    odoo.password,
    "res.partner",
    "write",
    [[contact_id], {"phone": test_phone}],
)

print("\nWRITE RESULT:", result)

# Đọc lại sau khi cập nhật
after = odoo.models.execute_kw(
    odoo.db,
    odoo.uid,
    odoo.password,
    "res.partner",
    "read",
    [[contact_id]],
    {"fields": ["id", "name", "phone", "write_date"]},
)

print("\nAFTER:")
print(after)
