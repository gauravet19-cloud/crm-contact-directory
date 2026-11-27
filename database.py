import sqlite3
import pandas as pd

class CRMDatabase:
    def __init__(self, db_name="crm_system.db"):
        self.db_name = db_name
        self.create_tables()
        self.seed_synthetic_data()

    def get_connection(self):
        conn = sqlite3.connect(self.db_name, check_same_thread=False)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def create_tables(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS companies (
                    company_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    company_name TEXT UNIQUE NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS contacts (
                    contact_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    phone TEXT,
                    company_id INTEGER,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (company_id) REFERENCES companies(company_id)
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS interactions (
                    interaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    contact_id INTEGER NOT NULL,
                    interaction_type TEXT NOT NULL,
                    interaction_date TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    FOREIGN KEY (contact_id) REFERENCES contacts(contact_id) ON DELETE CASCADE
                )
            """)
            conn.commit()

    def get_or_create_company(self, company_name: str):
        if not company_name or company_name.strip() == "":
            return None
        clean_name = company_name.strip()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT company_id FROM companies WHERE LOWER(company_name) = LOWER(?)", (clean_name,))
            row = cursor.fetchone()
            if row:
                return row[0]
            cursor.execute("INSERT INTO companies (company_name) VALUES (?)", (clean_name,))
            conn.commit()
            return cursor.lastrowid

    def add_contact(self, full_name: str, email: str, phone: str, company_name: str):
        try:
            company_id = self.get_or_create_company(company_name)
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO contacts (full_name, email, phone, company_id)
                    VALUES (?, ?, ?, ?)
                """, (full_name.strip(), email.strip().lower(), phone.strip() if phone else "", company_id))
                conn.commit()
            return True, "Contact successfully added!"
        except sqlite3.IntegrityError:
            return False, "Error: A contact with this email already exists (Duplicate Entry)."
        except Exception as e:
            return False, f"Database Error: {str(e)}"

    def update_contact(self, contact_id: int, full_name: str, email: str, phone: str, company_name: str):
        try:
            company_id = self.get_or_create_company(company_name)
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE contacts
                    SET full_name = ?, email = ?, phone = ?, company_id = ?
                    WHERE contact_id = ?
                """, (full_name.strip(), email.strip().lower(), phone.strip() if phone else "", company_id, contact_id))
                conn.commit()
            return True, "Contact updated successfully!"
        except sqlite3.IntegrityError:
            return False, "Error: Another contact already uses this email."
        except Exception as e:
            return False, f"Update Error: {str(e)}"

    def get_all_contacts(self, search_query: str = ""):
        query = """
            SELECT c.contact_id AS ID, c.full_name AS Name, c.email AS Email,
                   c.phone AS Phone, COALESCE(comp.company_name, '') AS Company,
                   c.created_at AS Created_At
            FROM contacts c
            LEFT JOIN companies comp ON c.company_id = comp.company_id
        """
        params = ()
        if search_query and search_query.strip():
            query += " WHERE LOWER(c.full_name) LIKE ? OR LOWER(comp.company_name) LIKE ? OR LOWER(c.email) LIKE ?"
            like_term = f"%{search_query.strip().lower()}%"
            params = (like_term, like_term, like_term)
        query += " ORDER BY c.contact_id DESC"
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn, params=params)

    def add_interaction(self, contact_id: int, interaction_type: str, interaction_date: str, summary: str):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO interactions (contact_id, interaction_type, interaction_date, summary)
                    VALUES (?, ?, ?, ?)
                """, (contact_id, interaction_type, interaction_date, summary.strip()))
                conn.commit()
            return True, "Interaction recorded!"
        except Exception as e:
            return False, f"Error recording interaction: {str(e)}"

    def get_contact_timeline(self, contact_id: int):
        query = """
            SELECT interaction_id AS ID, interaction_type AS Type,
                   interaction_date AS Date, summary AS Summary
            FROM interactions
            WHERE contact_id = ?
            ORDER BY interaction_date ASC, interaction_id ASC
        """
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn, params=(contact_id,))

    def get_missing_info_report(self):
        query = """
            SELECT c.contact_id AS ID, c.full_name AS Name, c.email AS Email,
                   c.phone AS Phone, COALESCE(comp.company_name, '') AS Company
            FROM contacts c
            LEFT JOIN companies comp ON c.company_id = comp.company_id
            WHERE c.phone IS NULL OR TRIM(c.phone) = '' OR c.company_id IS NULL
        """
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn)

    def get_dashboard_stats(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            total_contacts = cursor.execute("SELECT COUNT(*) FROM contacts").fetchone()[0]
            total_companies = cursor.execute("SELECT COUNT(*) FROM companies").fetchone()[0]
            total_interactions = cursor.execute("SELECT COUNT(*) FROM interactions").fetchone()[0]
            type_df = pd.read_sql_query("""
                SELECT interaction_type AS Type, COUNT(*) AS Count
                FROM interactions GROUP BY interaction_type
            """, conn)
        return int(total_contacts), int(total_companies), int(total_interactions), type_df

    def seed_synthetic_data(self):
        with self.get_connection() as conn:
            count = conn.execute("SELECT COUNT(*) FROM contacts").fetchone()[0]
            if count > 0:
                return

        samples = [
            ("Vishaka Sharma", "vishaka.sharma@example.com", "+91-9876543210", "CareerLab Solutions"),
            ("Surya Verma", "surya.verma@example.org", "+91-9123456780", "CloudBus Corp"),
            ("Himanshu Das", "himanshu.das@example.net", "", "FinEdge Analytics"),
            ("Parmanand Kapoor", "parmanand.kapoor@example.com", "+91-9988776655", ""),
            ("Utkarsh Singh", "utkarsh.singh@example.com", "+91-94584585434", "")
        ]
        for name, email, phone, comp in samples:
            self.add_contact(name, email, phone, comp)

        self.add_interaction(1, "Email", "2026-11-10", "Sent initial product brochure and pricing details.")
        self.add_interaction(1, "Call", "2026-11-14", "Discussed enterprise license requirements over a 15-min call.")
        self.add_interaction(1, "Meeting", "2026-11-20", "Conducted live product demo with Aarav's technical team.")
        self.add_interaction(2, "Note", "2026-11-18", "Client requested follow-up next week regarding API integration.")
