# This file will classify emails using a pre-trained Naive Bayes model
# It will also resend to email addresses based on classification the labels


from gmail_api import get_emails, initialize_gmail_service
from preprocessing import preprocess
import joblib
import base64
from email.message import EmailMessage
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

model = joblib.load("bayes_model.joblib")

def classify_emails():
    messages = get_emails()
    Categories = {}
    for key, value in messages.items():
        # Extract the email body text
        email_body = value[1]
        sender = value[0]
        email_address = sender[sender.find("<")+1:sender.find(">")]
        clean_text = preprocess(email_body)
        Categories[key] = [model.predict([clean_text])[0], email_address]
    return Categories


def gmail_send_email(categories):
    """Send automated reply emails based on classified categories.
    
    Args:
        categories: Dict with structure {message_id: [category, email_address]}
    
    Returns:
        List of sent message objects
    """
    sent_messages = []
    
    try:
        # Use the same service initialization as gmail_api.py
        service = initialize_gmail_service()

        for message_id, (category, email_address) in categories.items():
            # Create response message
            response_text = f"Thank you for your ticket, it has been classified as {category}. This is referred to as ticket number {message_id}"
            
            message = EmailMessage()
            message.set_content(response_text)
            message["To"] = email_address
            message["From"] = "simpletasks77@gmail.com"
            message["Subject"] = f"Ticket {message_id} - {category}"
            
            # Encode message
            encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            send_message = {"raw": encoded_message}
            
            # Send email
            sent = (
                service.users()
                .messages()
                .send(userId="me", body=send_message)
                .execute()
            )
            
            sent_messages.append(sent)
            print(f'Email sent to {email_address}')
            print(f'  Category: {category}')
            print(f'  Ticket ID: {message_id}\n')

    except HttpError as error:
        print(f"An error occurred: {error}")

    return sent_messages

if __name__ == "__main__":
    categories = classify_emails()
    print("=== CLASSIFIED EMAILS ===")
    for msg_id, (category, email) in categories.items():
        print(f"ID: {msg_id} | Category: {category} | Email: {email}")
    print("\n=== SENDING REPLIES ===")
    gmail_send_email(categories)
