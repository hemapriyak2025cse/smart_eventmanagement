from django.core.mail import send_mail
from django.conf import settings


def send_booking_confirmation(to_email, user_name, event_title,
                               event_date, event_time, venue, ticket_uid):
    if not settings.EMAIL_HOST_USER:
        print("[Email] SMTP credentials not set. Skipping email.")
        return False
    body = f"""
    <html><body>
    <h2>Hello {user_name},</h2>
    <p>Your ticket for <strong>{event_title}</strong> has been confirmed!</p>
    <table>
      <tr><td><b>Date:</b></td><td>{event_date}</td></tr>
      <tr><td><b>Time:</b></td><td>{event_time}</td></tr>
      <tr><td><b>Venue:</b></td><td>{venue}</td></tr>
      <tr><td><b>Ticket ID:</b></td><td><code>{ticket_uid}</code></td></tr>
    </table>
    <p>Present your QR code at the entrance. See you there! 🎉</p>
    </body></html>
    """
    try:
        send_mail(f"🎟️ Ticket Confirmed: {event_title}", "", settings.EMAIL_HOST_USER,
                  [to_email], html_message=body, fail_silently=False)
        return True
    except Exception as e:
        print(f"[Email] Failed: {e}")
        return False
