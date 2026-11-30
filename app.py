import streamlit as st
import gspread
import pandas as pd
from google.oauth2.service_account import Credentials
from datetime import datetime

CURRENT_TERM = "Semester 1"
CURRENT_YEAR = 2026

st.set_page_config(page_title="OOD Nursing and Midwifery Institute", page_icon="🏫", layout="wide")

st.markdown("""
<style>
.main {background-color:#F4F7FB;}
div[data-testid="stMetric"] {background:white; padding:15px; border-radius:12px; border:1px solid #E2E8F0;}
h1,h2,h3 {color:#1E3A8A;}
</style>
""", unsafe_allow_html=True)

st.title("🏫 OOD Nursing and Midwifery Institute Management System")
st.caption("Management System Demo • Director's Edition")

# ---------- CONNECT ----------
@st.cache_resource
def get_client():
    if "gcp_service_account" in st.secrets:
        creds = Credentials.from_service_account_info(
            dict(st.secrets["gcp_service_account"]),
            scopes=["https://www.googleapis.com/auth/spreadsheets","https://www.googleapis.com/auth/drive"])
        return gspread.authorize(creds)
    creds = Credentials.from_service_account_file(
        "cleveland-app.json",
        scopes=["https://www.googleapis.com/auth/spreadsheets","https://www.googleapis.com/auth/drive"])
    return gspread.authorize(creds)

try:
    client = get_client()
    sh = client.open_by_key("1pm1BmwrmRc4gPLQtYORyIApmL3WuWSx7lx8jYH5t2l4")
    def get_sheet(name, headers):
        existing = {w.title.strip().lower(): w for w in sh.worksheets()}
        if name.strip().lower() in existing:
            ws = existing[name.strip().lower()]
        else:
            ws = sh.add_worksheet(title=name, rows=1000, cols=len(headers))
        if not ws.row_values(1):
            ws.update("A1", [headers])
        return ws
    students_ws = get_sheet("Students", ["ID","Name","Gender","Class","Parent","Phone","District","Term","Year","Fees Paid","Total Fees","Balance","Status"])
    payments_ws = get_sheet("Payments", ["ReceiptID","StudentID","StudentName","Class","Amount","BalanceAfter","Date","ReceivedBy"])
    archives_ws = get_sheet("Archives", ["ID","Name","Gender","Class","Parent","Phone","District","Term","Year","Fees Paid","Total Fees","Balance","ArchivedDate","Reason"])
    audit_ws = get_sheet("AuditLog", ["Date","User","Action","Details"])
    st.success("Connected to Google Sheets ✅")
except Exception as e:
    st.error(f"Connection failed: {e}")
    st.stop()

def log_audit(action, details):
    try:
        audit_ws.append_row([datetime.now().strftime("%Y-%m-%d %H:%M"), "Admin", action, details])
    except: pass

def load(ws, cols):
    data = ws.get_all_records()
    return pd.DataFrame(data) if data else pd.DataFrame(columns=cols)

def next_id(df, prefix):
    if len(df)==0: return f"{prefix}-001"
    nums=[]
    for x in df["ID"].astype(str):
        try: nums.append(int(x.split("-")[-1]))
        except: pass
    return f"{prefix}-{max(nums)+1:03d}" if nums else f"{prefix}-001"

def next_receipt(df):
    if len(df)==0: return "RCT-2026-001"
    nums=[]
    for x in df["ReceiptID"].astype(str):
        try: nums.append(int(x.split("-")[-1]))
        except: pass
    return f"RCT-2026-{max(nums)+1:03d}" if nums else "RCT-2026-001"

# ---------- TOP FILTERS ----------
cF1, cF2, cF3 = st.columns([2,2,3])
term_filter = cF1.selectbox("Semester", ["All Terms", "Semester 1", "Term 1", "Term 2"])
year_filter = cF2.selectbox("Year", ["All Years","2025","2026"])
search_global = cF3.text_input("🔍 Global Search Student")

students_cols = ["ID","Name","Gender","Class","Parent","Phone","District","Term","Year","Fees Paid","Total Fees","Balance","Status"]
df = load(students_ws, students_cols)
pay_df = load(payments_ws, ["ReceiptID","StudentID","StudentName","Class","Amount","BalanceAfter","Date","ReceivedBy"])
arch_df = load(archives_ws, ["ID","Name","Gender","Class","Parent","Phone","District","Term","Year","Fees Paid","Total Fees","Balance","ArchivedDate","Reason"])
audit_df = load(audit_ws, ["Date","User","Action","Details"])

fdf = df.copy()
if term_filter != "All Terms": fdf = fdf[fdf["Term"]==term_filter]
if year_filter != "All Years": fdf = fdf[fdf["Year"].astype(str)==year_filter]
if search_global:
    fdf = fdf[fdf["Name"].str.contains(search_global, case=False, na=False)]
for col in ["Fees Paid","Total Fees","Balance"]:
    if col in fdf.columns:
        fdf[col] = pd.to_numeric(fdf[col], errors="coerce").fillna(0)

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["📊 Dashboard","📝 Register","🔍 Search & Fees","👥 All Students","🗄️ Archives","📜 Audit Log"])

with tab1:
    st.subheader(f"Dashboard — {term_filter} • {year_filter}")
    total_students = len(fdf)
    boys = len(fdf[fdf["Gender"]=="Male"]) if total_students else 0
    girls = len(fdf[fdf["Gender"]=="Female"]) if total_students else 0
    total_collected = fdf["Fees Paid"].sum() if total_students else 0
    total_expected = fdf["Total Fees"].sum() if total_students else 0
    total_balance = fdf["Balance"].sum() if total_students else 0
    collection_rate = (total_collected/total_expected*100) if total_expected>0 else 0
    fully_paid = len(fdf[fdf["Balance"]<=0]) if total_students else 0
    owing = len(fdf[fdf["Balance"]>0]) if total_students else 0
    k1,k2,k3,k4 = st.columns(4)
    k1.metric("Total Students", total_students)
    k2.metric("Boys", boys)
    k3.metric("Girls", girls)
    k4.metric("Total Fees Collected", f"UGX {total_collected:,.0f}", f"{collection_rate:.1f}% collected")
    k5,k6,k7,k8 = st.columns(4)
    k5.metric("Collection Rate", f"{collection_rate:.1f}%")
    k6.metric("Total Outstanding", f"UGX {total_balance:,.0f}")
    k7.metric("Fully Paid", f"{fully_paid} / {total_students}")
    k8.metric("Still Owing", owing)
    if "saved_msg" in st.session_state:
        st.success(st.session_state["saved_msg"]); st.balloons(); del st.session_state["saved_msg"]

with tab2:
    st.subheader("Register New Student")
    new_id = next_id(df, "OOD")
    st.info(f"Auto Unique ID: **{new_id}**")
    with st.form("reg", clear_on_submit=True):
        name = st.text_input("Full Name *")
        gender = st.selectbox("Gender *", ["Male", "Female"])
        class_name = st.selectbox("Class / Course *", ["Certificate in Nursing - Year 1", "Certificate in Nursing - Year 2", "Certificate in Midwifery - Year 1", "Certificate in Midwifery - Year 2", "Diploma in Nursing - Year 1", "Diploma in Nursing - Year 2", "Diploma in Nursing - Year 3", "Diploma in Midwifery - Year 1", "Diploma in Midwifery - Year 2", "Diploma in Midwifery - Year 3", "Diploma in Nursing (Extension) - Year 1", "Diploma in Nursing (Extension) - Year 2", "Diploma in Midwifery (Extension) - Year 1", "Diploma in Midwifery (Extension) - Year 2"])
        parent = st.text_input("Parent / Guardian Name")
        phone = st.text_input("Parent Phone")
        district = st.text_input("District of Origin")
        term_fee = st.number_input("Term Fee (UGX) *", min_value=0, value=200000)
        amount_paid = st.number_input("Amount Paid Now (UGX)", min_value=0, value=0)
        submitted = st.form_submit_button("💾 Save Student")
        if submitted:
            if not name.strip() or term_fee <= 0:
                st.error("Name and Term Fee are required")
            else:
                balance = term_fee - amount_paid
                status = "Paid" if balance <= 0 else "Partial" if amount_paid > 0 else "Unpaid"
                # FIXED: Actually save to sheet
                students_ws.append_row([new_id, name.strip(), gender, class_name, parent.strip(), phone.strip(), district.strip(), CURRENT_TERM, CURRENT_YEAR, amount_paid, term_fee, balance, status])
                if amount_paid > 0:
                    rid = next_receipt(pay_df)
                    payments_ws.append_row([rid, new_id, name.strip(), class_name, amount_paid, balance, datetime.now().strftime("%Y-%m-%d %H:%M"), "Admin"])
                    log_audit("Register + Payment", f"Registered {name} ({new_id}) paid UGX {amount_paid:,}")
                else:
                    log_audit("Register Student", f"Registered {name} ({new_id})")
                st.session_state["saved_msg"] = f"Saved {name} - ID {new_id} ✅"
                st.rerun()

with tab3:
    st.subheader("Search & Update Fees + Receipt")
    search = st.text_input("Type student name or ID to search", key="s2")
    if search and len(df)>0:
        found = df[(df["Name"].str.contains(search, case=False, na=False)) | (df["ID"].str.contains(search, case=False, na=False))]
        st.dataframe(found, use_container_width=True)
        if len(found)>0:
            pick_id = st.selectbox("Select student to update", found["ID"].tolist())
            row = df[df["ID"]==pick_id].iloc[0]
            paid_v = pd.to_numeric(row['Fees Paid'], errors='coerce') or 0
            bal_v = pd.to_numeric(row['Balance'], errors='coerce') or 0
            st.info(f"**{row['Name']}** | {pick_id} | {row['Class']} | Paid: UGX {paid_v:,.0f} | Balance: UGX {bal_v:,.0f}")
            add_pay = st.number_input("Add Payment (UGX)", min_value=0, step=5000)
            if st.button("💰 Update Payment + Generate Receipt"):
                if add_pay<=0:
                    st.warning("Enter amount > 0")
                else:
                    row_idx = df[df["ID"]==pick_id].index[0] + 2
                    old_paid = paid_v
                    total = pd.to_numeric(row["Total Fees"], errors="coerce") or 0
                    new_paid = old_paid + add_pay
                    new_bal = total - new_paid
                    new_status = "Paid" if new_bal<=0 else "Partial"
                    # FIXED cols: 10=Fees Paid, 12=Balance, 13=Status
                    students_ws.update_cell(row_idx, 10, new_paid)
                    students_ws.update_cell(row_idx, 12, new_bal)
                    students_ws.update_cell(row_idx, 13, new_status)
                    rid = next_receipt(pay_df)
                    payments_ws.append_row([rid, pick_id, row["Name"], row["Class"], add_pay, new_bal, datetime.now().strftime("%Y-%m-%d %H:%M"), "Admin"])
                    log_audit("PAYMENT", f"{rid} {row['Name']} paid {add_pay}, balance {new_bal}")
                    st.session_state["last_receipt"] = {"rid":rid,"name":row["Name"],"class":row["Class"],"amount":add_pay,"balance":new_bal,"paid":new_paid,"date":datetime.now().strftime("%d %b %Y, %H:%M")}
                    st.success(f"Updated! Receipt {rid}"); st.rerun()
            if "last_receipt" in st.session_state:
                r = st.session_state["last_receipt"]
                st.markdown("---")
                st.markdown(f"""### 🧾 OOD Nursing and Midwifery Institute — OFFICIAL RECEIPT\n**Receipt No:** {r['rid']} | **Date:** {r['date']}\n**Student:** {r['name']} | **Class:** {r['class']}\n**Amount Paid Now:** UGX {r['amount']:,.0f}\n**Total Paid:** UGX {r['paid']:,.0f}\n**Balance Remaining:** UGX {r['balance']:,.0f}\n**Received By:** Admin __________________  **Signature:** __________________\n*Thank you for paying! Keep this receipt.*""")
                if st.button("🖨️ Print Receipt"):
                    st.info("Press Ctrl+P to print this receipt.")
            st.write("**Payment History**")
            hist = pay_df[pay_df["StudentID"]==pick_id] if len(pay_df)>0 else pd.DataFrame()
            st.dataframe(hist, use_container_width=True)
            reason = st.selectbox("Archive Reason", ["Graduated","Left School","Transferred","Other"])
            if st.button("🗄️ Move to Archives"):
                row_idx = df[df["ID"]==pick_id].index[0] + 2
                archives_ws.append_row([row["ID"],row["Name"],row["Gender"],row["Class"],row["Parent"],row["Phone"],row.get("District",""),row["Term"],row["Year"],row["Fees Paid"],row["Total Fees"],row["Balance"],datetime.now().strftime("%Y-%m-%d"),reason])
                students_ws.delete_rows(row_idx)
                log_audit("ARCHIVE", f"{pick_id} {row['Name']} archived: {reason}")
                st.success(f"Moved {row['Name']} to Archives ✅"); st.rerun()
            if st.button("📱 Send WhatsApp Reminder to This Parent"):
                msg = f"Hello {row['Parent']}, this is OOD Nursing and Midwifery Institute. {row['Name']} ({row['Class']}) has a balance of UGX {bal_v:,.0f}. Please pay soon. Thank you!"
                st.code(msg)

with tab4:
    st.subheader("All Students")
    filt_class = st.selectbox("Filter by Class", ["All"] + sorted(df["Class"].unique().tolist()) if len(df)>0 else ["All"])
    filt_status = st.selectbox("Filter by Status", ["All","Paid","Partial","Unpaid","Owing"])
    show = fdf.copy()
    if filt_class!="All": show = show[show["Class"]==filt_class]
    if filt_status!="All":
        if filt_status=="Owing": show = show[show["Balance"]>0]
        else: show = show[show["Status"]==filt_status]
    st.dataframe(show, use_container_width=True)
    if len(show)>0:
        st.write(f"**Total in view:** {len(show)} | **Collected:** UGX {pd.to_numeric(show['Fees Paid'], errors='coerce').sum():,.0f} | **Owing:** UGX {pd.to_numeric(show['Balance'], errors='coerce').sum():,.0f}")
        st.download_button("⬇️ Download as Excel/CSV (Backup)", show.to_csv(index=False).encode(), "cleveland_backup.csv", "text/csv")

with tab5:
    st.subheader("🗄️ Archives — Graduated / Left / Transferred")
    st.dataframe(arch_df, use_container_width=True)
    if len(arch_df)>0:
        pick_arch = st.selectbox("Select archived student", arch_df["ID"].tolist())
        cR1, cR2 = st.columns(2)
        if cR1.button("↩️ Restore Student"):
            r = arch_df[arch_df["ID"]==pick_arch].iloc[0]
            if len(df)>0 and pick_arch in df["ID"].astype(str).values:
                st.error("❌ Cannot restore — ID already exists!")
            else:
                students_ws.append_row([r["ID"],r["Name"],r["Gender"],r["Class"],r["Parent"],r["Phone"],r.get("District",""),r["Term"],r["Year"],r["Fees Paid"],r["Total Fees"],r["Balance"],"Partial" if pd.to_numeric(r["Balance"], errors="coerce")>0 else "Paid"])
                arch_idx = arch_df[arch_df["ID"]==pick_arch].index[0] + 2
                archives_ws.delete_rows(arch_idx)
                log_audit("RESTORE", f"{pick_arch} {r['Name']} restored")
                st.success(f"Restored {r['Name']} ✅"); st.rerun()
        if cR2.button("🗑️ Delete Permanently", type="primary"):
            arch_idx = arch_df[arch_df["ID"]==pick_arch].index[0] + 2
            archives_ws.delete_rows(arch_idx)
            log_audit("DELETE ARCHIVE", f"{pick_arch} permanently deleted")
            st.success("Permanently deleted"); st.rerun()

with tab6:
    st.subheader("📜 Audit Log — Who Did What?")
    st.dataframe(audit_df, use_container_width=True)
    st.caption("Every Register, Payment, Archive, Restore and Delete is recorded here.")