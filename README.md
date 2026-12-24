# Odoo CRM to Google Sheets Sync

## 1. Introduction

This project integrates Odoo CRM with Google Sheets using Python.

The application retrieves CRM Opportunities from Odoo, transforms the data into a standardized format, and synchronizes it with Google Sheets.

The synchronization process supports Insert, Update, and Skip operations to prevent duplicate records and unnecessary updates.

## 2. Features

- Connect to Odoo using XML-RPC API.
- Retrieve CRM Opportunities from `crm.lead`.
- Normalize Odoo data, including Many2one fields.
- Connect to Google Sheets using a Google Service Account.
- Automatically create worksheets and configure headers.
- Synchronize records using Deal ID.
- Insert new Deals.
- Update existing Deals when data changes.
- Skip unchanged Deals.
- Normalize numeric and date values before comparison.
- Generate a Summary Dashboard.
- Record synchronization activities and errors in log files.

## 3. Technologies

- Python 3.12
- Odoo XML-RPC API
- Google Sheets API
- gspread
- Google Authentication
- python-dotenv
- Logging

## 4. Project Structure

```text
odoo-deals-google-sheets/
│
├── config/
│   └── service-account.json
│
├── data/
│   └── sync_state.json
│
├── logs/
│   └── sync.log
│
├── src/
│   ├── clients/
│   │   ├── odoo_client.py
│   │   └── google_sheets_client.py
│   │
│   ├── utils/
│   │   ├── deal_mapper.py
│   │   └── logger.py
│   │
│   ├── test_odoo_deals.py
│   ├── test_deal_mapper.py
│   ├── test_google_sheets.py
│   └── sync_deals.py
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## 5. Installation

### Step 1: Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd odoo-deals-google-sheets
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

## 6. Configuration

### Odoo Configuration

Create a `.env` file in the project root:

```env
ODOO_URL=
ODOO_DB=
ODOO_USERNAME=
ODOO_PASSWORD=
```

Fill in the connection information for your Odoo instance.

### Google Sheets Configuration

Add the Google Service Account JSON file:

```text
config/service-account.json
```

Configure the remaining environment variables:

```env
GOOGLE_CREDENTIALS_FILE=config/service-account.json
GOOGLE_SHEET_ID=
GOOGLE_WORKSHEET_NAME=Deal
```

Share the target Google Spreadsheet with the Service Account email address and grant Editor access.

**Important:** Never commit `.env` or `service-account.json` to GitHub.

## 7. Run the Application

Execute the synchronization script:

```bash
python src/sync_deals.py
```

The application will:

1. Connect to Odoo.
2. Retrieve CRM Opportunities.
3. Normalize Deal data.
4. Connect to Google Sheets.
5. Insert, update, or skip records.
6. Update the Summary Dashboard.
7. Write execution logs.

## 8. Synchronization Logic

The application uses Deal ID as the unique identifier.

| Condition                            | Operation |
| ------------------------------------ | --------- |
| Deal ID does not exist               | Insert    |
| Deal ID exists and data changed      | Update    |
| Deal ID exists and data is unchanged | Skip      |

Before comparing records, numeric and date values are normalized to avoid unnecessary updates caused by different display formats.

## 9. Google Sheets Dashboard

The application maintains two worksheets:

### Deal

Stores synchronized CRM Opportunity data:

- Deal ID
- Deal Name
- Amount
- Pipeline
- Deal Stage
- Owner
- Create Date
- Close Date
- Last Modified
- Associated Contact

### Summary

Displays:

- Total Deals
- Total Amount
- Won Deals
- Lost Deals
- Conversion Rate
- Deal count by Stage

## 10. Logging

Execution logs are stored in:

```text
logs/sync.log
```

The log records:

- Synchronization start and end time.
- Odoo and Google Sheets connection status.
- Number of retrieved Deals.
- Inserted, Updated, and Skipped statistics.
- Error details and traceback when synchronization fails.

## 11. Example Output

```text
========== ODOO TO GOOGLE SHEETS SYNC ==========

Kết nối Odoo thành công! UID: 2
Tổng Deal lấy từ Odoo: 17
Data Mapping: COMPLETED

Kết nối Google Sheets thành công

========== SYNC SUMMARY ==========

Total:    17
Inserted: 0
Updated:  0
Skipped:  17

SYNC COMPLETED!
```

## 12. Future Improvements

- Implement pagination for large CRM datasets.
- Implement incremental synchronization using the last modification timestamp.
- Add scheduled synchronization.
- Improve error handling and retry mechanisms.
- Add more detailed synchronization reports.

## 13. Author

Developed as a Python integration project connecting Odoo CRM and Google Sheets.
