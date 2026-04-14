# 🚀 Deployment & Environment Guide

Transitioning the Mini HMS from development to production requires configuring persistent storage and environment-specific variables.

## 💾 1. PostgreSQL Integration
The system is configured to use PostgreSQL for production-ready data persistence.

### Configuration (`backend/.env`):
Set the following keys in your `.env` file within the `backend/` directory:
```env
DB_NAME=your_db_name
DB_USER=your_username
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

## ⚙️ 2. Environmental Variables
All components use environment variables to handle secrets and dynamic configuration.

| Variable | Usage |
|---|---|
| `SECRET_KEY` | Django application signing key. |
| `EMAIL_SERVICE_URL` | Endpoint for the Lambda microservice. |
| `VITE_API_URL` | Base API URL for the React frontend. |

## ⚡ 3. Serverless Email Service
The email microservice is designed to run on AWS Lambda.

### Local Simulation:
For demonstrations, use the included Python simulator:
`python local_server.py` (Starts on port 3000).

### AWS Deployment:
1.  Configure AWS Credentials (`aws configure`).
2.  Navigate to `serverless-email/`.
3.  Run `serverless deploy`.
4.  Update the `EMAIL_SERVICE_URL` in the Django `.env` with the generated API Gateway endpoint.

## 🔒 4. Production Security
- Set `DEBUG=False` in `settings.py`.
- Configure `ALLOWED_HOSTS` in `.env`.
- Ensure all API calls are made over HTTPS.
