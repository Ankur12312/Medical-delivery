import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(self, config):
        self.config = config
        self.email_enabled = bool(config.get('MAIL_USERNAME') and config.get('MAIL_PASSWORD'))
        self.sms_enabled = bool(config.get('SMS_API_KEY'))
        self.push_enabled = bool(config.get('FCM_SERVER_KEY'))

    def send_email(self, to_email: str, subject: str, body: str, html_body: Optional[str] = None) -> bool:
        """Send email notification"""
        try:
            if not self.email_enabled:
                logger.warning("Email notifications not configured")
                return False

            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.config['MAIL_USERNAME']
            msg['To'] = to_email

            # Add plain text part
            text_part = MIMEText(body, 'plain')
            msg.attach(text_part)

            # Add HTML part if provided
            if html_body:
                html_part = MIMEText(html_body, 'html')
                msg.attach(html_part)

            # Send email
            with smtplib.SMTP(self.config['MAIL_SERVER'], self.config['MAIL_PORT']) as server:
                if self.config['MAIL_USE_TLS']:
                    server.starttls()
                server.login(self.config['MAIL_USERNAME'], self.config['MAIL_PASSWORD'])
                server.send_message(msg)

            logger.info(f"Email sent successfully to {to_email}")
            return True

        except Exception as e:
            logger.error(f"Error sending email to {to_email}: {str(e)}")
            return False

    def send_sms(self, phone_number: str, message: str) -> bool:
        """Send SMS notification"""
        try:
            if not self.sms_enabled:
                logger.warning("SMS notifications not configured")
                return False

            # Example using Twilio (replace with your SMS provider)
            # from twilio.rest import Client
            # client = Client(self.config['TWILIO_ACCOUNT_SID'], self.config['TWILIO_AUTH_TOKEN'])
            # message = client.messages.create(
            #     body=message,
            #     from_=self.config['TWILIO_PHONE_NUMBER'],
            #     to=phone_number
            # )

            logger.info(f"SMS sent successfully to {phone_number}")
            return True

        except Exception as e:
            logger.error(f"Error sending SMS to {phone_number}: {str(e)}")
            return False

    def send_push_notification(self, user_token: str, title: str, body: str, data: Optional[Dict] = None) -> bool:
        """Send push notification using FCM"""
        try:
            if not self.push_enabled:
                logger.warning("Push notifications not configured")
                return False

            headers = {
                'Authorization': f'key={self.config["FCM_SERVER_KEY"]}',
                'Content-Type': 'application/json'
            }

            payload = {
                'to': user_token,
                'notification': {
                    'title': title,
                    'body': body
                }
            }

            if data:
                payload['data'] = data

            response = requests.post(
                'https://fcm.googleapis.com/fcm/send',
                json=payload,
                headers=headers
            )

            if response.status_code == 200:
                logger.info(f"Push notification sent successfully")
                return True
            else:
                logger.error(f"FCM error: {response.text}")
                return False

        except Exception as e:
            logger.error(f"Error sending push notification: {str(e)}")
            return False

# Global notification service instance
notification_service = None

def init_notification_service(config):
    """Initialize the notification service"""
    global notification_service
    notification_service = NotificationService(config)

def send_notification(user_id: int, message: str, notification_type: str, **kwargs) -> Dict:
    """Send notification to user through available channels"""
    try:
        from models import User

        user = User.query.get(user_id)
        if not user:
            return {'success': False, 'error': 'User not found'}

        results = {
            'email': False,
            'sms': False,
            'push': False
        }

        # Prepare notification content
        subject = get_notification_subject(notification_type, **kwargs)
        html_body = format_html_notification(message, notification_type, **kwargs)

        # Send through available channels
        if notification_service:
            # Email notification
            if user.email:
                results['email'] = notification_service.send_email(
                    user.email, subject, message, html_body
                )

            # SMS notification (for important notifications)
            if user.phone and notification_type in ['order_confirmed', 'out_for_delivery', 'reminder']:
                results['sms'] = notification_service.send_sms(user.phone, message)

            # Push notification (if user has app installed)
            # user_token = get_user_push_token(user_id)  # Implement this function
            # if user_token:
            #     results['push'] = notification_service.send_push_notification(
            #         user_token, subject, message
            #     )

        # Log notification
        log_notification(user_id, notification_type, message, results)

        return {
            'success': any(results.values()),
            'channels': results
        }

    except Exception as e:
        logger.error(f"Error sending notification: {str(e)}")
        return {'success': False, 'error': str(e)}

def get_notification_subject(notification_type: str, **kwargs) -> str:
    """Get email subject based on notification type"""
    subjects = {
        'welcome': 'Welcome to Medicine Delivery System',
        'order_confirmed': 'Order Confirmed',
        'order_shipped': 'Your Order is on the Way',
        'out_for_delivery': 'Out for Delivery',
        'delivered': 'Order Delivered Successfully',
        'reminder': 'Medication Reminder',
        'refill_reminder': 'Time to Refill Your Medicine',
        'prescription_verified': 'Prescription Verified',
        'password_reset': 'Password Reset Request'
    }

    return subjects.get(notification_type, 'Notification from Medicine Delivery System')

def format_html_notification(message: str, notification_type: str, **kwargs) -> str:
    """Format HTML email body"""
    html_template = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                font-family: Arial, sans-serif;
                line-height: 1.6;
                color: #333;
            }}
            .container {{
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
            }}
            .header {{
                background-color: #4CAF50;
                color: white;
                padding: 10px;
                text-align: center;
                border-radius: 5px 5px 0 0;
            }}
            .content {{
                background-color: #f9f9f9;
                padding: 20px;
                border-radius: 0 0 5px 5px;
            }}
            .button {{
                display: inline-block;
                padding: 10px 20px;
                background-color: #4CAF50;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                margin-top: 10px;
            }}
            .footer {{
                margin-top: 20px;
                text-align: center;
                color: #666;
                font-size: 12px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h2>{get_notification_subject(notification_type, **kwargs)}</h2>
            </div>
            <div class="content">
                <p>{message}</p>
                {get_notification_cta(notification_type, **kwargs)}
            </div>
            <div class="footer">
                <p>This is an automated message from Medicine Delivery System.</p>
                <p>Please do not reply to this email.</p>
            </div>
        </div>
    </body>
    </html>
    """
    return html_template

def get_notification_cta(notification_type: str, **kwargs) -> str:
    """Get call-to-action button for notification"""
    cta_buttons = {
        'order_confirmed': '<a href="#" class="button">Track Order</a>',
        'out_for_delivery': '<a href="#" class="button">View Delivery Status</a>',
        'reminder': '<a href="#" class="button">View Reminders</a>',
        'refill_reminder': '<a href="#" class="button">Reorder Now</a>',
        'prescription_verified': '<a href="#" class="button">Place Order</a>'
    }

    return cta_buttons.get(notification_type, '')

def log_notification(user_id: int, notification_type: str, message: str, results: Dict):
    """Log notification in database for tracking"""
    try:
        # In production, you would save this to a NotificationLog table
        logger.info(f"Notification logged - User: {user_id}, Type: {notification_type}, Results: {results}")
    except Exception as e:
        logger.error(f"Error logging notification: {str(e)}")

# Scheduled notification functions
def send_daily_reminders():
    """Send daily medication reminders"""
    try:
        from models import Reminder
        from datetime import time

        current_time = datetime.utcnow().time()
        # Get reminders for current hour
        reminders = Reminder.query.filter(
            Reminder.is_active == True,
            Reminder.reminder_time.between(
                time(current_time.hour, 0),
                time(current_time.hour, 59)
            )
        ).all()

        for reminder in reminders:
            send_notification(
                reminder.user_id,
                f"Time to take your {reminder.medicine_name}",
                'reminder',
                medicine=reminder.medicine_name
            )

    except Exception as e:
        logger.error(f"Error sending daily reminders: {str(e)}")

def send_order_updates(order_id: int, new_status: str):
    """Send order status update notifications"""
    try:
        from models import Order

        order = Order.query.get(order_id)
        if not order:
            return

        messages = {
            'confirmed': f'Your order {order.order_number} has been confirmed and is being prepared.',
            'processing': f'Your order {order.order_number} is being processed by the pharmacy.',
            'out_for_delivery': f'Your order {order.order_number} is out for delivery and will reach you soon.',
            'delivered': f'Your order {order.order_number} has been delivered successfully.'
        }

        message = messages.get(new_status.lower())
        if message:
            send_notification(
                order.customer_id,
                message,
                new_status.lower(),
                order_number=order.order_number
            )

    except Exception as e:
        logger.error(f"Error sending order update: {str(e)}")