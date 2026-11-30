import streamlit as st
import pandas as pd
import os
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

st.title("🏫 OOD Nursing and Midwifery Institute")
st.caption("Management System • Director's Edition")
st.info("📱 Demo Mode — No Secrets Needed. Works online instantly.")

# ---------- FILES ----------
STUDENTS_FILE = "students.csv"
PAYMENTS_FILE = "payments.csv"
ARCHIVES_FILE = "archives.csv"
AUDIT_FILE = "audit.csv"

STUDENTS_COLS = ["ID","Name","Gender","Class","Parent","Phone","District","Term","Year","Fees Paid","Total Fees","Balance","Status"]
PAYMENTS_COLS = ["ReceiptID","StudentID","StudentName","Class","Amount","BalanceAfter","Date","ReceivedBy"]
ARCHIVES_COLS = ["ID","Name","Gender","Class","Parent","Phone","District","Term","Year","Fees Paid","Total Fees","Balance","ArchivedDate","Reason"]
AUDIT_COLS = ["Date","User","Action","Details"]

def load_file(path, cols):
    if not os.path.exists(path):
        pd.DataFrame(columns=cols).to_csv(path, index=False)
        return pd.DataFrame(columns=cols)
    try:
        df = pd.read_csv(path, dtype=str).fillna("")
        # Ensure all cols exist
        for c in cols:
            if c not in df.columns:
                df[c] = ""
        return df[cols]
    except:
        return pd.DataFrame(columns=cols)

def save_file(df, path):
    df.to_csv(path, index=False)

def log_audit(action, details):
    df = load_file(AUDIT_FILE, AUDIT_COLS)
    new = pd.DataFrame([[datetime.now().strftime("%Y-%m-%d %H:%M"), "Admin", action, details]], columns=AUDIT_COLS)
    save_file(pd.concat([df, new], ignore_index=True), AUDIT_FILE)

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

def to_num(x):
    try: return float(str(x).replace(",","") or 0)
    except: return 0

# ---------- LOAD ----------
df = load_file(STUDENTS_FILE, STUDENTS_COLS)
pay_df = load_file(PAYMENTS_FILE, PAYMENTS_COLS)
arch_df = load_file(ARCHIVES_FILE, ARCHIVES_COLS)
audit_df = load_file(AUDIT_FILE, AUDIT_COLS)

# ---------- TOP FILTERS ----------
cF1, cF2, cF3 = st.columns([2,2,3])
term_filter = cF1.selectbox("Semester", ["All Terms", "Semester 1", "Term 1", "Term 2"])
year_filter = cF2.selectbox("Year", ["All Years","2025","2026"])
search_global = cF3.text_input("🔍 Global Search Student")

fdf = df.copy()
if term_filter != "All Terms": fdf = fdf[fdf["Term"]==term_filter]
if year_filter != "All Years": fdf = fdf[fdf["Year"].astype(str)==year_filter]
if search_global:
    fdf = fdf[fdf["Name"].str.contains(search_global, case=False, na=False)]

for col in ["Fees Paid","Total Fees","Balance"]:
    fdf[col] = fdf[col].apply(to_num)

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["📊 Dashboard","📝 Register","🔍 Search & Fees","👥 All Students","🗄️ Archives","📜 Audit Log"])

# ===== DASHBOARD =====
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
    if total_students>0:
        st.subheader("Students by Course")
        st.bar_chart(fdf["Class"].value_counts())
        st.subheader("Recent Students")
        st.dataframe(fdf.tail(10), use_container_width=True)

# ===== REGISTER =====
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
                new_row = pd.DataFrame([[new_id, name.strip(), gender, class_name, parent.strip(), phone.strip(), district.strip(), CURRENT_TERM, CURRENT_YEAR, amount_paid, term_fee, balance, status]], columns=STUDENTS_COLS)
                save_file(pd.concat([df, new_row], ignore_index=True), STUDENTS_FILE)
                if amount_paid > 0:
                    rid = next_receipt(pay_df)
                    prow = pd.DataFrame([[rid, new_id, name.strip(), class_name, amount_paid, balance, datetime.now().strftime("%Y-%m-%d %H:%M"), "Admin"]], columns=PAYMENTS_COLS)
                    save_file(pd.concat([pay_df, prow], ignore_index=True), PAYMENTS_FILE)
                    log_audit("Register + Payment", f"Registered {name} ({new_id}) paid UGX {amount_paid:,}")
                else:
                    log_audit("Register Student", f"Registered {name} ({new_id})")
                st.session_state["saved_msg"] = f"Saved {name} - ID {new_id} ✅"
                st.rerun()

# ===== SEARCH & FEES =====
with tab3:
    st.subheader("Search & Update Fees + Receipt")
    search = st.text_input("Type student name or ID to search", key="s2")
    if search and len(df)>0:
        found = df[(df["Name"].str.contains(search, case=False, na=False)) | (df["ID"].str.contains(search, case=False, na=False))]
        st.dataframe(found, use_container_width=True)
        if len(found)>0:
            pick_id = st.selectbox("Select student to update", found["ID"].tolist())
            row = df[df["ID"]==pick_id].iloc[0]
            paid_v = to_num(row['Fees Paid']); bal_v = to_num(row['Balance']); total_v = to_num(row['Total Fees'])
            st.info(f"**{row['Name']}** | {pick_id} | {row['Class']} | Paid: UGX {paid_v:,.0f} | Balance: UGX {bal_v:,.0f}")
            add_pay = st.number_input("Add Payment (UGX)", min_value=0, step=5000)
            if st.button("💰 Update Payment + Generate Receipt"):
                if add_pay<=0:
                    st.warning("Enter amount > 0")
                else:
                    new_paid = paid_v + add_pay
                    new_bal = total_v - new_paid
                    new_status = "Paid" if new_bal<=0 else "Partial"
                    idx = df.index[df["ID"]==pick_id].tolist()[0]
                    df.at[idx, "Fees Paid"] = str(int(new_paid))
                    df.at[idx, "Balance"] = str(int(new_bal))
                    df.at[idx, "Status"] = new_status
                    save_file(df, STUDENTS_FILE)
                    rid = next_receipt(pay_df)
                    prow = pd.DataFrame([[rid, pick_id, row["Name"], row["Class"], add_pay, new_bal, datetime.now().strftime("%Y-%m-%d %H:%M"), "Admin"]], columns=PAYMENTS_COLS)
                    save_file(pd.concat([pay_df, prow], ignore_index=True), PAYMENTS_FILE)
                    log_audit("PAYMENT", f"{rid} {row['Name']} paid {add_pay}, balance {new_bal}")
                    st.session_state["last_receipt"] = {"rid":rid,"name":row["Name"],"class":row["Class"],"amount":add_pay,"balance":new_bal,"paid":new_paid,"date":datetime.now().strftime("%d %b %Y, %H:%M")}
                    st.success(f"Updated! Receipt {rid}"); st.rerun()
            if "last_receipt" in st.session_state:
                r = st.session_state["last_receipt"]
                st.markdown("---")
                st.markdown(f"""### 🧾 OOD NURSING AND MIDWIFERY INSTITUTE — OFFICIAL RECEIPT\n**Receipt No:** {r['rid']} | **Date:** {r['date']}\n**Student:** {r['name']} | **Class:** {r['class']}\n**Amount Paid Now:** UGX {r['amount']:,.0f}\n**Total Paid:** UGX {r['paid']:,.0f}\n**Balance Remaining:** UGX {r['balance']:,.0f}\n**Received By:** Admin __________________  **Signature:** __________________\n*Thank you for paying! Keep this receipt.*""")
                if st.button("🖨️ Print Receipt"):
                    st.info("Press Ctrl+P to print this receipt.")
            st.write("**Payment History**")
            hist = pay_df[pay_df["StudentID"]==pick_id] if len(pay_df)>0 else pd.DataFrame()
            st.dataframe(hist, use_container_width=True)
            reason = st.selectbox("Archive Reason", ["Graduated","Left School","Transferred","Other"])
            if st.button("🗄️ Move to Archives"):
                arow = pd.DataFrame([[row["ID"],row["Name"],row["Gender"],row["Class"],row["Parent"],row["Phone"],row["District"],row["Term"],row["Year"],row["Fees Paid"],row["Total Fees"],row["Balance"],datetime.now().strftime("%Y-%m-%d"),reason]], columns=ARCHIVES_COLS)
                save_file(pd.concat([arch_df, arow], ignore_index=True), ARCHIVES_FILE)
                save_file(df[df["ID"]!=pick_id], STUDENTS_FILE)
                log_audit("ARCHIVE", f"{pick_id} {row['Name']} archived: {reason}")
                st.success(f"Moved {row['Name']} to Archives ✅"); st.rerun()
            if st.button("📱 Send WhatsApp Reminder to This Parent"):
                msg = f"Hello {row['Parent']}, this is OOD Nursing and Midwifery Institute. {row['Name']} ({row['Class']}) has a balance of UGX {bal_v:,.0f}. Please pay soon. Thank you!"
                st.code(msg)
    elif search:
        st.warning("No student found")

# ===== ALL STUDENTS =====
with tab4:
    st.subheader("All Students")
    filt_class = st.selectbox("Filter by Class", ["All"] + sorted(df["Class"].unique().tolist()) if len(df)>0 else ["All"])
    filt_status = st.selectbox("Filter by Status", ["All","Paid","Partial","Unpaid"])
    show = fdf.copy()
    if filt_class!="All": show = show[show["Class"]==filt_class]
    if filt_status!="All": show = show[show["Status"]==filt_status]
    st.dataframe(show, use_container_width=True)
    if len(show)>0:
        st.write(f"**Total in view:** {len(show)} | **Collected:** UGX {show['Fees Paid'].sum():,.0f} | **Owing:** UGX {show['Balance'].sum():,.0f}")
        st.download_button("⬇️ Download as Excel/CSV (Backup)", show.to_csv(index=False).encode(), "ood_backup.csv", "text/csv")

# ===== ARCHIVES =====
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
                rrow = pd.DataFrame([[r["ID"],r["Name"],r["Gender"],r["Class"],r["Parent"],r["Phone"],r["District"],r["Term"],r["Year"],r["Fees Paid"],r["Total Fees"],r["Balance"],"Partial" if to_num(r["Balance"])>0 else "Paid"]], columns=STUDENTS_COLS)
                save_file(pd.concat([df, rrow], ignore_index=True), STUDENTS_FILE)
                save_file(arch_df[arch_df["ID"]!=pick_arch], ARCHIVES_FILE)
                log_audit("RESTORE", f"{pick_arch} {r['Name']} restored")
                st.success(f"Restored {r['Name']} ✅"); st.rerun()
        if cR2.button("🗑️ Delete Permanently", type="primary"):
            save_file(arch_df[arch_df["ID"]!=pick_arch], ARCHIVES_FILE)
            log_audit("DELETE ARCHIVE", f"{pick_arch} permanently deleted")
            st.success("Permanently deleted"); st.rerun()

# ===== AUDIT LOG =====
with tab6:
    st.subheader("📜 Audit Log — Who Did What?")
    st.dataframe(audit_df, use_container_width=True)
    st.caption("Every Register, Payment, Archive, Restore and Delete is recorded here.")
# ---------- FOOTER ----------
st.markdown("---")
st.markdown(
    """
    <div style='text-align:center; padding:15px;'>
        <p style='font-size:16px; font-weight:bold; color:#1E3A8A; margin:0;'>
            Built by Owaa Olang 😁
        </p>
        <p style='font-size:13px; color:#64748B; margin:5px 0 0 0;'>
            OOD Nursing and Midwifery Institute Management System • Director's Edition
        </p>
        <p style='font-size:12px; color:#94A3B8; margin:2px 0 0 0;'>
            For demo & licensing • WhatsApp: OOD Systems
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
