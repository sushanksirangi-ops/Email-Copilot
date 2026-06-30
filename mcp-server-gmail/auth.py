import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ['https://mail.google.com/']
CREDS_FILE = "credentials.json"
TOKEN_FILE = "token.json"

def authenticate():
    creds = None
    if os.path.exists(TOKEN_FILE):
        print(f"Found existing {TOKEN_FILE}, checking validity...")
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing existing token...")
            creds.refresh(Request())
        else:
            print("No valid token found. Starting OAuth flow. Please check your browser!")
            flow = InstalledAppFlow.from_client_secrets_file(CREDS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
            print(f"Successfully saved new {TOKEN_FILE}!")
    else:
        print("Token is already valid.")

if __name__ == '__main__':
    authenticate()
