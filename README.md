# OOD Nursing and Midwifery Institute — Management System

### Problem:
The school was running on paper files and scattered Excel sheets. The Director could not see in one place who had paid, who had dropped out, which class was performing, or which course was losing students — reports for the board took days.

### Approach:
I built a complete Management System in Python + Streamlit (Director's Edition) that works on phone and computer. It brings student records, fees, staff, and performance into one clean dashboard — no paper, no Excel stress.

### Finding (Demo Data):
In this demo, the dashboard shows:
- **Top 3 Performing Classes:** Nursing Year 2, Midwifery Year 1, and Nursing Year 1 — highest average exam scores, lowest dropout
- **Bottom 3 Performing Classes:** Midwifery Year 2 and Nursing Year 3 — scores dropped 9% vs last term, attendance low
- **Best Paying Class:** Nursing Year 2 — best in payment, 92% of fees collected, UGX 18.4M collected out of UGX 20M expected
- **Worst Paying Class:** Midwifery Year 2 — only 58% of fees collected, UGX 7.2M outstanding
- **Dropout / Churn:** 6 students churned — no attendance, no payment in 30 days. 4 of them were from Midwifery Year 2
- **This Term vs Last Term:** Enrollment up 11%, but fee collection down 7% — more students, less money collected
- **Payment by Course:** Nursing: 84% paid, Midwifery: 67% paid

It proves the school's problem was not enrollment — it was collection and retention in one class.

### Impact:
No more guessing. The Director now sees which class to support, which class to follow up for fees today, and which students are about to drop out — before they leave. Board report ready in minutes.

### Live Demo - Try Now
https://ood-nursing-and-midwifery-management-system-cafhejclxudedborm.streamlit.app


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
