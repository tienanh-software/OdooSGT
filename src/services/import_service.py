from utils.logger import get_logger

logger = get_logger("ImportService")
class ImportService:
    """
    Xử lý nghiệp vụ Import Contact từ Google Sheets vào Odoo.
    """

    MAX_RETRIES = 3

    def __init__(self, odoo_client, sheets_client):
        self.odoo = odoo_client
        self.sheets = sheets_client

    @staticmethod
    def clean(value):
        """Chuẩn hóa dữ liệu đầu vào."""
        if value is None:
            return ""

        value = str(value).strip()

        if value.lower() in ("none", "null", "[link removed]"):
            return ""

        return value

    def validate_and_build_values(self, data):
        """Validate dữ liệu và chuyển thành fields của Odoo res.partner."""

        firstname = self.clean(data.get("firstname"))
        lastname = self.clean(data.get("lastname"))

        name = " ".join(
            part for part in [firstname, lastname] if part
        )

        email = self.clean(data.get("email"))
        phone = self.clean(data.get("phone"))

        if not name:
            raise ValueError("Thiếu firstname và lastname.")

        if not email and not phone:
            raise ValueError("Phải có email hoặc phone.")

        values = {"name": name}

        optional_fields = {
            "email": email,
            "phone": phone,
            "mobile": self.clean(data.get("mobilephone")),
            "function": self.clean(data.get("jobtitle")),
            "website": self.clean(data.get("website")),
            "x_event": self.clean(data.get("event")),
            "x_event_location": self.clean(
                data.get("event_location")
            ),
        }

        for field, value in optional_fields.items():
            if value:
                values[field] = value

        # Tìm Company có sẵn trong Odoo
        company_name = self.clean(data.get("company"))

        if company_name:
            companies = self.odoo.find_company(company_name)

            if len(companies) == 0:
                raise ValueError(
                    f"Không tìm thấy Company: {company_name}"
                )

            if len(companies) > 1:
                raise ValueError(
                    f"Có nhiều Company trùng tên: {company_name}"
                )

            values["parent_id"] = companies[0]["id"]

        # Tìm Country có sẵn trong Odoo
        country_name = self.clean(data.get("country"))

        if country_name:
            countries = self.odoo.find_country(country_name)

            if len(countries) == 0:
                raise ValueError(
                    f"Không tìm thấy Country: {country_name}"
                )

            if len(countries) > 1:
                raise ValueError(
                    f"Có nhiều Country trùng tên: {country_name}"
                )

            values["country_id"] = countries[0]["id"]

        return values

    def find_existing_contact(self, data):
        """
        Tìm Contact theo Email.
        Chỉ tìm theo Phone nếu không có Email.
        """

        email = self.clean(data.get("email"))
        phone = self.clean(data.get("phone"))

        if email:
            contacts = self.odoo.find_contact_by_email(email)
            search_type = "email"

        elif phone:
            contacts = self.odoo.find_contact_by_phone(phone)
            search_type = "phone"

        else:
            raise ValueError(
                "Không có email hoặc phone để tìm kiếm."
            )

        if len(contacts) > 1:
            raise ValueError(
                f"Tìm thấy nhiều Contact trùng {search_type}."
            )

        return contacts[0] if contacts else None

    def get_duplicate_rows(self, records):
        """
        Phát hiện dữ liệu trùng trong cùng một đợt Import.

        Ưu tiên Email. Nếu không có Email thì dùng Phone.
        Giữ dòng xuất hiện đầu tiên, đánh dấu các dòng sau là trùng.
        """

        seen = {}
        duplicate_rows = {}

        for row in records:
            row_number = row["row_number"]
            data = row["data"]

            email = self.clean(data.get("email")).lower()
            phone = self.clean(data.get("phone"))

            if email:
                key = ("email", email)

            elif phone:
                key = ("phone", phone)

            else:
                continue

            if key in seen:
                first_row = seen[key]

                duplicate_rows[row_number] = (
                    f"Trùng {key[0]} với Row {first_row} "
                    "trong Google Sheets."
                )
            else:
                seen[key] = row_number

        return duplicate_rows

    def import_one(self, row):
        """Import một dòng dữ liệu."""

        row_number = row["row_number"]
        data = row["data"]

        retry_count = int(data.get("retry_count") or 0)

        if retry_count >= self.MAX_RETRIES:
            self.sheets.update_import_result(
                row_number=row_number,
                status="ERROR",
                odoo_contact_id=data.get("odoo_contact_id", ""),
                error_message="Đã vượt quá số lần thử tối đa.",
                retry_count=retry_count,
            )

            print(
                f"[ERROR] Row {row_number}: "
                "Đã vượt quá số lần thử tối đa."
            )

            return "error"

        try:
            values = self.validate_and_build_values(data)

            existing_contact = self.find_existing_contact(data)

            if existing_contact:
                contact_id = existing_contact["id"]

                self.odoo.update_contact(
                    contact_id,
                    values,
                )

                status = "UPDATED"

            else:
                contact_id = self.odoo.create_contact(values)

                status = "SUCCESS"

            self.sheets.update_import_result(
                row_number=row_number,
                status=status,
                odoo_contact_id=contact_id,
                error_message="",
                retry_count=retry_count,
            )

            print(
                f"[{status}] Row {row_number} - "
                f"Contact ID: {contact_id}"
            )

            return "success"

        except Exception as error:
            retry_count += 1

            self.sheets.update_import_result(
                row_number=row_number,
                status="ERROR",
                odoo_contact_id=data.get("odoo_contact_id", ""),
                error_message=str(error)[:500],
                retry_count=retry_count,
            )

            print(
                f"[ERROR] Row {row_number}: {error}"
            )

            return "error"

    def run_import(self):
        """Chạy Import tất cả dòng NEW."""

        records = self.sheets.get_new_records()

        stats = {
            "total": len(records),
            "success": 0,
            "error": 0,
        }

        print(f"\nTổng số dòng cần Import: {stats['total']}")

        # Kiểm tra trùng dữ liệu trước khi Import
        duplicate_rows = self.get_duplicate_rows(records)

        for row in records:
            row_number = row["row_number"]

            # Nếu dòng bị trùng trong cùng đợt Import
            if row_number in duplicate_rows:
                data = row["data"]
                retry_count = int(data.get("retry_count") or 0)
                retry_count += 1

                error_message = duplicate_rows[row_number]

                self.sheets.update_import_result(
                    row_number=row_number,
                    status="ERROR",
                    odoo_contact_id=data.get("odoo_contact_id", ""),
                    error_message=error_message,
                    retry_count=retry_count,
                )

                print(
                    f"[ERROR] Row {row_number}: {error_message}"
                )

                stats["error"] += 1
                continue

            result = self.import_one(row)

            if result == "success":
                stats["success"] += 1
            else:
                stats["error"] += 1

        print("\n========== IMPORT SUMMARY ==========")
        print(f"Total:   {stats['total']}")
        print(f"Success: {stats['success']}")
        print(f"Error:   {stats['error']}")

        return stats
