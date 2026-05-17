import os
import logging
import base64
from email.message import EmailMessage
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)

SCOPES = [
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/calendar.events',
    'https://www.googleapis.com/auth/spreadsheets'
]

CREDENTIALS_FILE = os.path.join(os.path.dirname(__file__), '..', '..', 'credentials.json')

class GoogleSuiteService:
    def __init__(self):
        self.creds = None
        if os.path.exists(CREDENTIALS_FILE):
            try:
                self.creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
                logger.info("Successfully loaded Google Service Account credentials.")
            except Exception as e:
                logger.error(f"Failed to load credentials: {e}")
        else:
            logger.warning(f"credentials.json not found at {CREDENTIALS_FILE}. Google APIs will fail or fallback.")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def send_email(self, to_email: str, subject: str, body: str):
        if not self.creds:
            raise Exception("Google credentials not configured.")
        
        service = build('gmail', 'v1', credentials=self.creds)
        message = EmailMessage()
        message.set_content(body)
        message['To'] = to_email
        message['From'] = self.creds.service_account_email
        message['Subject'] = subject

        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        create_message = {'raw': encoded_message}

        send_message = service.users().messages().send(userId="me", body=create_message).execute()
        return send_message['id']

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def create_calendar_event(self, summary: str, description: str, start_time: str, end_time: str, attendees: list):
        if not self.creds:
            raise Exception("Google credentials not configured.")
        
        service = build('calendar', 'v3', credentials=self.creds)
        event = {
            'summary': summary,
            'description': description,
            'start': {'dateTime': start_time, 'timeZone': 'UTC'},
            'end': {'dateTime': end_time, 'timeZone': 'UTC'},
            'attendees': [{'email': email} for email in attendees],
        }
        event_result = service.events().insert(calendarId='primary', body=event).execute()
        return event_result.get('htmlLink')

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def append_to_sheet(self, spreadsheet_id: str, range_name: str, values: list):
        if not self.creds:
            raise Exception("Google credentials not configured.")
        
        service = build('sheets', 'v4', credentials=self.creds)
        body = {'values': [values]}
        result = service.spreadsheets().values().append(
            spreadsheetId=spreadsheet_id, range=range_name,
            valueInputOption="USER_ENTERED", body=body).execute()
        return result.get('updates').get('updatedCells')

gsuite = GoogleSuiteService()
