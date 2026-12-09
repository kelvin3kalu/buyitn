
# from django.contrib.auth.models import User
# from django.db.models.signals import post_save
# from django.contrib.auth.signals import user_logged_in
# from django.dispatch import receiver
# from django.core.mail import send_mail
# from django.conf import settings


# # Welcome email on account creation
# @receiver(post_save, sender=User)
# def send_welcome_email(sender, instance, created, **kwargs):
#     if created:
#         subject = 'Welcome to BuyIt'
#         message = f"Welcome {instance.username}, thank you for joining BuyIt!"
#         recipient_list = [instance.email]

#         send_mail(
#             subject,
#             message,
#             settings.EMAIL_HOST_USER,
#             recipient_list,
#             fail_silently=True,
#         )


# # Login notification email
# @receiver(user_logged_in)
# def send_login_email(sender, request, user, **kwargs):
#     subject = 'Login Notification'
#     message = f"Hello {user.username}, you just logged into your BuyIt account."

#     send_mail(
#         subject,
#         message,
#         settings.EMAIL_HOST_USER,
#         [user.email],
#         fail_silently=True,
#     )


import logging

import resend
from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth.signals import user_logged_in
from django.db.models.signals import post_save
from django.dispatch import receiver

logger = logging.getLogger(__name__)


def send_email(to, subject, html):
    """Send through Resend. A failure is logged and never crashes the page."""
    try:
        resend.api_key = settings.RESEND_API_KEY
        resend.Emails.send({
            "from": settings.DEFAULT_FROM_EMAIL,
            "to": [to],
            "subject": subject,
            "html": html,
        })
    except Exception:
        logger.exception("Email to %s failed", to)


@receiver(post_save, sender=User)
def send_welcome_email(sender, instance, created, **kwargs):
    if created and instance.email:
        send_email(
            instance.email,
            "Welcome to BuyIt",
            f"<p>Welcome {instance.username}, thank you for joining BuyIt!</p>",
        )


@receiver(user_logged_in)
def send_login_email(sender, request, user, **kwargs):
    if user.email:
        send_email(
            user.email,
            "Login Notification",
            f"<p>Hello {user.username}, you just logged into your BuyIt account.</p>",
        )