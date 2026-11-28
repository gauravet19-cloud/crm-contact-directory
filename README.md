# CRM Contact Directory & Interaction Timeline (Project 05)

## Project Objective
A Python & SQLite web application built with **Streamlit** to manage customer contact records, validate inputs using Regular Expressions (Regex), prevent duplicate records, and track customer interactions (**Calls, Emails, Meetings, and Notes**) in chronological order.

---

## Live Application & Features
* **Live Dashboard:** Real-time metrics for total contacts, companies, and categorized interactions chart.
* **Contact Management:** Add, update, and view customer profiles with SQLite persistence.
* **Input Validation & Deduplication:** Regex validation for email/phone formats and unique email constraints.
* **Search & Filtering:** Dynamic search across customer name, company name, and email using SQL `LEFT JOIN`.
* **Chronological Timeline:** View and export complete interaction history per contact sorted from oldest to latest.
* **Reports & CSV Export:** Export full contact directory, individual timelines, and Missing Information Report in CSV format.

---

## Database Schema & ER Diagram

```mermaid
erDiagram
    COMPANIES ||--o{ CONTACTS : "employs"
    CONTACTS ||--o{ INTERACTIONS : "has"

    COMPANIES {
        INTEGER company_id PK
        TEXT company_name UK
    }

    CONTACTS {
        INTEGER contact_id PK
        TEXT full_name
        TEXT email UK
        TEXT phone
        INTEGER company_id FK
        TEXT created_at
    }

    INTERACTIONS {
        INTEGER interaction_id PK
        INTEGER contact_id FK
        TEXT interaction_type
        TEXT interaction_date
        TEXT summary
    }
```

### Table Relationships
1. **One-to-Many (`companies` → `contacts`):** A single company can be linked to multiple contacts via `company_id` (Foreign Key).
2. **One-to-Many (`contacts` → `interactions`):** Each contact can have multiple chronological interaction logs linked via `contact_id` (Foreign Key with `ON DELETE CASCADE`).

---

## Application Workflow

```mermaid
flowchart TD
    A[User Opens Web App] --> B{Select Menu Option}
    B --> C[Dashboard: View Stats & Chart]
    B --> D[Add / Edit Contact]
    D --> E{Regex & Duplicate Validation}
    E -- Invalid --> F[Show Validation Error Message]
    E -- Valid --> G[Save to SQLite Database]
    B --> H[Search Contact Directory]
    B --> I[Contact Profile & Timeline]
    I --> J[Log Call / Email / Meeting / Note]
    J --> G
    I --> K[View Chronological Timeline & Export CSV]
    B --> L[Reports: Full Directory & Missing Info CSV]
```

---

## Test Cases & Execution Results

| Test ID | Test Scenario | Input / Action | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-01** | Valid Contact Registration | Valid Name, Email, Phone, Company | Contact saved in SQLite database | Contact saved & visible in directory | **Pass** |
| **TC-02** | Missing Required Field | Submit form with empty Full Name | Validation error message displayed | `"Full Name is required"` shown | **Pass** |
| **TC-03** | Invalid Email Format | Enter `user@invalid` in email field | Regex validation blocks submission | `"Please enter a valid email address"` shown | **Pass** |
| **TC-04** | Invalid Phone Number | Enter `12345` in phone field | Regex validation blocks submission | `"Phone number must be 10–15 digits"` shown | **Pass** |
| **TC-05** | Duplicate Contact Entry | Enter already registered email | Database unique constraint blocks save | Duplicate email error shown | **Pass** |
| **TC-06** | Update Existing Contact | Edit phone/company of existing contact | Updated details saved in SQLite | Changes reflected immediately | **Pass** |
| **TC-07** | Add Multiple Interactions | Log Call, Email, Meeting for one contact | All interactions linked to Contact ID | All 3 records saved under profile | **Pass** |
| **TC-08** | Chronological Timeline Order | Add interactions with different dates | Sorted chronologically (oldest to latest) | Displayed in ascending date order | **Pass** |
| **TC-09** | Search Existing & Non-Existing | Search `"Aarav"` vs `"UnknownXYZ"` | Shows match / `"No matching record"` msg | Accurate filtering & message shown | **Pass** |
| **TC-10** | Persistence & CSV Export | Refresh browser (`F5`) & click Export CSV | Data persists & CSV downloads | Data persisted & valid CSV downloaded | **Pass** |

---

## Setup & Local Execution
1. Clone the repository:
   ```bash
   git clone <your-repo-url>
   cd crm-contact-directory
   ```
2. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the Streamlit web application:
   ```bash
   streamlit run app.py
   ```
