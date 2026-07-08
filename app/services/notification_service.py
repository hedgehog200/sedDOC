from flask import current_app, render_template
from threading import Thread


class NotificationService:

    _notifications = []

    @classmethod
    def notify(cls, user, subject, message):
        cls._notifications.append({
            'user_id': user.id,
            'user_email': user.email,
            'subject': subject,
            'message': message,
        })

        if current_app.config.get('MAIL_USERNAME'):
            cls._send_email_async(user.email, subject, message)

    @classmethod
    def get_notifications(cls, user_id):
        return [n for n in cls._notifications if n['user_id'] == user_id]

    @classmethod
    def clear_notifications(cls, user_id):
        cls._notifications[:] = [n for n in cls._notifications if n['user_id'] != user_id]

    @classmethod
    def _send_email_async(cls, to_email, subject, message):
        def send():
            try:
                from flask_mail import Message
                from app import mail
                msg = Message(
                    subject=subject,
                    recipients=[to_email],
                    body=message,
                )
                mail.send(msg)
            except Exception as e:
                current_app.logger.error(f'Failed to send email: {e}')

        Thread(target=send, daemon=True).start()
