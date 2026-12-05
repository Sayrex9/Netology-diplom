from typing import Type

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.db.models.signals import post_save
from django.dispatch import receiver, Signal
from django_rest_passwordreset.signals import reset_password_token_created
from backend.tasks import send_email

from backend.models import ConfirmEmailToken, User

new_user_registered = Signal()
new_order = Signal()


@receiver(reset_password_token_created)
def password_reset_token_created(sender, instance, reset_password_token, **kwargs):
    """
    Отправляем письмо с токеном для сброса пароля (в фоне через Celery)
    """
    send_email.delay(
        subject=f"Password Reset Token for {reset_password_token.user}",
        message=reset_password_token.key,
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[reset_password_token.user.email]
    )


@receiver(post_save, sender=User)
def new_user_registered_signal(sender: Type[User], instance: User, created: bool, **kwargs):
    """
    Отправляем письмо с подтверждением почты (в фоне через Celery)
    """
    if created and not instance.is_active:
        token, _ = ConfirmEmailToken.objects.get_or_create(user_id=instance.pk)

        send_email.delay(
            subject=f"Подтверждение регистрации для {instance.email}",
            message=f"Ваш код подтверждения: {token.key}",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[instance.email]
        )


@receiver(new_order)
def new_order_signal(user_id, **kwargs):
    """
    Отправляем письмо при изменении статуса заказа (в фоне через Celery)
    """
    user = User.objects.get(id=user_id)

    send_email.delay(
        subject="Обновление статуса заказа",
        message="Заказ сформирован",
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[user.email]
    )
