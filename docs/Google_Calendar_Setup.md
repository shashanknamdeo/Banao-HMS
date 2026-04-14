# 📅 Google Calendar API Setup Guide

This project integrates with the Google Calendar API to automatically sync provider availability and patient bookings.

## 🔑 1. Create Google Cloud Project
1.  Go to the [Google Cloud Console](https://console.cloud.google.com/).
2.  Create a new project named `Banao-HMS`.
3.  Navigate to **APIs & Services > Library** and enable **Google Calendar API**.

## 🛡️ 2. Configure OAuth Consent Screen
1.  Go to **OAuth consent screen**.
2.  Select **External** (unless you have a workspace).
3.  Add the following scopes:
    - `.../auth/calendar.events` (Manage events)
    - `.../auth/userinfo.email` (Primary email access)
    - `openid`
4.  Add your own email as a **Test User** (required while in Testing phase).

## 📁 3. Generate Credentials
1.  Go to **Credentials > Create Credentials > OAuth client ID**.
2.  Application type: **Web application**.
3.  **Authorized Redirect URIs**:
    - `http://localhost:8000/auth/google/callback/` (Django Backend)
    - `http://localhost:5173/auth/google/callback/` (Frontend Proxy Redirect)
4.  Download the JSON and rename it to **`client_secret.json`**.
5.  Place `client_secret.json` in the **`backend/`** directory.

## 🔄 4. The Unified Attendee Flow
- The system creates the event on the **Doctor's** calendar.
- It adds the **Patient** as an attendee.
- By setting `sendUpdates='all'`, Google automatically handles the invitation email and adds the event to the patient's calendar if they use Google.
