# 📊 Database Schema Reference

The Banao HMS uses a relational schema designed to maintain data integrity and support role-based operations.

## 🗃️ Core Tables

### 1. `users_user`
- **Purpose**: System-wide user accounts.
- **Fields**: `email` (PK), `username`, `password`, `role` (DOCTOR/PATIENT), `google_connected`, `google_access_token`.

### 2. `doctors_doctor`
- **Purpose**: Extended profiles for healthcare providers.
- **Relationship**: `One-to-One` with `users_user`.
- **Fields**: `specialization`, `experience`.

### 3. `patients_patient`
- **Purpose**: Extended profiles for service seekers.
- **Relationship**: `One-to-One` with `users_user`.
- **Fields**: `age`, `gender`.

### 4. `availability_availability`
- **Purpose**: Time slots defined by doctors.
- **Relationship**: `Many-to-One` with `doctors_doctor`.
- **Fields**: `doctor_id` (FK), `date`, `start_time`, `end_time`, `is_active`.

### 5. `bookings_booking`
- **Purpose**: Confirmed appointments.
- **Relationship**: 
    - `Many-to-One` with `patients_patient`.
    - `Many-to-One` with `doctors_doctor`.
    - `One-to-One` with `availability_availability`.
- **Fields**: `idempotency_key` (Unique), `status`, `created_at`.

## 🔄 Relationships Diagram
```mermaid
erDiagram
    User ||--|| Doctor : "is a"
    User ||--|| Patient : "is a"
    Doctor ||--o{ Availability : "defines"
    Patient ||--o{ Booking : "makes"
    Availability ||--o| Booking : "slots into"
    Doctor ||--o{ Booking : "attends"
```
