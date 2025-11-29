import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def send_email(to_address: str, subject: str, html_content: str, from_address: str = 'no-reply@vparking.local'):
    """Send an email via local MailHog SMTP server.

    Args:
        to_address: Recipient email address.
        subject: Email subject.
        html_content: HTML body of the email.
        from_address: Sender email address.
    """
    # MailHog runs SMTP on localhost:1025 by default
    smtp_host = 'localhost'
    smtp_port = 1025

    msg = MIMEMultipart('alternative')
    msg['Subject'] = subject
    msg['From'] = from_address
    msg['To'] = to_address

    part = MIMEText(html_content, 'html')
    msg.attach(part)

    try:
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.sendmail(from_address, [to_address], msg.as_string())
        print(f"Email sent to {to_address} with subject '{subject}'")
    except Exception as e:
        print(f"Failed to send email to {to_address}: {e}")
