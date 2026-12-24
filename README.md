# Odoo Webhook - Google Sheets Integration

## 1. Overview

**Odoo Webhook - Google Sheets Integration** is an automation project that synchronizes Opportunity data from Odoo CRM to Google Sheets using Webhooks.

Whenever an Opportunity is created or updated in Odoo, an Automation Rule sends an HTTP POST request to a FastAPI application.

The FastAPI application receives and validates the Webhook, retrieves the complete Opportunity information from Odoo through XML-RPC, transforms the data, and synchronizes it with Google Sheets.

The project aims to:

- Automatically synchronize Odoo CRM Opportunities with Google Sheets.
- Reduce manual data export and import operations.
- Update existing records instead of creating duplicate rows.
- Organize the source code into reusable and maintainable components.

## 2. Technologies

| Technology | Purpose |
|---|---|
| Python 3.12 | Main programming language |
| FastAPI | Webhook API development |
| Uvicorn | ASGI application server |
| XML-RPC | Communication with Odoo |
| gspread | Google Sheets integration |
| Google Service Account | Google Sheets authentication |
| python-dotenv | Environment variable management |
| Cloudflare Tunnel | Expose the local API through HTTPS |

## 3. System Architecture

```text
Odoo CRM
   |
   | Opportunity Created / Updated
   v
Odoo Automation Rule
   |
   | HTTP POST Webhook
   v
Cloudflare Tunnel
   |
   v
FastAPI Application
   |
   | Validate Webhook Secret
   | Extract Opportunity ID
   v
Odoo XML-RPC Client
   |
   | Fetch Complete Opportunity Data
   v
Deal Mapper
   |
   | Transform Data
   v
Google Sheets Client
   |
   | Upsert by Deal ID
   v
Google Sheets
```

### Workflow

1. A user creates or updates an Opportunity in Odoo CRM.
2. The Odoo Automation Rule is triggered.
3. Odoo sends an HTTP POST Webhook to the FastAPI application.
4. Cloudflare Tunnel forwards the request to the local FastAPI server.
5. FastAPI validates the Webhook Secret and extracts the Opportunity ID.
6. The Odoo XML-RPC Client retrieves the complete Opportunity information.
7. The Deal Mapper transforms Odoo data into the Google Sheets format.
8. The Google Sheets Client searches for the corresponding Deal ID:
   - If the Deal ID exists, the existing row is updated.
   - If the Deal ID does not exist, a new row is appended.
9. FastAPI returns the synchronization result.

## 4. Project Structure

```text
odoo-webhook-google-sheets/
│
├── config/
│   └── service-account.json
│
├── data/
│
├── logs/
│
├── postman/
│
├── tests/
│
├── src/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── clients/
│   │   ├── __init__.py
│   │   ├── odoo_client.py
│   │   └── google_sheets_client.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   └── deal_service.py
│   │
│   └── utils/
│       ├── __init__.py
│       └── deal_mapper.py
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

### Main Components

| File | Responsibility |
|---|---|
| `main.py` | Initializes FastAPI and handles incoming Webhooks |
| `odoo_client.py` | Connects to Odoo and retrieves Opportunity records through XML-RPC |
| `google_sheets_client.py` | Connects to Google Sheets and performs data updates |
| `deal_service.py` | Coordinates the Deal synchronization process |
| `deal_mapper.py` | Maps Odoo Opportunity fields to Google Sheets columns |

## 5. Prerequisites

Before running the project, make sure you have:

- Python 3.12 or later.
- Access to an Odoo instance with CRM permissions.
- An Odoo database and user credentials.
- A Google Cloud project with Google Sheets API enabled.
- A Google Service Account.
- A Google Spreadsheet.
- Cloudflare Tunnel installed.

## 6. Installation and Configuration

### Step 1: Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd odoo-webhook-google-sheets
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root directory:

```env
# Odoo
ODOO_URL=http://localhost:8070
ODOO_DB=your_database
ODOO_USERNAME=your_username
ODOO_PASSWORD=your_password

# Google Sheets
GOOGLE_CREDENTIALS_FILE=config/service-account.json
GOOGLE_SHEET_ID=your_spreadsheet_id
GOOGLE_WORKSHEET_NAME=Deal

# Webhook
WEBHOOK_SECRET=your_webhook_secret

# Application
APP_HOST=127.0.0.1
APP_PORT=8000
```

Replace the example values with your actual configuration.

**Important:** Never commit your `.env` file or credentials to GitHub.

### Step 5: Configure Google Sheets

1. Open Google Cloud Console.
2. Create or select a Google Cloud project.
3. Enable the Google Sheets API and any other required APIs.
4. Create a Google Service Account.
5. Generate and download its JSON credentials file.
6. Place the file inside:

```text
config/service-account.json
```

7. Open your Google Spreadsheet.
8. Share the spreadsheet with the Service Account email address.
9. Grant the Service Account Editor permission.
10. Copy the Spreadsheet ID from the spreadsheet URL.
11. Set the Spreadsheet ID in `.env`.
12. Make sure the target worksheet is named `Deal`.

## 7. Odoo Configuration

This section explains how to configure Odoo CRM to automatically send Opportunity data to the FastAPI Webhook endpoint.

### Step 1: Open Odoo CRM

1. Log in to your Odoo instance.
2. Open the CRM application.
3. Make sure you have permission to access CRM Opportunities and Automation Rules.

### Step 2: Enable Developer Mode

Developer Mode is required to access technical configuration features.

1. Open **Settings**.
2. Navigate to the Developer Tools section, if available.
3. Click **Activate Developer Mode**.

Alternatively, append the following parameter to your Odoo URL:

```text
?debug=1
```

For example:

```text
http://localhost:8070/web?debug=1
```

### Step 3: Open Automation Rules

1. Navigate to **Settings**.
2. Find the **Technical** section.
3. Open **Automation Rules** under the Automation menu.

Depending on the Odoo version, the menu location or label may differ.

### Step 4: Create a New Automation Rule

Click **New** and configure the rule as follows:

| Field | Configuration |
|---|---|
| Name | Sync Opportunity to Google Sheets |
| Model | Lead/Opportunity (`crm.lead`) |
| Trigger | On save |
| Apply On | Type is Opportunity |

The Apply On condition ensures that the automation only processes Opportunity records.

### Step 5: Configure the Trigger

Select:

```text
Trigger: On save
```

This allows the automation to execute when an applicable record is saved.

If the Odoo version provides a **When updating** field selector, configure the relevant fields that should trigger synchronization. Otherwise, keep the default trigger configuration.

### Step 6: Add an Automation Action

Under **Actions To Do**:

1. Click **Add an action**.
2. Select **Send Webhook Notification**.
3. Enter the Webhook URL.

Use the following URL format:

```text
https://<cloudflare-tunnel-url>/odoo/webhook/<WEBHOOK_SECRET>
```

Example:

```text
https://<random-name>.trycloudflare.com/odoo/webhook/<WEBHOOK_SECRET>
```

Replace the placeholders with your actual Cloudflare URL and Webhook Secret.

### Step 7: Configure Webhook Fields

If the Odoo version provides field selection for the Webhook payload, include the Opportunity ID.

The most important field is:

```json
{
    "id": 13
}
```

The FastAPI application uses this ID to retrieve the complete Opportunity record from Odoo.

Other fields may also be included in the payload, but the application retrieves the full record through XML-RPC.

### Step 8: Verify the Sample Payload

Odoo provides a Sample Payload that can be used to inspect the generated Webhook structure.

An example payload:

```json
{
    "_action": "Send Webhook Notification",
    "_id": 13,
    "_model": "crm.lead",
    "contact_name": "Will McEncroe",
    "expected_revenue": 55577777.0,
    "id": 13,
    "stage_id": 1,
    "type": "opportunity"
}
```

Verify that:

- The model is `crm.lead`.
- The record type is `opportunity`.
- The payload contains the `id` field.

### Step 9: Save and Activate the Rule

1. Save the Automation Rule.
2. Make sure the rule is active and not archived.
3. Confirm that the Webhook action has been saved.

The Odoo configuration is now ready to send Opportunity updates to the integration service.

## 8. Running the Application

### Step 1: Start FastAPI

Open a terminal in the project directory and activate the virtual environment.

Run:

```bash
python -m uvicorn src.main:app --host 127.0.0.1 --port 8000 --reload
```

Available endpoints:

| Endpoint | Description |
|---|---|
| `GET /` | API root |
| `GET /health` | Health check |
| `POST /odoo/webhook/{secret}` | Receive Odoo Webhook |

Open Swagger UI:

```text
http://127.0.0.1:8000/docs
```

### Step 2: Start Cloudflare Tunnel

Open another terminal and run:

```bash
cloudflared tunnel --url http://127.0.0.1:8000 --protocol http2
```

Cloudflare generates a public HTTPS URL:

```text
https://<random-name>.trycloudflare.com
```

Check whether the tunnel is accessible:

```text
https://<random-name>.trycloudflare.com/health
```

If the URL returns the API health response, the public endpoint is reachable.

**Important:**

- Keep both FastAPI and Cloudflare Tunnel terminals running.
- Quick Tunnel URLs may change after restarting the tunnel.
- If the URL changes, update the Webhook URL in the Odoo Automation Rule.

## 9. Data Mapping

The application maps Odoo Opportunity fields to Google Sheets columns.

| Google Sheets Column | Odoo Field |
|---|---|
| Deal ID | `id` |
| Deal Name | `name` |
| Amount | `expected_revenue` |
| Pipeline | `team_id` |
| Deal Stage | `stage_id` |
| Owner | `user_id` |
| Create Date | `create_date` |
| Close Date | `date_deadline` |
| Last Modified | `write_date` |
| Associated Contact | `partner_id` |

The `Deal ID` is used as the unique identifier for synchronization.

## 10. Testing

The project has been tested at both component and integration levels.

### Component Testing

- Odoo XML-RPC connection and authentication.
- Retrieving Opportunity records.
- Retrieving an Opportunity by ID.
- Deal data mapping.
- Google Sheets authentication and connection.
- Updating an existing row using Deal ID.
- Deal Service synchronization.

### API Testing

The Webhook endpoint was tested using FastAPI Swagger UI.

Example request:

```http
POST /odoo/webhook/{secret}
```

Example payload:

```json
{
    "id": 13,
    "type": "opportunity"
}
```

### End-to-End Integration Testing

The complete workflow was tested using a real Odoo Automation Rule.

Test procedure:

1. Start FastAPI.
2. Start Cloudflare Tunnel.
3. Confirm that the public `/health` endpoint is accessible.
4. Open Odoo CRM.
5. Select an existing Opportunity.
6. Change one of its fields.
7. Save the record.
8. Check the FastAPI terminal.
9. Verify that the corresponding row is updated in Google Sheets.

### Successful Integration Result

The following result confirms that the Webhook was received and the Opportunity was successfully synchronized.

```text
========== ODOO WEBHOOK RECEIVED ==========

========== START DEAL SYNC ==========
Deal ID: 13

Kết nối Odoo thành công! UID: 2
Lấy Deal thành công: Quote for 12 Tables

Deal mapping completed.

Kết nối Google Sheets thành công.
Google Sheets headers đã tồn tại.
Đã cập nhật Deal ID: 13

========== DEAL SYNC COMPLETED ==========
```

HTTP response:

```text
POST /odoo/webhook/... HTTP/1.1
200 OK
```

Example API response:

```json
{
    "status": "success",
    "deal_id": 13,
    "deal_name": "Quote for 12 Tables",
    "google_sheets_action": "UPDATED",
    "message": "Deal synchronized successfully"
}
```

## 11. Security

The project follows several basic security practices:

- Store credentials in environment variables.
- Validate incoming Webhook requests using a secret.
- Use a Google Service Account for Google Sheets access.
- Keep the Service Account JSON file private.
- Exclude sensitive files from version control.
- Avoid exposing Odoo credentials or Webhook secrets in logs or public repositories.

## 12. Future Improvements

Potential improvements include:

- Implementing bidirectional synchronization.
- Adding retry mechanisms for failed synchronization.
- Improving error handling and monitoring.
- Maintaining synchronization history.
- Deploying FastAPI to a VPS or cloud server.
- Introducing a message queue for handling multiple Webhook requests.

## 13. Author

**Project:** Odoo Webhook - Google Sheets Integration

**Purpose:** Automate Opportunity synchronization between Odoo CRM and Google Sheets.

**Technologies:** Python, FastAPI, Odoo XML-RPC, Google Sheets API, Cloudflare Tunnel.
