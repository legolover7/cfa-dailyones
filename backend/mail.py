from email.mime.text import MIMEText
from os import environ as env
import smtplib

def send_email(subject: str, body: str, recipients: list[str]) -> None:
    """Send an email using the parameters to the provided sender from the ENV's email address"""
    sender: str = env.get("EMAIL_SENDER") #type: ignore
    password: str = env.get("EMAIL_PASSWORD") #type: ignore
    
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = sender
    msg['To'] = ', '.join(recipients)

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp_server:
       smtp_server.login(sender, password)
       smtp_server.sendmail(sender, recipients, msg.as_string())