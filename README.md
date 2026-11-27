# CRM Contact Directory & Interaction Timeline (Project 05)

## Project Objective
A Python & SQLite web application built with Streamlit to manage customer contact records, validate inputs using Regex, prevent duplicate records, and track customer interactions (Calls, Emails, Meetings, Notes) in chronological order.

## Features
- **Dashboard:** Real-time metrics for total contacts, companies, and interactions.
- **Contact Management:** Add, update, and view customer profiles with SQLite persistence.
- **Validation & Deduplication:** Regex validation for emails/phones and unique email constraints.
- **Chronological Timeline:** View and export complete interaction history per contact.
- **Reports:** Export full directory and Missing Information Report in CSV format.

## Database Schema
- `companies` (`company_id` PK, `company_name` UNIQUE)
- `contacts` (`contact_id` PK, `full_name`, `email` UNIQUE, `phone`, `company_id` FK)
- `interactions` (`interaction_id` PK, `contact_id` FK, `interaction_type`, `interaction_date`, `summary`)

## Setup & Execution
1. Install dependencies: `pip install -r requirements.txt`
2. Run the app: `streamlit run app.py`
