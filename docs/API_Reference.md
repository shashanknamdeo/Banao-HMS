# 📡 API Reference

The Banao HMS backend provides a RESTful API using Django REST Framework.

## 🏠 Base URL
`http://localhost:8000/api/v1`

## 🔐 Authentication
The API uses **Session-Based Authentication**.
- **CSRF**: For unsafe methods (POST, PUT, DELETE), the `X-CSRFToken` header is required.
- **Role Headers**: The backend intelligently serves specific data based on the logged-in user's role.

---

## 👥 1. Authentication Endpoints

### `POST /auth/register/`
Create a new user account.
- **Body**: `{ "email", "password", "username", "role" }`
- **Roles**: `DOCTOR`, `PATIENT`

### `POST /auth/login/`
Login and establish a session.
- **Body**: `{ "email", "password" }`

---

## 📅 2. Availability Endpoints

### `GET /availability/`
List available slots.
- **Query Params**: `doctor_id` (Filter by doctor)
- **Role Logic**: Doctors see all their slots; Patients see only unbooked future slots.

### `POST /availability/`
Create a new slot (Doctor only).
- **Body**: `{ "date", "start_time", "end_time" }`

---

## 🏥 3. Booking Endpoints

### `POST /bookings/`
Book a time slot (Patient only).
- **Required Header**: `X-Idempotency-Key` (UUID to prevent duplicate bookings)
- **Body**: `{ "doctor", "availability" }`

### `GET /bookings/`
List bookings.
- **Role Logic**: Filtered to show only relevant entries for the logged-in user.

---

## 📧 4. Microservice Call (Backend Internal)
### `POST http://localhost:3000/dev/send-email`
Used by the Django backend to trigger notifications.
- **Payload**: `{ "to", "subject", "template", "context" }`
