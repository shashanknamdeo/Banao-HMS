# 🚀 Banao HMS - 10-Minute Demo Guide

Follow these steps to showcase 100% compliance with both the functional and technical requirements.

## 🛠️ Step 1: Start the Engines
Ensure all three components are running in separate terminals.

1.  **Django Backend**:
    ```powershell
    cd backend
    .\venv\Scripts\python manage.py runserver
    ```
2.  **React Frontend**:
    ```powershell
    cd frontend
    npm run dev
    ```
3.  **Python Email Microservice**:
    ```powershell
    cd serverless-email
    python -u local_server.py
    ```

---

## 🎭 Step 2: User Personas & Auth (2 Mins)

### 👨‍⚕️ The Doctor Flow
1.  **Sign Up/Login**: Create a Doctor account.
2.  **Connect Google**: Click "Connect Google Calendar" on the dashboard.
    - Show the OAuth screen and the final ✅ **Connected** status.
3.  **Manage Availability**: Create 2-3 time slots for tomorrow.
    - *Technical Note*: Explain that slots are stored in PostgreSQL via environmental variables.

---

## 🏥 Step 3: Patient Booking & Sync (5 Mins)

### 👤 The Patient Flow
1.  **Sign Up**: Create a Patient account.
    - 👀 **Watch the Email Server Terminal**: You will see the `[EMAIL SERVICE]` log for **SIGNUP_WELCOME**.
2.  **View Doctors**: Browse the list, select your doctor, and see their available slots.
    - *Compliance Note*: Notice that no past slots are visible.
3.  **Book Slot**: Pick a slot and confirm.
    - 👀 **Watch the Email Server Terminal**: You will see the log for **BOOKING_CONFIRMATION**.
4.  **Google Calendar Check**: 
    - Open the **Doctor's Google Calendar**. The event is there.
    - Show that the **Patient is an invited guest**. If the patient also uses Google, it will be on their calendar too!

---

## 💻 Step 4: Technical "Under the Hood" (3 Mins)

Show these highlights to the evaluator:

1.  **PostgreSQL**: Show `backend/.env` (DB credentials) and mention the `psycopg2` driver.
2.  **Serverless Email**: Show `serverless-email/handler.py`. 
    - Explain it's a **Python 3.9 Lambda** simulation, decoupled from the main app.
    - Show `serverless.yml` with the AWS provider.
3.  **RBAC**: Briefly show that a Patient cannot access the Doctor's availability "Delete" or "Create" buttons.
4.  **Race Condition Guard**: Mention the `select_for_update()` transactional lock and `X-Idempotency-Key` header used in the booking process.

---

### ✅ Checklist for Success
- [ ] PostgreSQL Connected?
- [ ] Google Calendar Synced?
- [ ] Python Email logs visible?
- [ ] Future-only slots working?

**Good luck with your demo! You're ready.**
