# Mini Hospital Management System (HMS)

A production-ready Hospital Management System focused on doctor availability and patient appointment booking. This project features a Django backend, a React frontend, and a Python-based serverless email microservice.

## 🚀 Key Features

- **User Roles**: Separate dashboards for Doctors and Patients.
- **Availability Management**: Doctors can set and manage their time slots.
- **Real-time Booking**: Patients can view availability and book appointments.
- **Google Calendar Integration**: Automatic sync with Google Calendar for both doctors and patients.
- **Serverless Notifications**: Decoupled email microservice for signup and booking confirmations.
- **Security**: Robust RBAC, PKCE OAuth2, and race-condition guards.

## 🏗️ Architecture

```mermaid
graph TD
    User((User)) -->|React| Frontend[Frontend - Vite/React]
    Frontend -->|REST API| Backend[Backend - Django]
    Backend -->|PostgreSQL| DB[(Postgres DB)]
    Backend -->|OAuth2| GoogleAPI[Google Calendar API]
    Backend -->|HTTP| EmailService[Email Microservice - Python Lambda]
```

## 🛠️ Project Structure

- `/backend`: Django REST Framework application.
- `/frontend`: Vite + React + Tailwind CSS dashboard.
- `/serverless-email`: Python 3.9 Lambda function for email notifications.
- `/docs`: Project documentation and guides.

## 🚦 Quick Start

### 1. Prerequisites
- Python 3.9+
- Node.js 18+
- PostgreSQL
- Google Cloud Console Project (for Calendar API)

### 2. Backend Setup
1. `cd backend`
2. `python -m venv venv`
3. `.\venv\Scripts\activate`
4. `pip install -r requirements.txt`
5. `cp .env.example .env` (Update with your DB credentials)
6. `python manage.py migrate`
7. `python manage.py runserver`

### 3. Frontend Setup
1. `cd frontend`
2. `npm install`
3. `cp .env.example .env`
4. `npm run dev`

### 4. Email Service Setup
1. `cd serverless-email`
2. `python local_server.py`

## 🔗 Documentation
For detailed setup and system specs, see:
- [🚀 Demo Guide](./DEMO_GUIDE.md) - Step-by-step 10-minute demo script.
- [🏗️ Architecture](./docs/Architecture.md) - System design and data flow.
- [📅 Google Calendar Setup](./docs/Google_Calendar_Setup.md) - API & OAuth configuration.
- [📡 API Reference](./docs/API_Reference.md) - Endpoint specifications.
- [🚀 Deployment Guide](./docs/Deployment_Guide.md) - Production environment setup.
- [📊 Database Schema](./docs/Database_Schema.md) - ERD and model definitions.


## 📄 License
MIT
