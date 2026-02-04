"""
Ethical ETA Notifier for ETHOS-Logic
Dynamic customer communication with ethical context and explanations.
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class NotificationType(Enum):
    """Types of notifications."""
    PRIORITY_CHANGE = "priority_change"
    DELAY = "delay"
    EXPEDITED = "expedited"
    ROUTE_UPDATE = "route_update"
    DELIVERY_COMPLETE = "delivery_complete"
    OUT_FOR_DELIVERY = "out_for_delivery"


class NotificationChannel(Enum):
    """Notification delivery channels."""
    SMS = "sms"
    WHATSAPP = "whatsapp"
    APP_PUSH = "app_push"
    EMAIL = "email"


@dataclass
class CustomerNotification:
    """Represents a customer notification."""
    notification_id: str
    customer_id: str
    package_id: str
    notification_type: NotificationType
    channel: NotificationChannel
    message: str
    subject: str
    priority: str
    ethical_context: Dict[str, Any]
    created_at: datetime
    sent: bool = False
    sent_at: Optional[datetime] = None


class MessageTemplates:
    """
    Pre-built message templates with ethical context.
    Customizable for different notification types.
    """
    
    @staticmethod
    def priority_upgrade(
        product_name: str,
        old_eta: str,
        new_eta: str,
        reason: str,
        ethical_factors: List[str]
    ) -> str:
        factors_text = '\n'.join([f"• {f}" for f in ethical_factors])
        
        return f"""
🚚 Your order has been prioritized!

Package: {product_name}

Your delivery has been moved up in the queue because of its importance.

Reason: {reason}

Key Factors:
{factors_text}

⏰ New ETA: {new_eta}
   (Original: {old_eta})

Thank you for your understanding as we ensure critical items reach those who need them most.
        """.strip()
    
    @staticmethod
    def delay_notification(
        product_name: str,
        old_eta: str,
        new_eta: str,
        delay_reason: str,
        apology_note: str = ""
    ) -> str:
        return f"""
📦 Delivery Update

Package: {product_name}

We wanted to keep you informed about your delivery.

Status: Slight delay expected

Reason: {delay_reason}

⏰ Updated ETA: {new_eta}
   (Original: {old_eta})

{apology_note if apology_note else "We're working to get your package to you as quickly as possible."}

Track your package in real-time through our app.
        """.strip()
    
    @staticmethod
    def expedited_notification(
        product_name: str,
        new_eta: str,
        expedite_reason: str
    ) -> str:
        return f"""
⚡ Great News! Your delivery is coming faster!

Package: {product_name}

Your package has been expedited and will arrive sooner than expected.

Reason: {expedite_reason}

⏰ New ETA: {new_eta}

Thank you for choosing us!
        """.strip()
    
    @staticmethod
    def out_for_delivery(
        product_name: str,
        driver_name: str,
        eta: str,
        stop_number: int,
        total_stops: int
    ) -> str:
        return f"""
🚚 Your package is out for delivery!

Package: {product_name}

Your delivery is on its way!

Driver: {driver_name}
Estimated Arrival: {eta}
Current Position: Stop {stop_number} of {total_stops}

You can track your driver's live location in our app.
        """.strip()
    
    @staticmethod
    def delivery_complete(
        product_name: str,
        delivery_time: str,
        delivered_to: str = "recipient"
    ) -> str:
        return f"""
✅ Delivery Complete!

Package: {product_name}

Your package has been successfully delivered.

Delivered at: {delivery_time}
Received by: {delivered_to}

Thank you for your order! We hope you're delighted with your delivery.

If you have any questions, please contact our support team.
        """.strip()


class CustomerPreferences:
    """
    Manages customer notification preferences.
    """
    
    def __init__(self):
        # Default preferences (would load from DB in production)
        self.default_channels = [NotificationChannel.APP_PUSH, NotificationChannel.SMS]
    
    def get_preferences(self, customer_id: str) -> Dict[str, Any]:
        """Get customer notification preferences."""
        # Simulated - would query DB in production
        return {
            'customer_id': customer_id,
            'channels': self.default_channels,
            'quiet_hours': {'start': 22, 'end': 7},  # 10 PM to 7 AM
            'language': 'en',
            'frequency': 'all',  # all, important_only, minimal
            'opted_in': True
        }
    
    def get_active_channels(self, customer_id: str) -> List[NotificationChannel]:
        """Get active notification channels for customer."""
        prefs = self.get_preferences(customer_id)
        
        # Check quiet hours
        now = datetime.utcnow()
        quiet_start = prefs['quiet_hours']['start']
        quiet_end = prefs['quiet_hours']['end']
        
        if quiet_start <= now.hour or now.hour < quiet_end:
            # During quiet hours, only use app push (silent)
            return [NotificationChannel.APP_PUSH]
        
        return prefs['channels']


class EthicalETANotifier:
    """
    Main notification engine with ethical context.
    Handles all customer communications regarding deliveries.
    """
    
    def __init__(self):
        self.templates = MessageTemplates()
        self.preferences = CustomerPreferences()
        self.notification_log: List[CustomerNotification] = []
        
        logger.info("EthicalETANotifier initialized")
    
    def send_priority_update(
        self,
        customer_id: str,
        package_id: str,
        package_data: Dict[str, Any]
    ) -> List[CustomerNotification]:
        """Send notification about priority change."""
        
        product_name = package_data.get('product_name', 'Your package')
        old_eta = package_data.get('old_eta', 'TBD')
        new_eta = package_data.get('new_eta', 'Updated')
        reason = package_data.get('priority_reason', 'Item importance recognized')
        
        ethical_factors = package_data.get('ethical_factors', [
            'Product identified as time-sensitive',
            'Delivery optimization applied'
        ])
        
        message = self.templates.priority_upgrade(
            product_name, old_eta, new_eta, reason, ethical_factors
        )
        
        return self._send_notification(
            customer_id=customer_id,
            package_id=package_id,
            notification_type=NotificationType.PRIORITY_CHANGE,
            message=message,
            subject="📦 Your Delivery Has Been Prioritized",
            priority="high",
            ethical_context={
                'reason': reason,
                'factors': ethical_factors,
                'impact': 'positive'
            }
        )
    
    def send_delay_notification(
        self,
        customer_id: str,
        package_id: str,
        package_data: Dict[str, Any]
    ) -> List[CustomerNotification]:
        """Send notification about delivery delay."""
        
        product_name = package_data.get('product_name', 'Your package')
        old_eta = package_data.get('old_eta', 'TBD')
        new_eta = package_data.get('new_eta', 'Updated')
        delay_reason = package_data.get('delay_reason', 'Unexpected circumstances')
        
        # Add apology for significant delays
        delay_mins = package_data.get('delay_minutes', 0)
        apology = ""
        if delay_mins > 60:
            apology = "We sincerely apologize for any inconvenience this may cause."
        
        message = self.templates.delay_notification(
            product_name, old_eta, new_eta, delay_reason, apology
        )
        
        return self._send_notification(
            customer_id=customer_id,
            package_id=package_id,
            notification_type=NotificationType.DELAY,
            message=message,
            subject="📦 Delivery Update",
            priority="normal",
            ethical_context={
                'reason': delay_reason,
                'delay_minutes': delay_mins,
                'impact': 'neutral'
            }
        )
    
    def send_expedited_notification(
        self,
        customer_id: str,
        package_id: str,
        package_data: Dict[str, Any]
    ) -> List[CustomerNotification]:
        """Send notification about expedited delivery."""
        
        product_name = package_data.get('product_name', 'Your package')
        new_eta = package_data.get('new_eta', 'Soon')
        expedite_reason = package_data.get('expedite_reason', 'Route optimization')
        
        message = self.templates.expedited_notification(
            product_name, new_eta, expedite_reason
        )
        
        return self._send_notification(
            customer_id=customer_id,
            package_id=package_id,
            notification_type=NotificationType.EXPEDITED,
            message=message,
            subject="⚡ Delivery Expedited!",
            priority="normal",
            ethical_context={
                'reason': expedite_reason,
                'impact': 'positive'
            }
        )
    
    def send_out_for_delivery(
        self,
        customer_id: str,
        package_id: str,
        package_data: Dict[str, Any],
        driver_data: Dict[str, Any],
        route_data: Dict[str, Any]
    ) -> List[CustomerNotification]:
        """Send out for delivery notification."""
        
        message = self.templates.out_for_delivery(
            product_name=package_data.get('product_name', 'Your package'),
            driver_name=driver_data.get('name', 'Your driver'),
            eta=package_data.get('eta', 'Soon'),
            stop_number=route_data.get('current_stop', 1),
            total_stops=route_data.get('total_stops', 5)
        )
        
        return self._send_notification(
            customer_id=customer_id,
            package_id=package_id,
            notification_type=NotificationType.OUT_FOR_DELIVERY,
            message=message,
            subject="🚚 Out for Delivery!",
            priority="high",
            ethical_context={
                'driver_id': driver_data.get('id'),
                'vehicle_id': driver_data.get('vehicle_id')
            }
        )
    
    def send_delivery_complete(
        self,
        customer_id: str,
        package_id: str,
        package_data: Dict[str, Any],
        delivery_data: Dict[str, Any]
    ) -> List[CustomerNotification]:
        """Send delivery completion notification."""
        
        message = self.templates.delivery_complete(
            product_name=package_data.get('product_name', 'Your package'),
            delivery_time=delivery_data.get('delivery_time', datetime.utcnow().isoformat()),
            delivered_to=delivery_data.get('recipient', 'recipient')
        )
        
        return self._send_notification(
            customer_id=customer_id,
            package_id=package_id,
            notification_type=NotificationType.DELIVERY_COMPLETE,
            message=message,
            subject="✅ Delivery Complete!",
            priority="normal",
            ethical_context={
                'delivery_time': delivery_data.get('delivery_time'),
                'on_time': delivery_data.get('on_time', True)
            }
        )
    
    def _send_notification(
        self,
        customer_id: str,
        package_id: str,
        notification_type: NotificationType,
        message: str,
        subject: str,
        priority: str,
        ethical_context: Dict[str, Any]
    ) -> List[CustomerNotification]:
        """Send notification through all active channels."""
        
        channels = self.preferences.get_active_channels(customer_id)
        notifications = []
        
        for channel in channels:
            notification = CustomerNotification(
                notification_id=f"notif_{int(datetime.utcnow().timestamp())}_{channel.value}",
                customer_id=customer_id,
                package_id=package_id,
                notification_type=notification_type,
                channel=channel,
                message=message,
                subject=subject,
                priority=priority,
                ethical_context=ethical_context,
                created_at=datetime.utcnow(),
                sent=True,  # Simulated send
                sent_at=datetime.utcnow()
            )
            
            notifications.append(notification)
            self.notification_log.append(notification)
            
            logger.info(
                f"Notification sent: {notification_type.value} to {customer_id} via {channel.value}"
            )
        
        return notifications
    
    def get_notification_history(
        self,
        customer_id: str = None,
        package_id: str = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get notification history."""
        
        filtered = self.notification_log
        
        if customer_id:
            filtered = [n for n in filtered if n.customer_id == customer_id]
        
        if package_id:
            filtered = [n for n in filtered if n.package_id == package_id]
        
        # Sort by created_at descending
        filtered.sort(key=lambda x: x.created_at, reverse=True)
        
        return [
            {
                'notification_id': n.notification_id,
                'customer_id': n.customer_id,
                'package_id': n.package_id,
                'type': n.notification_type.value,
                'channel': n.channel.value,
                'subject': n.subject,
                'message_preview': n.message[:100] + '...' if len(n.message) > 100 else n.message,
                'priority': n.priority,
                'sent': n.sent,
                'created_at': n.created_at.isoformat(),
                'sent_at': n.sent_at.isoformat() if n.sent_at else None
            }
            for n in filtered[:limit]
        ]


# Singleton instance
eta_notifier = EthicalETANotifier()
