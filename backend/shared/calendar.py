import datetime
import json
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from django.conf import settings
from django.utils import timezone
import zoneinfo

class GoogleCalendarService:
    """
    Service to handle Google Calendar operations with unified attendee flow.
    Handles token refresh and ISO formatting with Asia/Kolkata timezone.
    """
    def __init__(self, user=None):
        self.enabled = getattr(settings, 'GOOGLE_CALENDAR_ENABLED', False)
        self.user = user
        self.service = None
        
        if self.enabled and self.user and self.user.google_connected:
            try:
                creds = self._get_credentials()
                if creds:
                    self.service = build('calendar', 'v3', credentials=creds)
            except Exception as e:
                print(f"Failed to initialize Google Calendar service: {e}")

    def _get_credentials(self):
        """
        Builds Credentials object from user model and handles automatic refresh.
        """
        if not self.user.google_access_token or not self.user.google_refresh_token:
            return None

        # Load client config
        with open(settings.GOOGLE_OAUTH_CLIENT_CONFIG, 'r') as f:
            client_config = json.load(f)['web']

        creds = Credentials(
            token=self.user.google_access_token,
            refresh_token=self.user.google_refresh_token,
            token_uri=client_config['token_uri'],
            client_id=client_config['client_id'],
            client_secret=client_config['client_secret'],
            scopes=settings.GOOGLE_OAUTH_SCOPES
        )

        # Handle Refresh
        if creds.expired:
            try:
                creds.refresh(Request())
                # Save new tokens
                self.user.google_access_token = creds.token
                # refresh_token usually stays the same, but update if provided
                if creds.refresh_token:
                    self.user.google_refresh_token = creds.refresh_token
                
                # Update expiry (creds.expiry is a datetime object)
                expiry = creds.expiry
                if expiry and timezone.is_naive(expiry):
                    expiry = timezone.make_aware(expiry)
                self.user.google_token_expiry = expiry
                self.user.save(update_fields=['google_access_token', 'google_refresh_token', 'google_token_expiry'])
            except Exception as e:
                print(f"Token refresh failed: {e}")
                self.user.google_connected = False
                self.user.save(update_fields=['google_connected'])
                return None

        return creds

    def format_datetime(self, date_obj, time_obj):
        """
        Converts date and time objects to ISO 8601 string with Asia/Kolkata timezone.
        """
        dt = datetime.datetime.combine(date_obj, time_obj)
        # Apply Asia/Kolkata timezone
        kolkata_tz = zoneinfo.ZoneInfo("Asia/Kolkata")
        dt_with_tz = dt.replace(tzinfo=kolkata_tz)
        return dt_with_tz.isoformat()

    def create_event(self, summary, start_time, end_time, attendees=None):
        """
        Creates a single event with both Doctor and Patient as attendees.
        """
        if not self.service:
            print(f"[MOCK/DISABLED CALENDAR] User {self.user} not connected or service disabled.")
            return None

        # Ensure start_time and end_time are ISO strings
        start_iso = start_time if isinstance(start_time, str) else start_time.isoformat()
        end_iso = end_time if isinstance(end_time, str) else end_time.isoformat()

        event_body = {
            'summary': summary,
            'description': 'Appointment booked via Banao HMS',
            'start': {
                'dateTime': start_iso,
                'timeZone': 'Asia/Kolkata',
            },
            'end': {
                'dateTime': end_iso,
                'timeZone': 'Asia/Kolkata',
            },
            'attendees': [{'email': email} for email in (attendees or [])],
            'reminders': {
                'useDefault': True,
            },
        }

        try:
            event = self.service.events().insert(calendarId='primary', body=event_body, sendUpdates='all').execute()
            print(f"Calendar Event Created: {event.get('htmlLink')}")
            return event
        except Exception as e:
            print(f"Error creating calendar event: {e}")
            return None

