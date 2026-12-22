import logging

from django.conf import settings
from django.core.mail import send_mail

from .models import SiteSettings

logger = logging.getLogger(__name__)


def send(to, subject, body):
    """Send one plain-text email. A mail failure never loses the visitor's submission."""
    if not to:
        return False
    try:
        send_mail(subject, body + "\n\nGlobal Career Bureau\n" + settings.SITE_URL, settings.DEFAULT_FROM_EMAIL, [to])
        return True
    except Exception:  # SMTP errors vary by provider
        logger.exception("Email delivery failed: %s", subject)
        return False


def notify_staff(subject, body):
    recipient = settings.STAFF_NOTIFY_EMAIL or SiteSettings.load().contact_email
    return send(recipient, f"[GCB website] {subject}", body)
