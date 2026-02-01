// ═══════════════════════════════════════════════════════════════
// 🔄 REAL-TIME SYNC CLIENT (WebSocket)
// ═══════════════════════════════════════════════════════════════

class RealtimeSyncClient {
    constructor(url = 'ws://localhost:5001') {
        this.url = url;
        this.ws = null;
        this.reconnectInterval = 3000; // 3 seconds
        this.reconnectTimer = null;
        this.isConnected = false;
        this.eventHandlers = {};
        this.clientType = 'web';
    }

    /**
     * Connect to WebSocket server
     */
    connect() {
        try {
            console.log('🔄 Connecting to WebSocket server...');

            this.ws = new WebSocket(this.url);

            this.ws.onopen = () => {
                console.log('✅ WebSocket connected');
                this.isConnected = true;

                // Send client type
                this.send({
                    type: 'client_info',
                    client_type: this.clientType
                });

                // Clear reconnect timer
                if (this.reconnectTimer) {
                    clearTimeout(this.reconnectTimer);
                    this.reconnectTimer = null;
                }

                // Show connection status
                this.showConnectionStatus('connected');

                // Trigger connected event
                this.trigger('connected', {});

                // Request full sync
                this.requestSync();
            };

            this.ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    console.log('📨 Received:', data.type);

                    // Handle the message
                    this.handleMessage(data);
                } catch (error) {
                    console.error('❌ Error parsing message:', error);
                }
            };

            this.ws.onerror = (error) => {
                console.error('❌ WebSocket error:', error);
                this.showConnectionStatus('error');
            };

            this.ws.onclose = () => {
                console.log('❌ WebSocket disconnected');
                this.isConnected = false;
                this.showConnectionStatus('disconnected');

                // Trigger disconnected event
                this.trigger('disconnected', {});

                // Attempt to reconnect
                this.attemptReconnect();
            };

        } catch (error) {
            console.error('❌ Error connecting to WebSocket:', error);
            this.attemptReconnect();
        }
    }

    /**
     * Disconnect from WebSocket server
     */
    disconnect() {
        if (this.ws) {
            this.ws.close();
            this.ws = null;
        }

        if (this.reconnectTimer) {
            clearTimeout(this.reconnectTimer);
            this.reconnectTimer = null;
        }
    }

    /**
     * Send message to server
     */
    send(data) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify(data));
        } else {
            console.warn('⚠️ WebSocket not connected. Cannot send message.');
        }
    }

    /**
     * Request full data sync
     */
    requestSync() {
        this.send({
            type: 'request_sync'
        });
    }

    /**
     * Send ping to keep connection alive
     */
    ping() {
        this.send({
            type: 'ping'
        });
    }

    /**
     * Attempt to reconnect
     */
    attemptReconnect() {
        if (this.reconnectTimer) {
            return; // Already attempting to reconnect
        }

        console.log(`🔄 Reconnecting in ${this.reconnectInterval / 1000} seconds...`);

        this.reconnectTimer = setTimeout(() => {
            this.reconnectTimer = null;
            this.connect();
        }, this.reconnectInterval);
    }

    /**
     * Handle incoming message
     */
    handleMessage(data) {
        const { type, message, timestamp } = data;

        // Trigger specific event handler
        this.trigger(type, data);

        // Handle specific message types
        switch (type) {
            case 'connection_established':
                console.log('✅', message);
                break;

            case 'full_sync':
                console.log('✅ Full sync received');
                this.handleFullSync(data.data);
                break;

            case 'teacher_added':
                console.log('✅ Teacher added:', message);
                this.handleTeacherAdded(data.data);
                break;

            case 'teacher_updated':
                console.log('✅ Teacher updated:', message);
                this.handleTeacherUpdated(data.data);
                break;

            case 'teacher_deleted':
                console.log('✅ Teacher deleted:', message);
                this.handleTeacherDeleted(data.data);
                break;

            case 'class_added':
                console.log('✅ Class added:', message);
                this.handleClassAdded(data.data);
                break;

            case 'class_cancelled':
                console.log('✅ Class cancelled:', message);
                this.handleClassCancelled(data.data);
                break;

            case 'payment_added':
                console.log('✅ Payment added:', message);
                this.handlePaymentAdded(data.data);
                break;

            case 'settings_updated':
                console.log('✅ Settings updated:', message);
                this.handleSettingsUpdated(data.data);
                break;

            case 'stats_updated':
                console.log('✅ Stats updated:', message);
                this.handleStatsUpdated(data.data);
                break;

            case 'pong':
                console.log('🏓 Pong received');
                break;

            default:
                console.log('📨 Unhandled message type:', type);
        }
    }

    /**
     * Event handler registration
     */
    on(eventType, handler) {
        if (!this.eventHandlers[eventType]) {
            this.eventHandlers[eventType] = [];
        }
        this.eventHandlers[eventType].push(handler);
    }

    /**
     * Trigger event handlers
     */
    trigger(eventType, data) {
        if (this.eventHandlers[eventType]) {
            this.eventHandlers[eventType].forEach(handler => {
                try {
                    handler(data);
                } catch (error) {
                    console.error(`Error in event handler for ${eventType}:`, error);
                }
            });
        }
    }

    /**
     * Handle full data sync
     */
    handleFullSync(data) {
        const { teachers, classes, payments } = data;

        // Update UI with synced data
        if (window.updateTeachersTable) {
            window.updateTeachersTable(teachers);
        }

        if (window.updateClassesTable) {
            window.updateClassesTable(classes);
        }

        if (window.updatePaymentsTable) {
            window.updatePaymentsTable(payments);
        }

        // Refresh statistics
        if (window.loadStatistics) {
            window.loadStatistics();
        }
    }

    /**
     * Handle teacher added
     */
    handleTeacherAdded(teacher) {
        // Show notification
        this.showNotification('success', `✅ مامۆستای نوێ زیادکرا: ${teacher.name}`);

        // Refresh teachers table
        if (window.loadTeachers) {
            window.loadTeachers();
        }

        // Refresh statistics
        if (window.loadStatistics) {
            window.loadStatistics();
        }
    }

    /**
     * Handle teacher updated
     */
    handleTeacherUpdated(teacher) {
        this.showNotification('info', `🔄 زانیاری مامۆستا نوێکرایەوە: ${teacher.name}`);

        if (window.loadTeachers) {
            window.loadTeachers();
        }
    }

    /**
     * Handle teacher deleted
     */
    handleTeacherDeleted(data) {
        this.showNotification('warning', '⚠️ مامۆستا سڕایەوە');

        if (window.loadTeachers) {
            window.loadTeachers();
        }

        if (window.loadStatistics) {
            window.loadStatistics();
        }
    }

    /**
     * Handle class added
     */
    handleClassAdded(classData) {
        this.showNotification('success', `✅ وانەیەکی نوێ تۆمارکرا`);

        if (window.loadClasses) {
            window.loadClasses();
        }

        if (window.loadStatistics) {
            window.loadStatistics();
        }
    }

    /**
     * Handle class cancelled
     */
    handleClassCancelled(classData) {
        this.showNotification('warning', '⚠️ وانە هەڵوەشێنرایەوە');

        if (window.loadClasses) {
            window.loadClasses();
        }

        if (window.loadStatistics) {
            window.loadStatistics();
        }
    }

    /**
     * Handle payment added
     */
    handlePaymentAdded(payment) {
        this.showNotification('success', '✅ پارەدان تۆمارکرا');

        if (window.loadPayments) {
            window.loadPayments();
        }

        if (window.loadStatistics) {
            window.loadStatistics();
        }
    }

    /**
     * Handle settings updated
     */
    handleSettingsUpdated(settings) {
        this.showNotification('info', '🔄 رێکخستنەکان نوێکرانەوە');

        if (window.loadSettings) {
            window.loadSettings();
        }
    }

    /**
     * Handle statistics updated
     */
    handleStatsUpdated(stats) {
        if (window.updateStatistics) {
            window.updateStatistics(stats);
        }
    }

    /**
     * Show connection status
     */
    showConnectionStatus(status) {
        const statusEl = document.getElementById('connection-status');
        if (!statusEl) return;

        switch (status) {
            case 'connected':
                statusEl.innerHTML = '<span style="color: #10b981;">🟢 پەیوەندی دامەزراوە</span>';
                break;
            case 'disconnected':
                statusEl.innerHTML = '<span style="color: #ef4444;">🔴 پەیوەندی پچڕا</span>';
                break;
            case 'error':
                statusEl.innerHTML = '<span style="color: #f59e0b;">🟡 هەڵەی پەیوەندی</span>';
                break;
        }
    }

    /**
     * Show notification
     */
    showNotification(type, message) {
        // Check if notification container exists
        let container = document.getElementById('realtime-notifications');
        if (!container) {
            container = document.createElement('div');
            container.id = 'realtime-notifications';
            container.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                z-index: 9999;
                max-width: 400px;
            `;
            document.body.appendChild(container);
        }

        // Create notification element
        const notification = document.createElement('div');
        notification.style.cssText = `
            background: ${this.getNotificationColor(type)};
            color: white;
            padding: 15px 20px;
            margin-bottom: 10px;
            border-radius: 10px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.2);
            animation: slideIn 0.3s ease-out;
            font-family: 'Cairo', sans-serif;
            font-size: 14px;
        `;
        notification.innerHTML = message;

        container.appendChild(notification);

        // Auto remove after 5 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease-in';
            setTimeout(() => {
                container.removeChild(notification);
            }, 300);
        }, 5000);
    }

    /**
     * Get notification color based on type
     */
    getNotificationColor(type) {
        const colors = {
            'success': 'linear-gradient(135deg, #10b981, #059669)',
            'error': 'linear-gradient(135deg, #ef4444, #dc2626)',
            'warning': 'linear-gradient(135deg, #f59e0b, #d97706)',
            'info': 'linear-gradient(135deg, #3b82f6, #2563eb)'
        };
        return colors[type] || colors.info;
    }
}

// ═══════════════════════════════════════════════════════════════
// 🎨 CSS ANIMATIONS
// ═══════════════════════════════════════════════════════════════

const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(400px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }

    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// ═══════════════════════════════════════════════════════════════
// 🚀 AUTO-START
// ═══════════════════════════════════════════════════════════════

// Create global instance
window.realtimeSync = new RealtimeSyncClient();

// Auto-connect on page load
document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 Starting real-time sync...');
    window.realtimeSync.connect();

    // Keep connection alive with ping every 30 seconds
    setInterval(() => {
        if (window.realtimeSync.isConnected) {
            window.realtimeSync.ping();
        }
    }, 30000);
});

// Reconnect on page visibility change (when user comes back to tab)
document.addEventListener('visibilitychange', () => {
    if (!document.hidden && !window.realtimeSync.isConnected) {
        console.log('🔄 Page became visible, reconnecting...');
        window.realtimeSync.connect();
    }
});
