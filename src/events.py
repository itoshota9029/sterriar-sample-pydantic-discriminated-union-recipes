"""Event system using discriminated unions for type-safe event handling."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Discriminator, Field


class UserRegisteredEvent(BaseModel):
    """Event emitted when a new user registers."""

    type: Literal["user_registered"] = "user_registered"
    user_id: str
    email: str
    registration_source: str = "web"
    timestamp: datetime = Field(default_factory=datetime.now)


class UserLoginEvent(BaseModel):
    """Event emitted when a user logs in."""

    type: Literal["user_login"] = "user_login"
    user_id: str
    ip_address: str
    user_agent: str
    timestamp: datetime = Field(default_factory=datetime.now)


class PurchaseEvent(BaseModel):
    """Event emitted when a purchase is made."""

    type: Literal["purchase"] = "purchase"
    user_id: str
    order_id: str
    amount: float
    currency: str = "JPY"
    timestamp: datetime = Field(default_factory=datetime.now)


# Discriminated union of all event types
Event = Annotated[
    UserRegisteredEvent | UserLoginEvent | PurchaseEvent,
    Discriminator("type"),
]


class EventProcessor:
    """Process events based on their type."""

    def __init__(self):
        self.processed_events: list[dict] = []

    def process(self, event: Event) -> str:
        """Process an event and return a status message."""
        result = ""

        if isinstance(event, UserRegisteredEvent):
            result = f"Welcome new user {event.email}!"
        elif isinstance(event, UserLoginEvent):
            result = f"User {event.user_id} logged in from {event.ip_address}"
        elif isinstance(event, PurchaseEvent):
            result = f"Purchase {event.order_id}: {event.amount} {event.currency}"

        self.processed_events.append(event.model_dump(mode="json"))
        return result
