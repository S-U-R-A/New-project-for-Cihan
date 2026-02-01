# ═══════════════════════════════════════════════════════════════
# 🔄 WEBSOCKET HELPER FOR FLASK INTEGRATION
# ═══════════════════════════════════════════════════════════════

import asyncio
import threading
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class WebSocketBroadcast:
    """
    Helper class to broadcast WebSocket messages from Flask routes

    Usage:
        # In Flask route
        WebSocketBroadcast.teacher_added(teacher_data)
    """

    _loop = None
    _loop_thread = None

    @classmethod
    def get_event_loop(cls):
        """Get or create the event loop for broadcasting"""
        if cls._loop is None or cls._loop.is_closed():
            # Create a new event loop in a separate thread
            def run_loop():
                cls._loop = asyncio.new_event_loop()
                asyncio.set_event_loop(cls._loop)
                cls._loop.run_forever()

            cls._loop_thread = threading.Thread(target=run_loop, daemon=True)
            cls._loop_thread.start()

            # Wait a moment for loop to start
            import time
            time.sleep(0.1)

        return cls._loop

    @classmethod
    def _broadcast_async(cls, coro):
        """Schedule async coroutine in the event loop"""
        try:
            loop = cls.get_event_loop()
            if loop and not loop.is_closed():
                asyncio.run_coroutine_threadsafe(coro, loop)
        except Exception as e:
            logger.error(f"Error broadcasting: {e}")

    @classmethod
    def teacher_added(cls, teacher_data: Dict[str, Any]):
        """Broadcast when a teacher is added"""
        try:
            from services.websocket_service import SyncBroadcaster
            cls._broadcast_async(SyncBroadcaster.teacher_added(teacher_data))
        except Exception as e:
            logger.error(f"Error broadcasting teacher_added: {e}")

    @classmethod
    def teacher_updated(cls, teacher_data: Dict[str, Any]):
        """Broadcast when a teacher is updated"""
        try:
            from services.websocket_service import SyncBroadcaster
            cls._broadcast_async(SyncBroadcaster.teacher_updated(teacher_data))
        except Exception as e:
            logger.error(f"Error broadcasting teacher_updated: {e}")

    @classmethod
    def teacher_deleted(cls, teacher_id: int, teacher_name: str):
        """Broadcast when a teacher is deleted"""
        try:
            from services.websocket_service import SyncBroadcaster
            cls._broadcast_async(SyncBroadcaster.teacher_deleted(teacher_id, teacher_name))
        except Exception as e:
            logger.error(f"Error broadcasting teacher_deleted: {e}")

    @classmethod
    def class_added(cls, class_data: Dict[str, Any]):
        """Broadcast when a class is booked"""
        try:
            from services.websocket_service import SyncBroadcaster
            cls._broadcast_async(SyncBroadcaster.class_added(class_data))
        except Exception as e:
            logger.error(f"Error broadcasting class_added: {e}")

    @classmethod
    def class_updated(cls, class_data: Dict[str, Any]):
        """Broadcast when a class is updated"""
        try:
            from services.websocket_service import SyncBroadcaster
            cls._broadcast_async(SyncBroadcaster.class_updated(class_data))
        except Exception as e:
            logger.error(f"Error broadcasting class_updated: {e}")

    @classmethod
    def class_cancelled(cls, class_data: Dict[str, Any]):
        """Broadcast when a class is cancelled"""
        try:
            from services.websocket_service import SyncBroadcaster
            cls._broadcast_async(SyncBroadcaster.class_cancelled(class_data))
        except Exception as e:
            logger.error(f"Error broadcasting class_cancelled: {e}")

    @classmethod
    def payment_added(cls, payment_data: Dict[str, Any]):
        """Broadcast when a payment is recorded"""
        try:
            from services.websocket_service import SyncBroadcaster
            cls._broadcast_async(SyncBroadcaster.payment_added(payment_data))
        except Exception as e:
            logger.error(f"Error broadcasting payment_added: {e}")

    @classmethod
    def settings_updated(cls, settings_data: Dict[str, Any]):
        """Broadcast when settings are updated"""
        try:
            from services.websocket_service import SyncBroadcaster
            cls._broadcast_async(SyncBroadcaster.settings_updated(settings_data))
        except Exception as e:
            logger.error(f"Error broadcasting settings_updated: {e}")

    @classmethod
    def stats_updated(cls, stats_data: Dict[str, Any]):
        """Broadcast when statistics are updated"""
        try:
            from services.websocket_service import SyncBroadcaster
            cls._broadcast_async(SyncBroadcaster.stats_updated(stats_data))
        except Exception as e:
            logger.error(f"Error broadcasting stats_updated: {e}")

# ═══════════════════════════════════════════════════════════════
# 📝 USAGE EXAMPLES
# ═══════════════════════════════════════════════════════════════

"""
Example usage in Flask routes:

from services.websocket_helper import WebSocketBroadcast

@app.route('/admin/api/add-teacher', methods=['POST'])
@admin_required
def admin_add_teacher():
    data = request.json

    # Add teacher to database
    teacher = add_teacher_to_db(data)

    # Broadcast to all connected clients
    WebSocketBroadcast.teacher_added({
        'id': teacher['id'],
        'name': teacher['name'],
        'phone': teacher['phone'],
        'email': teacher.get('email'),
        'subject': teacher.get('subject'),
        'hourly_rate': teacher['hourly_rate']
    })

    return jsonify({'success': True, 'teacher_id': teacher['id']})


@app.route('/admin/api/add-class', methods=['POST'])
@admin_required
def admin_add_class():
    data = request.json

    # Add class to database
    class_data = add_class_to_db(data)

    # Broadcast to all connected clients
    WebSocketBroadcast.class_added({
        'id': class_data['id'],
        'teacher_id': class_data['teacher_id'],
        'teacher_name': class_data['teacher_name'],
        'date': class_data['date'],
        'start_time': class_data['start_time'],
        'end_time': class_data['end_time'],
        'fee': class_data['fee']
    })

    return jsonify({'success': True, 'class_id': class_data['id']})


@app.route('/admin/api/add-payment', methods=['POST'])
@admin_required
def admin_add_payment():
    data = request.json

    # Add payment to database
    payment = add_payment_to_db(data)

    # Broadcast to all connected clients
    WebSocketBroadcast.payment_added({
        'id': payment['id'],
        'teacher_id': payment['teacher_id'],
        'teacher_name': payment['teacher_name'],
        'amount': payment['amount'],
        'payment_method': payment['payment_method']
    })

    return jsonify({'success': True, 'payment_id': payment['id']})
"""
