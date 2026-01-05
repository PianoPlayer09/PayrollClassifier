import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime, timedelta    
import requests
# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

# what we are looking for: GET https://www.googleapis.com/gmail/v1/users/me/messages?q=in:sent after:2014/01/01 before:2014/02/01






def create_service(client_secret_file, api_name, api_version, scopes, prefix=""):
    print(client_secret_file, api_name, api_version, scopes, sep=" ")
    cred = None
    working_dir = os.getcwd()
    token_dir = "token_files"
    pickle_file = f"token_{api_name}_{api_version}.pickle"
    token_path = os.path.join(working_dir, token_dir)

    if not os.path.exists(token_path):
        os.mkdir(token_path)

    pickle_path = os.path.join(token_path, pickle_file)

    if os.path.exists(pickle_path):
        cred = Credentials.from_authorized_user_file(pickle_path, scopes)

    if not cred or not cred.valid:
        if cred and cred.expired and cred.refresh_token:
            cred.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                client_secret_file, scopes
            )
            cred = flow.run_local_server(port=0)

        with open(pickle_path, "w") as token:
            token.write(cred.to_json())

    try:
        service = build(api_name, api_version, credentials=cred)
        print(f"{api_name} {api_version} service created successfully")
        return service
    except Exception as e:
        print("Unable to connect.")
        print(e)
        return None

























def main():
    """Shows basic usage of the Gmail API.
    Lists the user's Gmail messages.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    try:
        # Call the Gmail API
        service = build("gmail", "v1", credentials=creds)
        twenty_four_hours_ago = datetime.now() - timedelta(days=1)
        results = (
            service.users().messages().list(userId="me", labelIds=["INBOX"]).execute()
        )
        messages = results.get("messages", [])

        if not messages:
            print("No messages found.")
            return

        print("Messages:")
        for message in messages:
            print(f'Message ID: {message["id"]}')
            msg = (
                service.users().messages().get(userId="me", id=message["id"]).execute()
            )
            print(f'  Subject: {msg["snippet"]}')

    except HttpError as error:
        # TODO(developer) - Handle errors from gmail API.
        print(f"An error occurred: {error}")
if __name__ == "__main__":
    main()