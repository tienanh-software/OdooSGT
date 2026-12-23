# Odoo – Google Sheets Integration

A Python application that integrates Odoo CRM Contacts with Google Sheets using the Odoo XML-RPC API and Google Sheets API.

The project supports two main workflows:

1. **Export Contacts:** Synchronize Contacts from Odoo to Google Sheets.
2. **Import Contacts:** Import Contact data from Google Sheets into Odoo.

## 1. Technologies

- Python 3.12
- Odoo 18 Community
- Odoo XML-RPC API
- Google Sheets API
- gspread
- python-dotenv
- Google Service Account

## 2. Project Structure

```text
odoo-google-sync/
│
├── config/
│   └── service-account.json
│
├── logs/
│   └── import.log
│
├── src/
│   ├── clients/
│   │   ├── odoo_client.py
│   │   ├── google_sheets_client.py
│   │   └── google_sheets_import_client.py
│   │
│   ├── services/
│   │   ├── sync_service.py
│   │   └── import_service.py
│   │
│   ├── utils/
│   │   ├── sync_state.py
│   │   └── logger.py
│   │
│   ├── test_odoo_fields.py
│   ├── test_google_sheets.py
│   ├── test_import_service.py
│   └── ...
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 3. Requirements

- Python 3.12 or later
- A running Odoo instance with CRM/Contacts access
- A Google account
- A Google Cloud project with Google Sheets API enabled

## 4. Installation

### Step 1: Clone the repository

```bash
git clone <repository-url>
cd odoo-google-sync
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file in the project root:

```env
ODOO_URL=http://localhost:8070
ODOO_DB=Test
ODOO_USERNAME=your_odoo_username
ODOO_PASSWORD=your_odoo_password

GOOGLE_CREDENTIALS_FILE=config/service-account.json
GOOGLE_SHEET_ID=your_google_sheet_id

GOOGLE_WORKSHEET_NAME=Odoo Contacts Sync
GOOGLE_IMPORT_WORKSHEET_NAME=Sales Import
```

Replace the example values with your actual configuration.

**Important:** Do not commit `.env` or `config/service-account.json` to Git.

### Step 5: Configure Google Sheets API

1. Create a project in Google Cloud Console.
2. Enable Google Sheets API.
3. Create a Service Account.
4. Download its JSON credentials.
5. Save the file as `config/service-account.json`.
6. Share your Google Spreadsheet with the Service Account email address and grant Editor access.

## 5. Task 1 – Export Contacts from Odoo to Google Sheets

### Description

This workflow retrieves individual Contacts from Odoo and synchronizes them to the `Odoo Contacts Sync` worksheet.

### Main features

- Connect to Odoo through XML-RPC.
- Retrieve Contacts from `res.partner`.
- Read records using pagination.
- Use Odoo Contact ID to identify existing records.
- Update existing Google Sheets rows.
- Append new records.
- Avoid duplicate rows based on Odoo Contact ID.
- Support incremental synchronization using `write_date`.
- Store the last successful synchronization timestamp.
- Handle missing email and phone values.
- Display synchronization statistics.

### Synchronization fields

| Field           | Description                    |
| --------------- | ------------------------------ |
| Odoo Contact ID | Unique Odoo Contact identifier |
| Name            | Contact name                   |
| Email           | Contact email                  |
| Phone           | Contact phone number           |
| Company         | Related company                |
| Write Date      | Last modification timestamp    |

### Synchronization behavior

- If the Odoo Contact ID already exists in Google Sheets, update the corresponding row.
- If the Odoo Contact ID does not exist, append a new row.
- Incremental synchronization retrieves records modified after the previous successful synchronization timestamp.

## 6. Task 2 – Import Contacts from Google Sheets to Odoo

### Description

This workflow reads data from the `Sales Import` worksheet and creates or updates Contacts in Odoo.

The target Odoo model is `res.partner`.

### Main features

- Process only rows with `status = NEW`.
- Validate required data.
- Require at least an email or phone number.
- Search for existing Contacts by email first.
- If email is unavailable, search by phone.
- Update existing Contacts instead of creating duplicates.
- Create new Contacts when no matching record exists.
- Resolve existing Company and Country records.
- Write the import result back to Google Sheets.
- Support retry handling.
- Detect duplicate email or phone values within the current import batch.
- Record import activities and errors in a log file.

### Google Sheets columns

| Column          | Description                        |
| --------------- | ---------------------------------- |
| firstname       | First name                         |
| lastname        | Last name                          |
| email           | Email address                      |
| phone           | Phone number                       |
| mobilephone     | Mobile number                      |
| jobtitle        | Job title                          |
| company         | Existing Company name in Odoo      |
| website         | Website                            |
| country         | Country name                       |
| event           | Event information                  |
| event_location  | Event location                     |
| status          | Import status                      |
| odoo_contact_id | Created or updated Odoo Contact ID |
| error_message   | Error description                  |
| retry_count     | Number of failed attempts          |

### Field mapping

| Google Sheets        | Odoo (`res.partner`) |
| -------------------- | -------------------- |
| firstname + lastname | name                 |
| email                | email                |
| phone                | phone                |
| mobilephone          | mobile               |
| jobtitle             | function             |
| company              | parent_id            |
| website              | website              |
| country              | country_id           |
| event                | x_event              |
| event_location       | x_event_location     |

**Note:** `x_event` and `x_event_location` are custom fields and must exist in the Odoo database.

### Import status

| Status  | Description                     |
| ------- | ------------------------------- |
| NEW     | Waiting to be imported          |
| SUCCESS | A new Contact was created       |
| UPDATED | An existing Contact was updated |
| ERROR   | Import failed                   |

### Duplicate handling

- Email is the primary matching field.
- Phone is used when email is unavailable.
- If multiple matching Odoo Contacts are found, the row is marked as an error.
- Duplicate email or phone values within the current batch are detected before importing subsequent duplicate rows.

### Retry mechanism

The importer supports a maximum of three failed attempts per row.

- Failed attempts increase `retry_count`.
- Rows can be retried by changing their status back to `NEW`.
- Rows that have reached the retry limit are not imported again.

## 7. Logging

The application uses Python's built-in `logging` module.

Import logs are written to:

```text
logs/import.log
```

Logging supports:

- Console output.
- Persistent log file.
- Timestamped log entries.
- INFO, WARNING, and ERROR levels.
- Exception details for debugging.
- Log rotation to limit file size.

Example:

```text
2026-12-23 21:30:00 | INFO     | ImportService | ========== START IMPORT ==========
2026-12-23 21:30:01 | INFO     | ImportService | SUCCESS | Row 2 | Contact ID: 45
2026-12-23 21:30:02 | INFO     | ImportService | IMPORT SUMMARY | Total: 1 | Success: 1 | Error: 0
```

## 8. Running the Application

Activate the virtual environment first:

```powershell
.\venv\Scripts\Activate.ps1
```

Run the relevant test or execution script from the project root.

For example, to test the import workflow:

```powershell
python src/test_import_service.py
```

Other test scripts can be used to verify Odoo connectivity, Google Sheets connectivity, and synchronization behavior.

## 9. Security

- Store credentials in `.env`.
- Keep Google Service Account credentials outside version control.
- Use `.gitignore` to exclude sensitive configuration and runtime files.
- Do not hardcode passwords or API credentials in source code.

## 10. Current Scope

The project currently focuses on synchronizing individual Contacts between Odoo and Google Sheets.

It provides:

- Odoo-to-Google Sheets synchronization.
- Google Sheets-to-Odoo import.
- Duplicate detection.
- Incremental synchronization.
- Retry handling.
- Import logging.

The project is intended as an integration application and can be extended with additional validation rules, scheduled synchronization, and reporting features.

## 11. License

This project is developed for learning and integration practice.
