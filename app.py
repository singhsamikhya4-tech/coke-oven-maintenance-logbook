import os
import sqlite3
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import streamlit as st

APP_TITLE = "Coke Oven Department | Daily Maintenance Logbook"
DB_PATH = Path(os.getenv("MAINTENANCE_DB_PATH", "maintenance_logbook.db"))
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

st.set_page_config(page_title="Coke Oven Maintenance Logbook", page_icon="🛠️", layout="wide")

# ----------------------------- Database ---------------------------------------
def get_connection():
    """Connect to hosted PostgreSQL when DATABASE_URL is set; otherwise local SQLite."""
    if DATABASE_URL:
        import psycopg2
        return psycopg2.connect(DATABASE_URL, connect_timeout=10)
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn

def initialize_db():
    if DATABASE_URL:
        with get_connection() as conn:
            conn.cursor().execute("""
                CREATE TABLE IF NOT EXISTS maintenance_records (
                    id BIGSERIAL PRIMARY KEY,
                    work_date TEXT NOT NULL,
                    area TEXT NOT NULL,
                    machine_name TEXT NOT NULL,
                    equipment_id TEXT,
                    maintenance_type TEXT,
                    problem_observed TEXT,
                    work_done TEXT NOT NULL,
                    spare_parts_used TEXT,
                    status TEXT NOT NULL DEFAULT 'Completed',
                    technician_name TEXT,
                    remarks TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            cur = conn.cursor()
            cur.execute("CREATE INDEX IF NOT EXISTS idx_work_date ON maintenance_records(work_date)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_machine_name ON maintenance_records(machine_name)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_area ON maintenance_records(area)")
        return

    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS maintenance_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                work_date TEXT NOT NULL,
                area TEXT NOT NULL,
                machine_name TEXT NOT NULL,
                equipment_id TEXT,
                maintenance_type TEXT,
                problem_observed TEXT,
                work_done TEXT NOT NULL,
                spare_parts_used TEXT,
                status TEXT NOT NULL DEFAULT 'Completed',
                technician_name TEXT,
                remarks TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_work_date ON maintenance_records(work_date)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_machine_name ON maintenance_records(machine_name)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_area ON maintenance_records(area)")

def read_records():
    with get_connection() as conn:
        return pd.read_sql_query("SELECT * FROM maintenance_records ORDER BY work_date DESC, id DESC", conn)

def insert_record(data):
    now = datetime.now().isoformat(timespec="seconds")
    with get_connection() as conn:
        sql = """
            INSERT INTO maintenance_records
            (work_date, area, machine_name, equipment_id, maintenance_type,
             problem_observed, work_done, spare_parts_used, status, technician_name,
             remarks, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        if DATABASE_URL:
            sql = sql.replace("?", "%s")
            conn.cursor().execute(sql, (
                data["work_date"], data["area"], data["machine_name"], data["equipment_id"],
            data["maintenance_type"], data["problem_observed"], data["work_done"],
            data["spare_parts_used"], data["status"], data["technician_name"],
            data["remarks"], now, now
            ))
        else:
            conn.execute(sql, (
                data["work_date"], data["area"], data["machine_name"], data["equipment_id"],
                data["maintenance_type"], data["problem_observed"], data["work_done"],
                data["spare_parts_used"], data["status"], data["technician_name"],
                data["remarks"], now, now
            ))

def update_record(record_id, data):
    now = datetime.now().isoformat(timespec="seconds")
    with get_connection() as conn:
        sql = """
            UPDATE maintenance_records SET
            work_date=?, area=?, machine_name=?, equipment_id=?, maintenance_type=?,
            problem_observed=?, work_done=?, spare_parts_used=?, status=?,
            technician_name=?, remarks=?, updated_at=?
            WHERE id=?
        """
        if DATABASE_URL:
            sql = sql.replace("?", "%s")
            conn.cursor().execute(sql, (
                data["work_date"], data["area"], data["machine_name"], data["equipment_id"],
            data["maintenance_type"], data["problem_observed"], data["work_done"],
            data["spare_parts_used"], data["status"], data["technician_name"],
            data["remarks"], now, record_id
            ))
        else:
            conn.execute(sql, (
                data["work_date"], data["area"], data["machine_name"], data["equipment_id"],
                data["maintenance_type"], data["problem_observed"], data["work_done"],
                data["spare_parts_used"], data["status"], data["technician_name"],
                data["remarks"], now, record_id
            ))

initialize_db()

# ----------------------------- UI ---------------------------------------------
st.title("🛠️ Coke Oven Department")
st.subheader("Daily Maintenance Logbook")
st.caption("Record maintenance activities and retrieve them date-wise, machine-wise, or area-wise.")

page_options = ["🏠 Home", "✍️ Entry", "🔎 View Records"]
if "navigation" not in st.session_state:
    st.session_state["navigation"] = "🏠 Home"
page = st.radio("Choose an option", page_options, horizontal=True, key="navigation")

if page == "🏠 Home":
    today = date.today().strftime("%d-%m-%Y")
    records = read_records()
    today_count = int((records["work_date"] == date.today().isoformat()).sum()) if not records.empty else 0
    total_count = len(records)
    completed_count = int((records["status"] == "Completed").sum()) if not records.empty else 0
    pending_count = int((records["status"] == "Pending").sum()) if not records.empty else 0

    st.markdown(f"### Today: {today}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Today's Entries", today_count)
    c2.metric("Total Records", total_count)
    c3.metric("Completed", completed_count)
    c4.metric("Pending", pending_count)

    left, right = st.columns(2)
    with left:
        st.info("### ✍️ ENTRY\nAdd a new daily maintenance record using the form.")
        if st.button("Open Entry Form", use_container_width=True):
            st.session_state["navigate_entry"] = True
            st.rerun()
    with right:
        st.info("### 🔎 VIEW RECORDS\nFind maintenance work by date, machine, area, or keyword.")
        if st.button("Open Records", use_container_width=True):
            st.session_state["navigate_view"] = True
            st.rerun()

    if st.session_state.pop("navigate_entry", False):
        st.session_state["page_override"] = "✍️ Entry"
    if st.session_state.pop("navigate_view", False):
        st.session_state["page_override"] = "🔎 View Records"

elif page == "✍️ Entry":
    st.markdown("## Add Maintenance Entry")
    with st.form("maintenance_entry_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        work_date = col1.date_input("Date *", value=date.today())
        area = col2.text_input("Area / Section *", placeholder="e.g., Battery No. 1, Coke Oven Machinery")

        col3, col4 = st.columns(2)
        machine_name = col3.text_input("Machine Name *", placeholder="e.g., Guide Car, Pusher Car, Gas Transfer Car")
        equipment_id = col4.text_input("Equipment ID", placeholder="e.g., GC-01")

        col5, col6 = st.columns(2)
        maintenance_type = col5.selectbox("Maintenance Type", ["Breakdown", "Preventive", "Routine", "Inspection", "Modification", "Other"])
        status = col6.selectbox("Status *", ["Completed", "Pending", "In Progress"])

        problem_observed = st.text_area("Problem Observed / Work Requirement", placeholder="Describe the fault or maintenance requirement.")
        work_done = st.text_area("Maintenance Work Done *", placeholder="Describe the work performed, checks, and outcome.", height=150)
        col7, col8 = st.columns(2)
        spare_parts_used = col7.text_input("Spare Parts Used", placeholder="Part name / quantity, if applicable")
        technician_name = col8.text_input("Technician / Team", placeholder="Name or team, if applicable")
        remarks = st.text_area("Remarks", placeholder="Additional notes")

        submitted = st.form_submit_button("💾 SAVE ENTRY", type="primary", use_container_width=True)
        if submitted:
            if not area.strip() or not machine_name.strip() or not work_done.strip():
                st.error("Please fill in the required fields marked with *: Area, Machine Name, and Maintenance Work Done.")
            else:
                insert_record({
                    "work_date": work_date.isoformat(),
                    "area": area.strip(),
                    "machine_name": machine_name.strip(),
                    "equipment_id": equipment_id.strip(),
                    "maintenance_type": maintenance_type,
                    "problem_observed": problem_observed.strip(),
                    "work_done": work_done.strip(),
                    "spare_parts_used": spare_parts_used.strip(),
                    "status": status,
                    "technician_name": technician_name.strip(),
                    "remarks": remarks.strip(),
                })
                st.success("Maintenance entry saved successfully.")
                st.rerun()

elif page == "🔎 View Records":
    st.markdown("## Maintenance Records")
    records = read_records()

    if records.empty:
        st.info("No maintenance records have been entered yet.")
    else:
        mode = st.radio("View mode", ["Date-wise", "Machine-wise", "Area-wise", "All records"], horizontal=True)
        f1, f2, f3 = st.columns(3)

        filtered = records.copy()
        if mode == "Date-wise":
            chosen_date = f1.date_input("Select date", value=date.today(), key="filter_date")
            filtered = filtered[filtered["work_date"] == chosen_date.isoformat()]
        elif mode == "Machine-wise":
            machine_filter = f1.text_input("Machine name contains", placeholder="Type machine name")
            if machine_filter.strip():
                filtered = filtered[filtered["machine_name"].str.contains(machine_filter.strip(), case=False, na=False)]
        elif mode == "Area-wise":
            area_filter = f1.text_input("Area contains", placeholder="Type area / section")
            if area_filter.strip():
                filtered = filtered[filtered["area"].str.contains(area_filter.strip(), case=False, na=False)]

        status_filter = f2.selectbox("Status filter", ["All", "Completed", "Pending", "In Progress"])
        if status_filter != "All":
            filtered = filtered[filtered["status"] == status_filter]

        keyword = f3.text_input("Search in work / problem / remarks", placeholder="Enter keyword")
        if keyword.strip():
            mask = (
                filtered["work_done"].str.contains(keyword.strip(), case=False, na=False)
                | filtered["problem_observed"].str.contains(keyword.strip(), case=False, na=False)
                | filtered["remarks"].str.contains(keyword.strip(), case=False, na=False)
                | filtered["spare_parts_used"].str.contains(keyword.strip(), case=False, na=False)
            )
            filtered = filtered[mask]

        st.caption(f"Showing {len(filtered)} record(s).")
        display_columns = [
            "id", "work_date", "area", "machine_name", "equipment_id",
            "maintenance_type", "problem_observed", "work_done",
            "spare_parts_used", "status", "technician_name", "remarks"
        ]
        st.dataframe(
            filtered[display_columns].rename(columns={
                "id": "Record ID", "work_date": "Date", "area": "Area",
                "machine_name": "Machine", "equipment_id": "Equipment ID",
                "maintenance_type": "Maintenance Type", "problem_observed": "Problem Observed",
                "work_done": "Maintenance Work Done", "spare_parts_used": "Spare Parts Used",
                "status": "Status", "technician_name": "Technician / Team", "remarks": "Remarks"
            }),
            use_container_width=True,
            hide_index=True
        )

        csv_data = filtered[display_columns].to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "⬇️ Export filtered records to CSV (opens in Excel)",
            data=csv_data,
            file_name=f"coke_oven_maintenance_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.markdown("---")
        st.markdown("### Correct an existing record")
        st.caption("Select a Record ID to edit its details. Records are not deleted from this page.")
        record_ids = filtered["id"].astype(int).tolist()
        if record_ids:
            selected_id = st.selectbox("Record ID", record_ids, key="edit_record_id")
            row = records[records["id"] == selected_id].iloc[0]

            with st.form("edit_record_form"):
                e1, e2 = st.columns(2)
                edit_date = e1.date_input("Date", value=date.fromisoformat(row["work_date"]), key="edit_date")
                edit_area = e2.text_input("Area / Section", value=str(row["area"]), key="edit_area")
                e3, e4 = st.columns(2)
                edit_machine = e3.text_input("Machine Name", value=str(row["machine_name"]), key="edit_machine")
                edit_equipment = e4.text_input("Equipment ID", value=str(row["equipment_id"] or ""), key="edit_equipment")
                e5, e6 = st.columns(2)
                type_options = ["Breakdown", "Preventive", "Routine", "Inspection", "Modification", "Other"]
                existing_type = row["maintenance_type"] if row["maintenance_type"] in type_options else "Other"
                edit_type = e5.selectbox("Maintenance Type", type_options, index=type_options.index(existing_type), key="edit_type")
                status_options = ["Completed", "Pending", "In Progress"]
                existing_status = row["status"] if row["status"] in status_options else "Completed"
                edit_status = e6.selectbox("Status", status_options, index=status_options.index(existing_status), key="edit_status")
                edit_problem = st.text_area("Problem Observed", value=str(row["problem_observed"] or ""), key="edit_problem")
                edit_work = st.text_area("Maintenance Work Done", value=str(row["work_done"]), height=130, key="edit_work")
                e7, e8 = st.columns(2)
                edit_spares = e7.text_input("Spare Parts Used", value=str(row["spare_parts_used"] or ""), key="edit_spares")
                edit_tech = e8.text_input("Technician / Team", value=str(row["technician_name"] or ""), key="edit_tech")
                edit_remarks = st.text_area("Remarks", value=str(row["remarks"] or ""), key="edit_remarks")
                save_edit = st.form_submit_button("Update Record", type="primary", use_container_width=True)

                if save_edit:
                    if not edit_area.strip() or not edit_machine.strip() or not edit_work.strip():
                        st.error("Area, Machine Name, and Maintenance Work Done cannot be blank.")
                    else:
                        update_record(int(selected_id), {
                            "work_date": edit_date.isoformat(),
                            "area": edit_area.strip(),
                            "machine_name": edit_machine.strip(),
                            "equipment_id": edit_equipment.strip(),
                            "maintenance_type": edit_type,
                            "problem_observed": edit_problem.strip(),
                            "work_done": edit_work.strip(),
                            "spare_parts_used": edit_spares.strip(),
                            "status": edit_status,
                            "technician_name": edit_tech.strip(),
                            "remarks": edit_remarks.strip(),
                        })
                        st.success(f"Record #{selected_id} updated.")
                        st.rerun()

st.markdown("---")
st.caption("Department logbook • Hosted database: Supabase PostgreSQL when DATABASE_URL is configured.")
