# 🏗️ System Architecture

The Mini Hospital Management System (HMS) is built as a modular, decoupled application designed for scalability and clear separation of concerns.

## 🧱 Key Components

### 1. Frontend (React + Vite)
- **Role**: User interface and client-side logic.
- **Technologies**: React 18, Tailwind CSS, Vite.
- **Responsibilities**: 
    - Managing user sessions (Doctor/Patient).
    - Handling OAuth2 redirects for Google Calendar.
    - Synchronizing with the backend via REST API.

### 2. Backend (Django REST Framework)
- **Role**: Core business logic and data persistence.
- **Technologies**: Django 5.x, PostgreSQL, Psycopg2.
- **Responsibilities**:
    - Role-Based Access Control (RBAC).
    - Transactional slot management to prevent double-booking.
    - Orchestrating integrations (Google Calendar & Email Service).

### 3. Email Microservice (Serverless Python)
- **Role**: Asynchronous notification handling.
- **Technologies**: Python 3.9, Serverless Framework.
- **Responsibilities**:
    - Decoupling email logic from the main application.
    - Handling `SIGNUP_WELCOME` and `BOOKING_CONFIRMATION` actions.

## 🔄 Data Lifecycle

1.  **Availability**: Doctors create slots -> PostgreSQL.
2.  **Booking**: Patient selects slot -> Transactional check -> PostgreSQL record -> Google Calendar event created -> Email microservice triggered.
3.  **Sync**: The system uses the Google Calendar API as a secondary "source of truth" for appointments.

## 🛡️ Security & Role-Based Access (RBAC)

- **Doctors**: Full CRUD access to their own `Availability` slots. Can view `Bookings` where they are assigned.
- **Patients**: Read-only access to doctor availability. Can create `Bookings` and view their own history.
- **Session Auth**: Users are authenticated via standard Django sessions with CSRF protection enabled for API safety.
