from celery import Celery
from celery.schedules import crontab
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

# Initialize Celery
celery_app = Celery('medicine_delivery')

# Configure Celery
celery_app.conf.update(
    broker_url='redis://localhost:6379/0',
    result_backend='redis://localhost:6379/0',
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    beat_schedule={
        # Check reminders every minute
        'check-reminders': {
            'task': 'celery_app.check_and_send_reminders',
            'schedule': crontab(minute='*'),
        },
        # Clean up old prescriptions every day at midnight
        'cleanup-old-prescriptions': {
            'task': 'celery_app.cleanup_old_prescriptions',
            'schedule': crontab(hour=0, minute=0),
        },
        # Update order status every 5 minutes
        'update-order-status': {
            'task': 'celery_app.update_order_statuses',
            'schedule': crontab(minute='*/5'),
        },
    }
)

@celery_app.task
def send_reminder(reminder_id: int):
    """Send a medication reminder to user"""
    try:
        from models import db, Reminder
        from notifications import send_notification

        reminder = Reminder.query.get(reminder_id)
        if not reminder or not reminder.is_active:
            return {'status': 'skipped', 'reason': 'Reminder not found or inactive'}

        # Check if reminder is still valid
        current_date = datetime.utcnow().date()
        if reminder.end_date and current_date > reminder.end_date:
            reminder.is_active = False
            db.session.commit()
            return {'status': 'expired', 'reminder_id': reminder_id}

        # Prepare notification message
        message = reminder.message or f"Time to take your {reminder.medicine_name}"

        # Send notification (email, SMS, push notification)
        notification_result = send_notification(
            user_id=reminder.user_id,
            message=message,
            notification_type='reminder',
            reminder_type=reminder.reminder_type.value
        )

        # Log the reminder
        logger.info(f"Reminder sent for user {reminder.user_id}: {message}")

        return {
            'status': 'sent',
            'reminder_id': reminder_id,
            'user_id': reminder.user_id,
            'message': message,
            'notification_result': notification_result
        }

    except Exception as e:
        logger.error(f"Error sending reminder {reminder_id}: {str(e)}")
        return {'status': 'error', 'error': str(e)}

@celery_app.task
def check_and_send_reminders():
    """Check and send all due reminders"""
    try:
        from models import db, Reminder
        from datetime import time

        current_time = datetime.utcnow().time()
        current_date = datetime.utcnow().date()

        # Get all active reminders for current time (within 1 minute window)
        time_window_start = (datetime.combine(current_date, current_time) - timedelta(minutes=1)).time()
        time_window_end = (datetime.combine(current_date, current_time) + timedelta(minutes=1)).time()

        reminders = Reminder.query.filter(
            Reminder.is_active == True,
            Reminder.reminder_time >= time_window_start,
            Reminder.reminder_time <= time_window_end
        ).all()

        results = []
        for reminder in reminders:
            # Check frequency
            should_send = False

            if reminder.frequency == 'daily':
                should_send = True
            elif reminder.frequency == 'weekly':
                # Check if today is in days_of_week
                if reminder.days_of_week:
                    current_day = datetime.utcnow().weekday()
                    should_send = current_day in reminder.days_of_week

            if should_send:
                result = send_reminder.delay(reminder.id)
                results.append(result.id)

        return {
            'status': 'completed',
            'reminders_processed': len(results),
            'task_ids': results
        }

    except Exception as e:
        logger.error(f"Error checking reminders: {str(e)}")
        return {'status': 'error', 'error': str(e)}

@celery_app.task
def schedule_reminder(reminder_id: int):
    """Schedule a reminder for future execution"""
    try:
        from models import db, Reminder

        reminder = Reminder.query.get(reminder_id)
        if not reminder:
            return {'status': 'error', 'error': 'Reminder not found'}

        # Calculate next execution time
        now = datetime.utcnow()
        reminder_datetime = datetime.combine(now.date(), reminder.reminder_time)

        if reminder_datetime <= now:
            # If time has passed for today, schedule for tomorrow
            reminder_datetime += timedelta(days=1)

        # Schedule the task
        send_reminder.apply_async(
            args=[reminder_id],
            eta=reminder_datetime
        )

        return {
            'status': 'scheduled',
            'reminder_id': reminder_id,
            'scheduled_for': reminder_datetime.isoformat()
        }

    except Exception as e:
        logger.error(f"Error scheduling reminder {reminder_id}: {str(e)}")
        return {'status': 'error', 'error': str(e)}

@celery_app.task
def process_prescription_ocr(prescription_id: int):
    """Process prescription OCR in background"""
    try:
        from models import db, Prescription, PrescriptionMedicine
        from ocr_module import PrescriptionOCR

        prescription = Prescription.query.get(prescription_id)
        if not prescription:
            return {'status': 'error', 'error': 'Prescription not found'}

        # Initialize OCR
        ocr = PrescriptionOCR()

        # Process prescription
        result = ocr.process_prescription(prescription.image_path)

        if result['success']:
            # Update prescription
            prescription.ocr_text = result['extracted_text']
            prescription.doctor_name = result['doctor_info'].get('doctor_name')
            prescription.doctor_registration = result['doctor_info'].get('registration')
            prescription.hospital_name = result['doctor_info'].get('hospital')

            # Save medicines
            for med in result['medicines']:
                prescription_medicine = PrescriptionMedicine(
                    prescription_id=prescription.id,
                    medicine_name=med.get('name', ''),
                    dosage=med.get('dosage', ''),
                    frequency=med.get('frequency', ''),
                    duration=med.get('duration', ''),
                    quantity=med.get('quantity', 1),
                    extracted_by_ocr=True
                )
                db.session.add(prescription_medicine)

            # Validate and verify
            validation = ocr.validate_prescription(result)
            prescription.is_verified = validation['is_valid']

            db.session.commit()

            return {
                'status': 'success',
                'prescription_id': prescription_id,
                'medicines_found': len(result['medicines']),
                'is_verified': validation['is_valid']
            }
        else:
            return {
                'status': 'error',
                'prescription_id': prescription_id,
                'error': result.get('error', 'OCR processing failed')
            }

    except Exception as e:
        logger.error(f"Error processing prescription OCR {prescription_id}: {str(e)}")
        db.session.rollback()
        return {'status': 'error', 'error': str(e)}

@celery_app.task
def update_order_statuses():
    """Update order statuses based on estimated delivery times"""
    try:
        from models import db, Order, OrderStatus

        # Get all pending and processing orders
        orders = Order.query.filter(
            Order.status.in_([OrderStatus.PENDING, OrderStatus.PROCESSING, OrderStatus.OUT_FOR_DELIVERY])
        ).all()

        updated_count = 0
        for order in orders:
            # Auto-update status based on time
            if order.status == OrderStatus.PENDING:
                # If order is more than 30 minutes old, mark as confirmed
                if (datetime.utcnow() - order.created_at).seconds > 1800:
                    order.status = OrderStatus.CONFIRMED
                    updated_count += 1

            elif order.status == OrderStatus.CONFIRMED:
                # If order is more than 1 hour old, mark as processing
                if (datetime.utcnow() - order.created_at).seconds > 3600:
                    order.status = OrderStatus.PROCESSING
                    updated_count += 1

            elif order.status == OrderStatus.OUT_FOR_DELIVERY:
                # Check if estimated delivery time has passed
                if order.estimated_delivery and datetime.utcnow() > order.estimated_delivery:
                    # In real scenario, this would be updated by delivery partner
                    pass

        db.session.commit()

        return {
            'status': 'completed',
            'orders_checked': len(orders),
            'orders_updated': updated_count
        }

    except Exception as e:
        logger.error(f"Error updating order statuses: {str(e)}")
        db.session.rollback()
        return {'status': 'error', 'error': str(e)}

@celery_app.task
def cleanup_old_prescriptions():
    """Clean up old unverified prescriptions and their images"""
    try:
        from models import db, Prescription
        import os

        # Get prescriptions older than 30 days that are unverified
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        old_prescriptions = Prescription.query.filter(
            Prescription.created_at < cutoff_date,
            Prescription.is_verified == False
        ).all()

        deleted_count = 0
        for prescription in old_prescriptions:
            # Delete image file if exists
            if prescription.image_path and os.path.exists(prescription.image_path):
                try:
                    os.remove(prescription.image_path)
                except Exception as e:
                    logger.error(f"Error deleting file {prescription.image_path}: {str(e)}")

            # Delete prescription record
            db.session.delete(prescription)
            deleted_count += 1

        db.session.commit()

        return {
            'status': 'completed',
            'prescriptions_deleted': deleted_count
        }

    except Exception as e:
        logger.error(f"Error cleaning up prescriptions: {str(e)}")
        db.session.rollback()
        return {'status': 'error', 'error': str(e)}

@celery_app.task
def send_refill_reminder(user_id: int, medicine_name: str, last_order_date: str):
    """Send refill reminder for medicines"""
    try:
        from notifications import send_notification

        message = f"It's time to refill your {medicine_name}. Your last order was on {last_order_date}."

        notification_result = send_notification(
            user_id=user_id,
            message=message,
            notification_type='refill_reminder'
        )

        return {
            'status': 'sent',
            'user_id': user_id,
            'medicine': medicine_name,
            'notification_result': notification_result
        }

    except Exception as e:
        logger.error(f"Error sending refill reminder: {str(e)}")
        return {'status': 'error', 'error': str(e)}