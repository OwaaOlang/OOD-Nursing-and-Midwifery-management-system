# 🏫 OOD Nursing and Midwifery Institute — Management System

**Director's Edition • Clean Blue / White • Works on Phone & Computer**

Live Demo: https://ood-nursing-and-midwifery-management-system-cafhejkcluxdedborm.streamlit.app/

A complete management system built for Nursing & Midwifery Schools in Uganda.

No paper. No Excel stress. See everything in one screen.

---

## ✨ What It Does

### 📊 Director Dashboard
- Total Students (Boys / Girls)
- Total Fees Collected
- Total Outstanding / Owing
- Collection Rate %
- Fully Paid vs Still Owing
- Students by Course chart

### 📝 Student Registration
- Auto Unique ID — e.g `OOD-001`, `OOD-002` (cannot duplicate)
- Full Name, Gender, Class / Course, Parent / Guardian, Phone, District
- Term Fee, Amount Paid Now, Balance auto-calculated
- Status: `Paid` / `Partial` / `Unpaid`

### 💰 Fees & Receipts
- Search student by Name or ID
- Add payment in seconds
- Auto Receipt — `RCT-2026-001`
- Printable Receipt for parent
- Full Payment History per student
- WhatsApp Reminder message auto-generated for parent

### 👥 All Students
- Filter by Class / Status
- Download Backup as CSV / Excel

### 🗄️ Archives
- Move Graduated / Left / Transferred students out of Dashboard
- Restore anytime
- Delete permanently (with Audit Log)

### 📜 Audit Log
- Every Register, Payment, Archive, Restore, Delete is recorded
- No secret changes. Full accountability.

---

## 🎓 Courses Supported

- Certificate in Nursing - Year 1 & 2
- Certificate in Midwifery - Year 1 & 2
- Diploma in Nursing - Year 1, 2 & 3
- Diploma in Midwifery - Year 1, 2 & 3
- Diploma in Nursing (Extension) - Year 1 & 2
- Diploma in Midwifery (Extension) - Year 1 & 2

---

## 🚀 How To Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
