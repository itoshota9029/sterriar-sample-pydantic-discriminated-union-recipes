"""Notification system using discriminated unions for different channels."""

from typing import Annotated, Literal

from pydantic import BaseModel, Discriminator, Field


class EmailNotification(BaseModel):
    """Email notification."""

    type: Literal["email"] = "email"
    recipient: str
    subject: str
    body: str
    cc: list[str] = Field(default_factory=list)

    def get_destination(self) -> str:
        return self.recipient


class SmsNotification(BaseModel):
    """SMS notification."""

    type: Literal["sms"] = "sms"
    phone_number: str
    message: str

    def get_destination(self) -> str:
        return self.phone_number


class PushNotification(BaseModel):
    """Push notification for mobile devices."""

    type: Literal["push"] = "push"
    device_token: str
    title: str
    message: str
    badge_count: int = 0

    def get_destination(self) -> str:
        return self.device_token


# Discriminated union of all notification types
Notification = Annotated[
    EmailNotification | SmsNotification | PushNotification,
    Discriminator("type"),
]


class NotificationSender:
    """Send notifications through various channels."""

    def __init__(self):
        self.sent_notifications: list[dict] = []

    def send(self, notification: Notification) -> dict[str, str]:
        """Send a notification and return delivery info."""
        destination = notification.get_destination()
        delivery_info = {"channel": notification.type, "destination": destination, "status": "sent"}

        self.sent_notifications.append(notification.model_dump(mode="json"))
        return delivery_info
