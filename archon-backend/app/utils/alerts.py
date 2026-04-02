"""
Alerts Module — Triggers native OS notifications for critical events.
"""
from plyer import notification
from app.utils.logger import log_error, log_info


def send_notification(title: str, message: str, is_error: bool = False):
    """
    Sends a native Windows/Mac/Linux desktop notification.
    """
    try:
        # Use a built-in icon or leave None for default OS icon
        # For a real deployed app, you'd specify an .ico file path here
        notification.notify(
            title=title,
            message=message,
            app_name="Archon Backup",
            timeout=10,  # Notification stays for 10 seconds
        )
        
        if is_error:
            log_error(f"[ALERT FIRED] {title}: {message}")
        else:
            log_info(f"[ALERT FIRED] {title}: {message}")
            
    except Exception as e:
        log_error(f"[ALERT FAILED] Could not send desktop notification: {e}")
