from celery import shared_task
from django.core.mail import EmailMultiAlternatives


@shared_task
def send_email(subject, message, from_email, recipient_list):
    """
    Фоновая задача для отправки email.
    В тестовом режиме (console backend) письма выводятся в консоль.
    """
    try:
        email = EmailMultiAlternatives(
            subject=subject,
            body=message,
            from_email=from_email,
            to=recipient_list
        )
        email.send()
        return f"Email sent to {recipient_list}"
    except Exception as e:
        return f"Error sending email: {str(e)}"
