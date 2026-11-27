import streamlit as st
from datetime import date
from database import CRMDatabase
from validators import validate_email, validate_phone

st.set_page_config(
    page_title="CRM Contact Directory & Timeline",
    page_icon="📇",
    layout="wide"
)

db = CRMDatabase()

def init_db():
    return CRMDatabase()

db = init_db()

st.title("📇 CRM Contact Directory & Interaction Timeline")
st.caption("Project 05 | Customer Relationship Management System")

menu = st.sidebar.radio(
    "Navigation",
    [
        "📊 Dashboard",
        "👥 Contact Directory",
        "➕ Add / Edit Contact",
        "🕒 Contact Profile & Timeline",
        "📑 Reports & Export"
    ]
)

#1 DASHBOARD
if menu == "📊 Dashboard":
    st.subheader("System Overview")
    c_count, comp_count, i_count, type_df = db.get_dashboard_stats()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Contacts", c_count)
    col2.metric("Total Companies", comp_count)
    col3.metric("Total Interactions", i_count)

    st.divider()
    st.subheader("Interactions by Category")
    if not type_df.empty:
        st.bar_chart(type_df.set_index("Type"))
    else:
        st.info("No interactions recorded yet.")

#2 CONTACT DIRECTORY & SEARCH
elif menu == "👥 Contact Directory":
    st.subheader("Customer Contact Directory")
    search_term = st.text_input(
        "🔍 Search by Name, Company, or Email",
        placeholder="Type name, company, or email..."
    )
    df_contacts = db.get_all_contacts(search_term)

    if df_contacts.empty:
        st.warning("No matching contact records found.")
    else:
        st.dataframe(df_contacts, use_container_width=True, hide_index=True)

#3 ADD / EDIT CONTACT
elif menu == "➕ Add / Edit Contact":
    tab1, tab2 = st.tabs(["➕ Add New Contact", "✏️ Edit Existing Contact"])

    with tab1:
        st.subheader("Register New Customer")
        with st.form("add_contact_form", clear_on_submit=True):
            name = st.text_input("Full Name *")
            email = st.text_input("Email Address *")
            phone = st.text_input("Phone Number (e.g., +91-9876543210)")
            company = st.text_input("Company Name")
            submitted = st.form_submit_button("Save Contact")

            if submitted:
                if not name.strip():
                    st.error("Validation Error: Full Name is required.")
                elif not validate_email(email):
                    st.error("Validation Error: Please enter a valid email address (e.g., user@domain.com).")
                elif not validate_phone(phone):
                    st.error("Validation Error: Phone number must be 10–15 digits.")
                else:
                    success, msg = db.add_contact(name, email, phone, company)
                    if success:
                        st.success(msg)
                    else:
                        st.error(msg)

    with tab2:
        st.subheader("Update Contact Details")
        contacts_df = db.get_all_contacts()
        if contacts_df.empty:
            st.info("No contacts available to edit.")
        else:
            contact_map = {
                f"{row['ID']} - {row['Name']} ({row['Email']})": row
                for _, row in contacts_df.iterrows()
            }
            selected_label = st.selectbox("Select Contact to Update", list(contact_map.keys()))
            selected_row = contact_map[selected_label]

            with st.form("edit_contact_form"):
                u_name = st.text_input("Full Name *", value=str(selected_row["Name"]))
                u_email = st.text_input("Email Address *", value=str(selected_row["Email"]))
                u_phone = st.text_input("Phone Number", value=str(selected_row["Phone"] or ""))
                u_company = st.text_input("Company Name", value=str(selected_row["Company"] or ""))
                update_btn = st.form_submit_button("Update Contact")

                if update_btn:
                    if not u_name.strip():
                        st.error("Validation Error: Full Name cannot be empty.")
                    elif not validate_email(u_email):
                        st.error("Validation Error: Invalid email format.")
                    elif not validate_phone(u_phone):
                        st.error("Validation Error: Invalid phone number format.")
                    else:
                        success, msg = db.update_contact(
                            int(selected_row["ID"]), u_name, u_email, u_phone, u_company
                        )
                        if success:
                            st.success(msg)
                        else:
                            st.error(msg)

#4 CONTACT PROFILE & CHRONOLOGICAL TIMELINE
elif menu == "🕒 Contact Profile & Timeline":
    st.subheader("Individual Contact Profile & Interaction History")
    contacts_df = db.get_all_contacts()

    if contacts_df.empty:
        st.warning("No contacts found. Please add a contact first.")
    else:
        contact_options = {
            f"{row['ID']} - {row['Name']} ({row['Company'] if row['Company'] else 'No Company'})": row
            for _, row in contacts_df.iterrows()
        }
        selected_profile = st.selectbox("Choose a Customer", list(contact_options.keys()))
        profile = contact_options[selected_profile]
        cid = int(profile["ID"])

        # For Profile Card
        st.markdown(f"### 👤 {profile['Name']}")
        p1, p2, p3 = st.columns(3)
        p1.write(f"**Email:** {profile['Email']}")
        p2.write(f"**Phone:** {profile['Phone'] if profile['Phone'] else 'Not Provided'}")
        p3.write(f"**Company:** {profile['Company'] if profile['Company'] else 'Not Provided'}")

        st.divider()

        # To Add New Interaction
        with st.expander("➕ Log New Interaction", expanded=True):
            with st.form("add_interaction_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                i_type = c1.selectbox("Interaction Type", ["Call", "Email", "Meeting", "Note"])
                i_date = c2.date_input("Interaction Date", value=date.today())
                i_summary = st.text_area("Interaction Summary *")
                add_i_btn = st.form_submit_button("Add Interaction")

                if add_i_btn:
                    if not i_summary.strip():
                        st.error("Validation Error: Interaction summary cannot be empty.")
                    else:
                        ok, msg = db.add_interaction(cid, i_type, str(i_date), i_summary)
                        if ok:
                            st.success(msg)
                        else:
                            st.error(msg)

        # Chronological Timeline
        st.subheader("📅 Chronological Interaction Timeline (Oldest → Latest)")
        timeline_df = db.get_contact_timeline(cid)
        if timeline_df.empty:
            st.info("No interactions recorded for this contact yet.")
        else:
            icon_map = {"Call": "📞", "Email": "✉️", "Meeting": "🤝", "Note": "📝"}
            for _, item in timeline_df.iterrows():
                icon = icon_map.get(item["Type"], "📌")
                st.markdown(f"**{item['Date']}** | {icon} **{item['Type']}** — {item['Summary']}")

            csv_timeline = timeline_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="⬇️ Export This Contact's Interaction History (CSV)",
                data=csv_timeline,
                file_name=f"contact_{cid}_timeline.csv",
                mime="text/csv"
            )

#5 REPORTS & EXPORT
elif menu == "📑 Reports & Export":
    st.subheader("System Reports & CSV Downloads")

    st.markdown("#### 1. Complete Contact Directory Export")
    all_contacts = db.get_all_contacts()
    st.dataframe(all_contacts, use_container_width=True, hide_index=True)
    st.download_button(
        label="⬇️ Download Full Contact Directory (CSV)",
        data=all_contacts.to_csv(index=False).encode("utf-8"),
        file_name="complete_contact_directory.csv",
        mime="text/csv"
    )

    st.divider()
    st.markdown("#### 2. Missing Contact Information Report (Missing Phone or Company)")
    missing_df = db.get_missing_info_report()
    if missing_df.empty:
        st.success("All contacts have complete phone and company details!")
    else:
        st.dataframe(missing_df, use_container_width=True, hide_index=True)
        st.download_button(
            label="⬇️ Download Missing Info Report (CSV)",
            data=missing_df.to_csv(index=False).encode("utf-8"),
            file_name="missing_contact_info_report.csv",
            mime="text/csv"
        )
