import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime, timedelta    
import requests
import base64
from email.mime.text import MIMEText
from google_apis import create_service 
import json





def initialize_gmail_service():
    SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]  
    CLIENT_SECRET_FILE = "credentials.json"
    API_NAME = "gmail"
    API_VERSION = "v1"

    service = create_service(CLIENT_SECRET_FILE, API_NAME, API_VERSION, SCOPES)
    return service


"""
Default Gmail API service initialization and email retrieval.
@return: List of emails from the user's inbox.
parts of returned:
    - id: The unique identifier for the email message(string)- also used in ui to fetch specific email
    - threadId: The unique identifier for the thread the email belongs to(string)
"""

def get_emails():
        
# what we are looking for: GET https://www.googleapis.com/gmail/v1/users/me/messages?q=in:sent after:2014/01/01 before:2014/02/01
        
    try:
        service = initialize_gmail_service()
        after_date = (datetime.now() - timedelta(days=1)).strftime("%Y/%m/%d")
        query = f"after:{after_date}"
        
        messages = []
        request = service.users().messages().list(userId='me', labelIds=["INBOX"], q=query)
        
        while request is not None:
            results = request.execute()
            if isinstance(results, dict) and results.get("error"):
                print("API error:", json.dumps(results["error"], indent=2))
                return
            msgs = results.get('messages', [])
            messages.extend(msgs)
            page_token = results.get('nextPageToken')
            request = service.users().messages().list(userId='me', labelIds=["INBOX"], q=query, pageToken=page_token) if page_token else None

        print(f"Total messages found: {len(messages)}")
        if not messages:
            print("No messages found.")
            return
            
        messageObject = {}
        for message in messages:
            msg_data = service.users().messages().get(userId="me", id=message["id"], format="full").execute()
            sender = _get_sender_from_headers(msg_data)
            body = _decode_message_body(msg_data)
            messageObject[message["id"]] = [sender, body]
            print(messageObject)
        return messageObject

    
    except HttpError as error:
        # Try to print HTTP status and structured error content if available
        status = getattr(error.resp, "status", None)
        print(f"An HTTP error occurred. Status: {status}")

        content = None
        try:
            content = error.content.decode("utf-8") if isinstance(error.content, (bytes, bytearray)) else str(error.content)
        except Exception:
            content = str(error)

        try:
            parsed = json.loads(content)
            print("Error details:")
            print(json.dumps(parsed, indent=2))
        except Exception:
            print("Error content:", content)

        print(f"Full exception: {error}")




def _get_sender_from_headers(message):
    """Extract sender email from message headers."""
    payload = message.get("payload", {})
    headers = payload.get("headers", [])
    for header in headers:
        if header.get("name", "").lower() == "from":
            return header.get("value", "[No Sender]")
    return "[No Sender]"





def _decode_message_body(message):
    """Extract and decode the message body from a Gmail message object."""
    try:
        payload = message.get("payload", {})
        
        if "parts" not in payload:
            data = payload.get("body", {}).get("data", "")
            if data:
                decoded = base64.urlsafe_b64decode(data).decode("utf-8")
                # Clean up the text: replace CRLF/LF with spaces, remove extra whitespace
                cleaned = " ".join(decoded.split())
                return cleaned
        else:
            for part in payload.get("parts", []):
                if part.get("mimeType") == "text/plain":
                    data = part.get("body", {}).get("data", "")
                    if data:
                        decoded = base64.urlsafe_b64decode(data).decode("utf-8")
                        # Clean up the text
                        cleaned = " ".join(decoded.split())
                        return cleaned
        return "[No body content]"
    except Exception as e:
        return f"[Error decoding body: {e}]"


























    
if __name__ == "__main__":
    get_emails()