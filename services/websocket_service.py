# ═══════════════════════════════════════════════════════════════
# 🔄 REAL-TIME SYNC SERVICE (WebSocket)
# ═══════════════════════════════════════════════════════════════

import asyncio
import json
import websockets
from datetime import datetime
from typing import Set, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebSocketService:
    """
    Real-time synchronization service using WebSocket

    Features:
    - Broadcast updates to all connected clients
    - Support for web and PyQt6 clients
    - Real-time notifications
    - Data synchronization

    Usage:
        # Start server
        asyncio.run(WebSocketService.start_server())

        # Broadcast update
        await WebSocketService.broadcast({
            'type': 'class_added',
            'data': {...}
        })
    """

    # Store all connected clients
    connected_clients: Set[websockets.WebSocketServerProtocol] = set()

    # Store client types (web or desktop)
    client_types: Dict[websockets.WebSocketServerProtocol, str] = {}

    @classmethod
    async def register_client(cls, websocket: websockets.WebSocketServerProtocol, client_type: str = "web"):
        """Register a new client connection"""
        cls.connected_clients.add(websocket)
        cls.client_types[websocket] = client_type
        logger.info(f"✅ New {client_type} client connected. Total clients: {len(cls.connected_clients)}")

        # Send welcome message
        await websocket.send(json.dumps({
            'type': 'connection_established',
            'message': 'پەیوەندی بەسەرکەوتوویی دامەزرا',
            'timestamp': datetime.now().isoformat()
        }))

    @classmethod
    async def unregister_client(cls, websocket: websockets.WebSocketServerProtocol):
        """Unregister a client connection"""
        if websocket in cls.connected_clients:
            client_type = cls.client_types.get(websocket, "unknown")
            cls.connected_clients.remove(websocket)
            if websocket in cls.client_types:
                del cls.client_types[websocket]
            logger.info(f"❌ {client_type} client disconnected. Total clients: {len(cls.connected_clients)}")

    @classmethod
    async def broadcast(cls, message: Dict[str, Any], exclude: websockets.WebSocketServerProtocol = None):
        """
        Broadcast message to all connected clients

        Args:
            message: Dictionary containing type and data
            exclude: Optional websocket to exclude from broadcast
        """
        if not cls.connected_clients:
            logger.warning("No clients connected to broadcast to")
            return

        # Add timestamp
        message['timestamp'] = datetime.now().isoformat()

        # Convert to JSON
        json_message = json.dumps(message, ensure_ascii=False)

        # Send to all clients except the excluded one
        disconnected = set()
        for client in cls.connected_clients:
            if client != exclude:
                try:
                    await client.send(json_message)
                except websockets.exceptions.ConnectionClosed:
                    disconnected.add(client)
                except Exception as e:
                    logger.error(f"Error sending to client: {e}")
                    disconnected.add(client)

        # Remove disconnected clients
        for client in disconnected:
            await cls.unregister_client(client)

    @classmethod
    async def broadcast_to_type(cls, message: Dict[str, Any], client_type: str):
        """
        Broadcast message to specific client type only

        Args:
            message: Dictionary containing type and data
            client_type: "web" or "desktop"
        """
        # Add timestamp
        message['timestamp'] = datetime.now().isoformat()

        # Convert to JSON
        json_message = json.dumps(message, ensure_ascii=False)

        # Send to matching clients
        disconnected = set()
        for client in cls.connected_clients:
            if cls.client_types.get(client) == client_type:
                try:
                    await client.send(json_message)
                except websockets.exceptions.ConnectionClosed:
                    disconnected.add(client)
                except Exception as e:
                    logger.error(f"Error sending to client: {e}")
                    disconnected.add(client)

        # Remove disconnected clients
        for client in disconnected:
            await cls.unregister_client(client)

    @classmethod
    async def handle_client(cls, websocket: websockets.WebSocketServerProtocol):
        """Handle individual client connection"""
        try:
            # First message should contain client type
            first_message = await websocket.recv()
            data = json.loads(first_message)

            client_type = data.get('client_type', 'web')
            await cls.register_client(websocket, client_type)

            # Keep connection alive and handle incoming messages
            async for message in websocket:
                try:
                    data = json.loads(message)
                    await cls.handle_message(websocket, data)
                except json.JSONDecodeError:
                    logger.error(f"Invalid JSON received: {message}")
                except Exception as e:
                    logger.error(f"Error handling message: {e}")

        except websockets.exceptions.ConnectionClosed:
            pass
        except Exception as e:
            logger.error(f"Error in client handler: {e}")
        finally:
            await cls.unregister_client(websocket)

    @classmethod
    async def handle_message(cls, websocket: websockets.WebSocketServerProtocol, data: Dict[str, Any]):
        """Handle incoming message from client"""
        message_type = data.get('type')

        if message_type == 'ping':
            # Respond to ping
            await websocket.send(json.dumps({
                'type': 'pong',
                'timestamp': datetime.now().isoformat()
            }))

        elif message_type == 'request_sync':
            # Client requests full data sync
            await cls.send_full_sync(websocket)

        else:
            logger.info(f"Received message type: {message_type}")

    @classmethod
    async def send_full_sync(cls, websocket: websockets.WebSocketServerProtocol):
        """Send full data sync to a specific client"""
        try:
            from database.db_manager import DBManager

            # Get all data
            teachers = DBManager.fetch_all("SELECT * FROM teachers")
            classes = DBManager.fetch_all("SELECT * FROM classes ORDER BY date DESC, start_time DESC LIMIT 100")
            payments = DBManager.fetch_all("SELECT * FROM payments ORDER BY payment_date DESC LIMIT 100")

            # Send sync data
            await websocket.send(json.dumps({
                'type': 'full_sync',
                'data': {
                    'teachers': teachers,
                    'classes': classes,
                    'payments': payments
                },
                'timestamp': datetime.now().isoformat()
            }, ensure_ascii=False))

            logger.info("✅ Full sync sent to client")

        except Exception as e:
            logger.error(f"Error sending full sync: {e}")

    @classmethod
    async def start_server(cls, host: str = "0.0.0.0", port: int = 5001):
        """Start WebSocket server"""
        logger.info(f"🚀 Starting WebSocket server on ws://{host}:{port}")

        async with websockets.serve(cls.handle_client, host, port):
            logger.info(f"✅ WebSocket server is running on ws://{host}:{port}")
            await asyncio.Future()  # Run forever

# ═══════════════════════════════════════════════════════════════
# 📢 BROADCAST HELPERS
# ═══════════════════════════════════════════════════════════════

class SyncBroadcaster:
    """
    Helper class for broadcasting specific events

    Usage:
        # In web/app.py or other services
        import asyncio
        asyncio.create_task(SyncBroadcaster.teacher_added(teacher_data))
    """

    @staticmethod
    async def teacher_added(teacher_data: Dict[str, Any]):
        """Broadcast when a new teacher is added"""
        await WebSocketService.broadcast({
            'type': 'teacher_added',
            'data': teacher_data,
            'message': f"مامۆستای نوێ زیادکرا: {teacher_data.get('name', '')}"
        })

    @staticmethod
    async def teacher_updated(teacher_data: Dict[str, Any]):
        """Broadcast when a teacher is updated"""
        await WebSocketService.broadcast({
            'type': 'teacher_updated',
            'data': teacher_data,
            'message': f"زانیاری مامۆستا نوێکرایەوە: {teacher_data.get('name', '')}"
        })

    @staticmethod
    async def teacher_deleted(teacher_id: int, teacher_name: str):
        """Broadcast when a teacher is deleted"""
        await WebSocketService.broadcast({
            'type': 'teacher_deleted',
            'data': {'teacher_id': teacher_id},
            'message': f"مامۆستا سڕایەوە: {teacher_name}"
        })

    @staticmethod
    async def class_added(class_data: Dict[str, Any]):
        """Broadcast when a new class is booked"""
        await WebSocketService.broadcast({
            'type': 'class_added',
            'data': class_data,
            'message': f"وانەیەکی نوێ تۆمارکرا بۆ {class_data.get('teacher_name', '')}"
        })

    @staticmethod
    async def class_updated(class_data: Dict[str, Any]):
        """Broadcast when a class is updated"""
        await WebSocketService.broadcast({
            'type': 'class_updated',
            'data': class_data,
            'message': "زانیاری وانە نوێکرایەوە"
        })

    @staticmethod
    async def class_cancelled(class_data: Dict[str, Any]):
        """Broadcast when a class is cancelled"""
        await WebSocketService.broadcast({
            'type': 'class_cancelled',
            'data': class_data,
            'message': f"وانە هەڵوەشێنرایەوە بۆ {class_data.get('teacher_name', '')}"
        })

    @staticmethod
    async def payment_added(payment_data: Dict[str, Any]):
        """Broadcast when a payment is recorded"""
        await WebSocketService.broadcast({
            'type': 'payment_added',
            'data': payment_data,
            'message': f"پارەدان تۆمارکرا بۆ {payment_data.get('teacher_name', '')}"
        })

    @staticmethod
    async def settings_updated(settings_data: Dict[str, Any]):
        """Broadcast when settings are updated"""
        await WebSocketService.broadcast({
            'type': 'settings_updated',
            'data': settings_data,
            'message': "رێکخستنەکان نوێکرانەوە"
        })

    @staticmethod
    async def notification_sent(notification_data: Dict[str, Any]):
        """Broadcast when a notification is sent"""
        await WebSocketService.broadcast({
            'type': 'notification_sent',
            'data': notification_data,
            'message': "ئاگەدارکردنەوەیەکی نوێ نێردرا"
        })

    @staticmethod
    async def stats_updated(stats_data: Dict[str, Any]):
        """Broadcast when statistics are updated"""
        await WebSocketService.broadcast({
            'type': 'stats_updated',
            'data': stats_data,
            'message': "ئامارەکان نوێکرانەوە"
        })

# ═══════════════════════════════════════════════════════════════
# 🔌 FLASK-SOCKETIO INTEGRATION (Alternative approach)
# ═══════════════════════════════════════════════════════════════

"""
Alternative: Use Flask-SocketIO for easier integration with Flask app

Install: pip install flask-socketio

Usage in web/app.py:

from flask_socketio import SocketIO, emit

socketio = SocketIO(app, cors_allowed_origins="*")

@socketio.on('connect')
def handle_connect():
    print('✅ Client connected')
    emit('connection_established', {'message': 'پەیوەندی بەسەرکەوتوویی دامەزرا'})

@socketio.on('disconnect')
def handle_disconnect():
    print('❌ Client disconnected')

# Broadcast updates
def broadcast_update(event_type, data):
    socketio.emit(event_type, data)

# Start server
if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000)
"""

# ═══════════════════════════════════════════════════════════════
# 🧪 TESTING
# ═══════════════════════════════════════════════════════════════

async def test_websocket_server():
    """Test the WebSocket server"""
    # Start server in background
    server_task = asyncio.create_task(WebSocketService.start_server())

    # Wait a moment for server to start
    await asyncio.sleep(1)

    # Test broadcasting
    await WebSocketService.broadcast({
        'type': 'test',
        'message': 'تاقیکردنەوەی سیستەم'
    })

    await server_task

if __name__ == "__main__":
    # Run server
    try:
        asyncio.run(WebSocketService.start_server())
    except KeyboardInterrupt:
        logger.info("🛑 WebSocket server stopped")
