# ═══════════════════════════════════════════════════════════════
# 🔄 WEBSOCKET CLIENT FOR PYQT6
# ═══════════════════════════════════════════════════════════════

import asyncio
import json
import websockets
from PyQt6.QtCore import QThread, pyqtSignal
import logging

logger = logging.getLogger(__name__)

class WebSocketClient(QThread):
    """
    WebSocket client for PyQt6 desktop application

    Signals:
        connected: Emitted when connected to server
        disconnected: Emitted when disconnected from server
        teacher_added: Emitted when a teacher is added
        teacher_updated: Emitted when a teacher is updated
        teacher_deleted: Emitted when a teacher is deleted
        class_added: Emitted when a class is booked
        class_updated: Emitted when a class is updated
        class_cancelled: Emitted when a class is cancelled
        payment_added: Emitted when a payment is recorded
        settings_updated: Emitted when settings are updated
        stats_updated: Emitted when statistics are updated
        full_sync: Emitted when full data sync is received
    """

    # Define signals
    connected = pyqtSignal()
    disconnected = pyqtSignal()
    teacher_added = pyqtSignal(dict)
    teacher_updated = pyqtSignal(dict)
    teacher_deleted = pyqtSignal(dict)
    class_added = pyqtSignal(dict)
    class_updated = pyqtSignal(dict)
    class_cancelled = pyqtSignal(dict)
    payment_added = pyqtSignal(dict)
    settings_updated = pyqtSignal(dict)
    stats_updated = pyqtSignal(dict)
    full_sync = pyqtSignal(dict)
    message_received = pyqtSignal(str, dict)  # (type, data)

    def __init__(self, url='ws://localhost:5001', parent=None):
        super().__init__(parent)
        self.url = url
        self.running = True
        self.ws = None
        self.reconnect_delay = 3  # seconds

    async def connect_to_server(self):
        """Connect to WebSocket server and handle messages"""
        while self.running:
            try:
                logger.info(f'🔄 Connecting to WebSocket server: {self.url}')

                async with websockets.connect(self.url) as websocket:
                    self.ws = websocket
                    logger.info('✅ WebSocket connected')
                    self.connected.emit()

                    # Send client type
                    await websocket.send(json.dumps({
                        'client_type': 'desktop'
                    }))

                    # Listen for messages
                    async for message in websocket:
                        if not self.running:
                            break

                        try:
                            data = json.loads(message)
                            self.handle_message(data)
                        except json.JSONDecodeError as e:
                            logger.error(f'❌ Error parsing message: {e}')
                        except Exception as e:
                            logger.error(f'❌ Error handling message: {e}')

            except websockets.exceptions.ConnectionClosed:
                logger.warning('⚠️ WebSocket connection closed')
                self.disconnected.emit()

            except Exception as e:
                logger.error(f'❌ WebSocket error: {e}')
                self.disconnected.emit()

            # Wait before reconnecting
            if self.running:
                logger.info(f'🔄 Reconnecting in {self.reconnect_delay} seconds...')
                await asyncio.sleep(self.reconnect_delay)

    def handle_message(self, data: dict):
        """Handle incoming WebSocket message"""
        msg_type = data.get('type')
        msg_data = data.get('data', {})
        message = data.get('message', '')

        logger.info(f'📨 Received: {msg_type}')

        # Emit general message signal
        self.message_received.emit(msg_type, data)

        # Emit specific signals based on message type
        if msg_type == 'connection_established':
            logger.info(f'✅ {message}')

        elif msg_type == 'full_sync':
            logger.info('✅ Full sync received')
            self.full_sync.emit(msg_data)

        elif msg_type == 'teacher_added':
            logger.info(f'✅ Teacher added: {message}')
            self.teacher_added.emit(msg_data)

        elif msg_type == 'teacher_updated':
            logger.info(f'✅ Teacher updated: {message}')
            self.teacher_updated.emit(msg_data)

        elif msg_type == 'teacher_deleted':
            logger.info(f'✅ Teacher deleted: {message}')
            self.teacher_deleted.emit(msg_data)

        elif msg_type == 'class_added':
            logger.info(f'✅ Class added: {message}')
            self.class_added.emit(msg_data)

        elif msg_type == 'class_updated':
            logger.info(f'✅ Class updated: {message}')
            self.class_updated.emit(msg_data)

        elif msg_type == 'class_cancelled':
            logger.info(f'✅ Class cancelled: {message}')
            self.class_cancelled.emit(msg_data)

        elif msg_type == 'payment_added':
            logger.info(f'✅ Payment added: {message}')
            self.payment_added.emit(msg_data)

        elif msg_type == 'settings_updated':
            logger.info(f'✅ Settings updated: {message}')
            self.settings_updated.emit(msg_data)

        elif msg_type == 'stats_updated':
            logger.info(f'✅ Stats updated: {message}')
            self.stats_updated.emit(msg_data)

        elif msg_type == 'pong':
            logger.debug('🏓 Pong received')

    async def send_message(self, message: dict):
        """Send message to server"""
        if self.ws and not self.ws.closed:
            try:
                await self.ws.send(json.dumps(message))
            except Exception as e:
                logger.error(f'❌ Error sending message: {e}')

    async def request_sync(self):
        """Request full data sync from server"""
        await self.send_message({'type': 'request_sync'})

    async def ping(self):
        """Send ping to server"""
        await self.send_message({'type': 'ping'})

    def run(self):
        """Run WebSocket client in thread"""
        logger.info('🚀 Starting WebSocket client thread')

        # Create new event loop for this thread
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        try:
            loop.run_until_complete(self.connect_to_server())
        except Exception as e:
            logger.error(f'❌ Error in WebSocket client: {e}')
        finally:
            loop.close()

    def stop(self):
        """Stop WebSocket client"""
        logger.info('🛑 Stopping WebSocket client')
        self.running = False

        if self.ws:
            # Close websocket
            try:
                # Try to close the websocket connection
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    asyncio.create_task(self.ws.close())
                else:
                    asyncio.run(self.ws.close())
            except:
                pass

    def __del__(self):
        """Cleanup on deletion"""
        self.stop()
