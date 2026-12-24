# Odoo Integration Projects – Environment Setup

## 1. Introduction

Welcome to the Odoo Integration Projects repository!

This repository contains multiple tasks and projects related to integrating Odoo with external applications and services.

Before starting any task, please follow this guide to prepare your development environment and configure the required services.

This document covers the common setup. Each task branch contains its own implementation details and task-specific instructions.

## 2. Prerequisites

Please install the following tools before getting started.

| Tool               | Purpose                            | Download                                        |
| ------------------ | ---------------------------------- | ----------------------------------------------- |
| Git                | Version control                    | https://git-scm.com/                            |
| Python 3.12+       | Backend development                | https://www.python.org/downloads/               |
| Docker Desktop     | Run Odoo and PostgreSQL containers | https://www.docker.com/products/docker-desktop/ |
| Visual Studio Code | Code editor                        | https://code.visualstudio.com/                  |
| Google Chrome      | Access Odoo and Google services    | https://www.google.com/chrome/                  |
| Postman (Optional) | Test APIs                          | https://www.postman.com/downloads/              |

### Verify Installation

Open PowerShell or a terminal and run:

```powershell
git --version
python --version
pip --version
docker --version
docker compose version
```

Make sure Docker Desktop is running before using Docker commands.

## 3. Clone the Repository

Clone the repository:

```bash
git clone <YOUR_REPOSITORY_URL>
```

Navigate to the project directory:

```bash
cd odoo-google-sync
```

Check the available branches:

```bash
git branch -a
```

The `main` branch contains common setup instructions.

To start a specific task, switch to its corresponding branch:

```bash
git switch <task-branch-name>
```

For example:

```bash
git switch task-1
```

Replace the branch name with the actual task branch.

## 4. Prepare the Odoo Environment

The projects use Odoo as the main business management platform.

### 4.1. Start Docker Desktop

1. Install Docker Desktop.
2. Open Docker Desktop.
3. Wait until Docker Engine is running.
4. Verify the installation:

```powershell
docker ps
```

### 4.2. Run Odoo with PostgreSQL

Odoo requires PostgreSQL as its database.

If the repository provides a `docker-compose.yml` file, navigate to its directory and run:

```powershell
docker compose up -d
```

Check the running containers:

```powershell
docker ps
```

If you are setting up Odoo independently, use a compatible Odoo and PostgreSQL configuration.

### 4.3. Access Odoo

Open your browser and navigate to the configured Odoo address.

For the local development environment used in this project:

```text
http://localhost:8070
```

Create or select an Odoo database.

During database initialization, configure:

- Database name
- Administrator email
- Administrator password
- Language
- Country

Keep your database credentials available because the Python applications will need them.

### 4.4. Install Required Odoo Applications

After logging in, open the Apps menu and install the applications required by your task.

Common applications include:

| Application | Purpose                                 |
| ----------- | --------------------------------------- |
| Contacts    | Manage customer and contact information |
| CRM         | Manage Leads and Opportunities          |
| Sales       | Manage sales-related information        |

Not every task requires all applications. Check the task-specific README before installing additional modules.

### 4.5. Enable Developer Mode

Developer Mode provides access to technical settings and additional configuration options.

To enable it:

1. Open **Settings**.
2. Find the Developer Tools section.
3. Click **Activate Developer Mode**.

Alternatively, append `?debug=1` to your Odoo URL:

```text
http://localhost:8070/web?debug=1
```

Some tasks may require Developer Mode to configure technical features such as Automation Rules, custom fields, or model settings.

## 5. Prepare Google Cloud and Google Sheets

Some tasks require communication between Odoo and Google Sheets.

Follow these steps to prepare Google API access.

### 5.1. Create a Google Cloud Project

1. Open Google Cloud Console:

   https://console.cloud.google.com/

2. Sign in with your Google account.
3. Create a new Google Cloud project.
4. Select the newly created project.

### 5.2. Enable Required APIs

Open **APIs & Services → Library**.

Search for and enable:

- Google Sheets API
- Google Drive API

The Drive API is useful for spreadsheet discovery and access through tools such as gspread.

### 5.3. Create a Service Account

1. Open **IAM & Admin → Service Accounts**.
2. Click **Create Service Account**.
3. Enter a service account name.
4. Complete the creation process.
5. Open the newly created Service Account.
6. Navigate to the **Keys** tab.
7. Click **Add Key → Create New Key**.
8. Select JSON.
9. Download the credentials file.

Keep this JSON file private.

### 5.4. Share Google Spreadsheet

1. Open Google Sheets:

   https://sheets.google.com/

2. Create a spreadsheet.
3. Copy the Service Account email address from the JSON credentials or Google Cloud Console.
4. Click **Share** on the spreadsheet.
5. Add the Service Account email.
6. Grant **Editor** permission.

The Service Account must have access to the spreadsheet before Python can read or update it.

## 6. Prepare the Python Environment

Python is used for external applications that communicate with Odoo and other services.

### 6.1. Create a Virtual Environment

Inside the task project directory, run:

```powershell
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, you can temporarily allow scripts for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

### 6.2. Upgrade pip

```powershell
python -m pip install --upgrade pip
```

### 6.3. Install Dependencies

If the task branch contains a `requirements.txt` file:

```powershell
pip install -r requirements.txt
```

Each task may have different dependencies. Always check the task-specific README.

## 7. Configure Environment Variables

Applications should use environment variables to store connection settings and credentials.

Create a `.env` file in the task project's root directory.

Example configuration:

```env
# Odoo Configuration
ODOO_URL=http://localhost:8070
ODOO_DB=your_database_name
ODOO_USERNAME=your_odoo_username
ODOO_PASSWORD=your_odoo_password

# Google Sheets Configuration
GOOGLE_CREDENTIALS_FILE=config/service-account.json
GOOGLE_SHEET_ID=your_spreadsheet_id
GOOGLE_WORKSHEET_NAME=Sheet1
```

Replace the example values with your actual configuration.

**Important:**

- Do not upload `.env` to GitHub.
- Do not share passwords or API credentials.
- Do not commit Google Service Account JSON files.
- Each task may require additional environment variables.

## 8. Verify Your Environment

Before starting a task, check the following items.

### Odoo

- [ ] Docker Desktop is running.
- [ ] PostgreSQL container is running.
- [ ] Odoo container is running.
- [ ] Odoo web interface is accessible.
- [ ] Database has been created.
- [ ] Required Odoo applications are installed.
- [ ] Odoo login credentials are available.

### Google Cloud and Google Sheets

- [ ] Google Cloud project has been created.
- [ ] Google Sheets API is enabled.
- [ ] Google Drive API is enabled.
- [ ] Service Account has been created.
- [ ] Service Account JSON credentials are available.
- [ ] Google Spreadsheet has been shared with the Service Account.
- [ ] Service Account has Editor permission.

### Python Development

- [ ] Python is installed.
- [ ] Virtual environment is created.
- [ ] Virtual environment is activated.
- [ ] Dependencies are installed.
- [ ] Environment variables are configured.

### Git

- [ ] Repository has been cloned.
- [ ] Available task branches have been checked.
- [ ] The correct task branch has been selected.

## 9. Common Troubleshooting

### Docker container is not running

Check the containers:

```powershell
docker ps -a
```

Start the required services:

```powershell
docker compose up -d
```

### Cannot access Odoo

Check:

- Docker Desktop status.
- Odoo container status.
- PostgreSQL container status.
- Port configuration.
- Odoo container logs:

```powershell
docker compose logs odoo
```

The service name may differ depending on your Docker Compose configuration.

### Python module not found

Make sure the virtual environment is activated and install the required dependencies:

```powershell
pip install -r requirements.txt
```

### Google Sheets permission error

Check that:

- The JSON credentials file is correct.
- Google Sheets API is enabled.
- Google Drive API is enabled when required.
- The spreadsheet is shared with the Service Account email.
- The Service Account has Editor permission.

### Odoo authentication error

Verify:

- Odoo URL.
- Database name.
- Username.
- Password.
- User permissions.

## 10. Starting a Task

After completing the common setup:

1. Read the task description.
2. Switch to the corresponding task branch.
3. Read the task-specific README.
4. Review the project structure.
5. Configure any additional environment variables.
6. Install task-specific dependencies.
7. Follow the implementation and testing instructions.

Each task should be developed and tested independently according to its requirements.

## 11. Repository Guidelines

To keep the repository organized:

- Keep common setup documentation in the `main` branch.
- Keep task-specific implementation in separate branches.
- Follow the existing project structure.
- Use environment variables for sensitive configuration.
- Do not commit virtual environments, credentials, or local configuration files.
- Test the implementation before submitting changes.
- Update task-specific documentation when implementation details change.

## 12. Useful Resources

- Odoo Documentation: https://www.odoo.com/documentation/
- Python Documentation: https://docs.python.org/3/
- FastAPI Documentation: https://fastapi.tiangolo.com/
- Google Sheets API: https://developers.google.com/sheets/api
- gspread Documentation: https://docs.gspread.org/
- Docker Documentation: https://docs.docker.com/
- Git Documentation: https://git-scm.com/doc

---

**Note:** This README describes the common development environment. Refer to the README in each task branch for specific implementation instructions, dependencies, configurations, and testing procedures.
