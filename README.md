# Odoo Contacts to Google Sheets Synchronization

## 1. Project Overview

This project is a Python application that synchronizes contact information from Odoo CRM to Google Sheets through their APIs.

The application retrieves contact records from Odoo, checks whether each contact already exists in Google Sheets, and then creates new rows or updates existing rows.

It also supports incremental synchronization to retrieve only contacts that have been modified since the previous successful synchronization.

The main objective is to reduce manual data entry, maintain consistent contact information, and prevent duplicate records during synchronization.

## 2. Objectives

The project aims to implement the following functionalities:

- Connect to Odoo using XML-RPC API.
- Retrieve contact records from the Odoo database.
- Support pagination when retrieving contacts.
- Connect to Google Sheets using the Google Sheets API.
- Export contact information from Odoo to Google Sheets.
- Identify existing contacts using their Odoo Contact ID.
- Update existing spreadsheet rows when contact information changes.
- Append new rows when new contacts are found.
- Support incremental synchronization using the `write_date` field.
- Store the last successful synchronization timestamp.
- Handle synchronization errors and display execution statistics.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.12 | Main programming language |
| Odoo 18 Community | Source system for contact data |
| XML-RPC | Communication with the Odoo API |
| Google Sheets API | Spreadsheet integration |
| gspread | Python library for Google Sheets |
| python-dotenv | Environment variable management |
| JSON | Local synchronization state storage |

## 4. System Architecture

The application follows a modular structure that separates API clients, synchronization logic, and synchronization state management.

```text
odoo-google-sync/
│
├── config/
│   ├── service-account.json
│   └── sync_state.json
│
├── src/
│   ├── clients/
│   │   ├── __init__.py
│   │   ├── odoo_client.py
│   │   └── google_sheets_client.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── sync_service.py
│   │   └── sync_state.py
│   │
│   ├── test_odoo_connection.py
│   ├── test_odoo_client.py
│   ├── test_google_sheets.py
│   ├── test_google_sheets_client.py
│   ├── test_sync_state.py
│   ├── test_incremental_debug.py
│   ├── test_odoo_write.py
│   └── run_sync.py
│
├── .env
├── .env.example
├── .gitignore
└── requirements.txt
```

### Main Components

**OdooClient**

Responsible for connecting to Odoo through XML-RPC, authenticating users, and retrieving contact records from the `res.partner` model.

**GoogleSheetsClient**

Responsible for connecting to Google Sheets, checking spreadsheet headers, retrieving existing records, appending new records, and updating existing rows.

**ContactSyncService**

Coordinates the synchronization process between Odoo and Google Sheets. It identifies existing records, creates new rows, updates existing rows, and collects execution statistics.

**SyncState**

Manages the synchronization timestamp using a local JSON file. This timestamp is used to determine which contacts need to be retrieved during incremental synchronization.

## 5. Data Mapping

The application retrieves contact information from the Odoo `res.partner` model.

The following fields are synchronized:

| Odoo Field | Google Sheets Column | Description |
|---|---|---|
| `id` | Odoo Contact ID | Unique contact identifier |
| `name` | Name | Contact name |
| `email` | Email | Contact email address |
| `phone` | Phone | Contact phone number |
| `parent_id` | Company | Related company name |
| `write_date` | Last Updated | Last modification timestamp |

The application currently retrieves individual contacts using the following domain:

```python
domain = [("is_company", "=", False)]
```

## 6. Synchronization Process

### 6.1 Initial Synchronization

When the application runs for the first time and no previous synchronization timestamp exists, it retrieves all individual contacts from Odoo.

For each contact:

1. Retrieve the contact information from Odoo.
2. Check whether its Odoo Contact ID already exists in Google Sheets.
3. If the ID does not exist, append a new row.
4. If the ID already exists, update the corresponding row.
5. Record the synchronization statistics.

### 6.2 Incremental Synchronization

After the initial synchronization, the application uses the `write_date` field to identify modified contacts.

The filtering condition is:

```python
domain.append(("write_date", ">", last_sync))
```

Only contacts whose modification timestamps are newer than the previous synchronization timestamp are retrieved.

The application then checks each contact ID:

- Existing contact: Update the corresponding Google Sheets row.
- New contact: Append a new row.

After a successful synchronization without errors, the application updates the `last_sync` timestamp.

If synchronization errors occur, the previous timestamp is retained so that failed records can be retried during a subsequent synchronization.

### 6.3 Pagination

The application retrieves contacts in smaller batches instead of requesting all records at once.

The current synchronization service uses a page size of five records for testing.

Pagination helps manage larger datasets and reduces the amount of data processed in a single API request.

## 7. Google Sheets Structure

The spreadsheet contains the following columns:

| Column | Description |
|---|---|
| Odoo Contact ID | Unique identifier from Odoo |
| Name | Contact name |
| Email | Contact email |
| Phone | Contact phone number |
| Company | Related company |
| Last Updated | Last modification timestamp |

The Odoo Contact ID is used as the primary matching key to prevent duplicate records.

Contacts with the same name or email address can still be stored as separate records when they have different Odoo IDs.

## 8. Configuration

The application uses environment variables to store connection settings.

Create a `.env` file in the project root directory.

Example:

```env
ODOO_URL=http://localhost:8070
ODOO_DB=your_database
ODOO_USERNAME=your_odoo_username
ODOO_PASSWORD=your_odoo_password

GOOGLE_CREDENTIALS_FILE=config/service-account.json
GOOGLE_SHEET_ID=your_google_sheet_id
GOOGLE_WORKSHEET_NAME=Odoo Contacts Sync
```

Replace the example values with the actual configuration.

The Google service account must have Editor access to the target Google spreadsheet.

The following files contain sensitive information and should not be committed to version control:

- `.env`
- `config/service-account.json`
- `venv/`

## 9. Installation and Setup

### Step 1: Clone the Project

```bash
git clone <repository-url>
cd odoo-google-sync
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 3: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

Create the `.env` file and configure the Odoo and Google Sheets credentials.

Place the Google service account JSON file inside the `config` directory.

### Step 6: Configure Google Sheets Access

Share the target Google spreadsheet with the service account email address and grant Editor permission.

Ensure that the spreadsheet ID and worksheet name are correctly configured in `.env`.

## 10. Running the Application

To start the synchronization process, execute:

```bash
python src/run_sync.py
```

The application will:

1. Connect to Odoo.
2. Connect to Google Sheets.
3. Load the previous synchronization timestamp.
4. Retrieve the relevant contacts from Odoo.
5. Create or update spreadsheet records.
6. Save the new synchronization timestamp if no errors occur.
7. Display the synchronization summary.

## 11. Testing and Verification

The project includes test scripts for verifying the main components.

| Test File | Purpose |
|---|---|
| `test_odoo_connection.py` | Verify Odoo authentication |
| `test_odoo_client.py` | Verify contact retrieval |
| `test_google_sheets.py` | Verify Google Sheets connection |
| `test_google_sheets_client.py` | Verify spreadsheet operations |
| `test_sync_state.py` | Verify synchronization state management |
| `test_incremental_debug.py` | Inspect incremental filtering conditions |
| `test_odoo_write.py` | Verify updating an Odoo contact through XML-RPC |

### Incremental Synchronization Test

The incremental synchronization process was tested by modifying the phone number of an existing Odoo contact.

The application successfully detected the modified contact and updated the corresponding Google Sheets row.

Example execution result:

```text
========== START CONTACT SYNC ==========
Last sync: 2026-12-23 13:18:23

Đã đọc 1 Contact tại offset 0
[UPDATE] Contact ID 7 - Marc Demo

Đã lưu last_sync: 2026-12-23 13:22:23
Incremental Sync hoàn tất!

========== SYNC SUMMARY ==========
Total read   : 1
Created      : 0
Updated      : 1
Errors       : 0
==================================
```

The test confirmed that:

- The application detected the modified contact.
- The existing spreadsheet row was updated instead of creating a duplicate.
- The new phone number was reflected in Google Sheets.
- The synchronization timestamp was updated successfully.
- No synchronization errors occurred.

### Duplicate Prevention Test

The application was also tested with multiple contacts having the same name and email address but different Odoo Contact IDs.

Each contact was maintained as a separate spreadsheet record because the synchronization process uses the Odoo Contact ID as its matching key.

## 12. Error Handling and Logging

The application tracks the following statistics:

| Statistic | Description |
|---|---|
| Total read | Number of contacts retrieved from Odoo |
| Created | Number of new spreadsheet rows |
| Updated | Number of existing spreadsheet rows updated |
| Errors | Number of synchronization errors |

If an individual contact cannot be synchronized, the application records the error and continues processing other contacts.

The synchronization timestamp is only updated when the synchronization process finishes without errors.

## 13. Current Scope and Future Improvements

The current implementation focuses on exporting contacts from Odoo to Google Sheets.

Potential future improvements include:

- Implementing an overlap window to reduce the risk of missing updates around synchronization boundaries.
- Improving structured logging and error reporting.
- Adding automated scheduled synchronization.
- Supporting configurable pagination and larger datasets.
- Implementing the reverse synchronization process from Google Sheets to Odoo.
- Adding validation and retry mechanisms for imported records.
- Supporting synchronization monitoring and reporting.

## 14. Conclusion

This project demonstrates how Python can integrate Odoo CRM with Google Sheets through APIs.

The implemented application supports initial synchronization, incremental synchronization, pagination, duplicate prevention, record updates, and synchronization state management.

The testing process confirmed that modified Odoo contacts can be detected and their corresponding Google Sheets records can be updated successfully.

The project provides a foundation for further development of a bidirectional synchronization system between Odoo and Google Sheets.