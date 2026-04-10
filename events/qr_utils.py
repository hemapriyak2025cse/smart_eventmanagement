import os
import qrcode
from django.conf import settings

QR_DIR = os.path.join(settings.MEDIA_ROOT, "qrcodes")
os.makedirs(QR_DIR, exist_ok=True)


def generate_qr(ticket_uid: str) -> str:
    filepath = os.path.join(QR_DIR, f"{ticket_uid}.png")
    if not os.path.exists(filepath):
        qrcode.make(ticket_uid).save(filepath)
    return filepath
