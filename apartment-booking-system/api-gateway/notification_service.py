import os
import json
import pika
import smtplib
from email.mime.text import MIMEText
from twilio.rest import Client
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# LLM Config
LLM_API_URL = os.getenv("LLM_API_URL")
LLM_ACCESS_TOKEN = os.getenv("LLM_ACCESS_TOKEN")

def generate_message(booking):
    """Generate a personalized message using your LLM."""
    prompt = f"Generate a friendly booking confirmation message for this booking:\n{booking}"
    headers = {
        "Authorization": f"Bearer {LLM_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {"prompt": prompt, "max_tokens": 200}

    response = requests.post(LLM_API_URL, headers=headers, json=payload)
    response.raise_for_status()
    data = response.json()
    return data.get("text", "Your booking is confirmed!")

def send_email(to_email, subject, body):
    """Send email via SMTP."""
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = os.getenv("EMAIL_USER")
    msg['To'] = to_email

    with smtplib.SMTP(os.getenv("EMAIL_HOST"), int(os.getenv("EMAIL_PORT"))) as server:
        server.starttls()
        server.login(os.getenv("EMAIL_USER"), os.getenv("EMAIL_PASS"))
        server.send_message(msg)
    print(f"Email sent to {to_email}")

def send_sms(to_number, body):
    """Send SMS via Twilio."""
    client = Client(os.getenv("TWILIO_SID"), os.getenv("TWILIO_AUTH_TOKEN"))
    message = client.messages.create(
        body=body,
        from_=os.getenv("TWILIO_FROM"),
        to=to_number
    )
    print(f"SMS sent to {to_number}: {message.sid}")

def callback(ch, method, properties, body):
    """RabbitMQ callback for processing bookings."""
    booking = json.loads(body)
    print("Received booking:", booking)

    message_text = generate_message(booking)

    if 'email' in booking:
        send_email(booking['email'], "Booking Confirmation", message_text)
    if 'phone' in booking:
        send_sms(booking['phone'], message_text)

    ch.basic_ack(delivery_tag=method.delivery_tag)

def main():
    """Start the notification service."""
    url = os.getenv("RABBITMQ_URL")
    params = pika.URLParameters(url)
    connection = pika.BlockingConnection(params)
    channel = connection.channel()

    channel.queue_declare(queue='booking_queue', durable=True)
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue='booking_queue', on_message_callback=callback)

    print("Notification service running. Waiting for messages...")
    channel.start_consuming()

if __name__ == "__main__":
    main()
