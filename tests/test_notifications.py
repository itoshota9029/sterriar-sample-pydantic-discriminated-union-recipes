"""Tests for notification system using discriminated unions."""

from unittest.mock import MagicMock, patch

import pytest
from pydantic import ValidationError

from src.notifications import (
    EmailNotification,
    Notification,
    NotificationSender,
    PushNotification,
    SmsNotification,
)


def test_email_notification_creation():
    """Test EmailNotification creation and get_destination method."""
    email = EmailNotification(
        type="email",
        recipient="user@example.com",
        subject="Test Subject",
        body="Test body content",
        cc=["cc1@example.com", "cc2@example.com"],
    )

    assert email.type == "email"
    assert email.get_destination() == "user@example.com"
    assert len(email.cc) == 2


def test_notification_discriminator():
    """Test that notification discriminator correctly routes types."""
    from pydantic import TypeAdapter

    adapter = TypeAdapter(Notification)

    # Test SMS
    sms_data = {"type": "sms", "phone_number": "+819012345678", "message": "Hello!"}
    sms = adapter.validate_python(sms_data)
    assert isinstance(sms, SmsNotification)
    assert sms.get_destination() == "+819012345678"

    # Test Push
    push_data = {
        "type": "push",
        "device_token": "token123",
        "title": "New Message",
        "message": "You have a new message",
        "badge_count": 5,
    }
    push = adapter.validate_python(push_data)
    assert isinstance(push, PushNotification)
    assert push.badge_count == 5


def test_invalid_notification_type():
    """Test that invalid notification type raises ValidationError."""
    from pydantic import TypeAdapter

    adapter = TypeAdapter(Notification)

    invalid_data = {"type": "fax", "recipient": "someone"}

    with pytest.raises(ValidationError):
        adapter.validate_python(invalid_data)


def test_notification_sender_tracks_sent():
    """Test that NotificationSender tracks all sent notifications."""
    sender = NotificationSender()

    notifications = [
        EmailNotification(recipient="user1@example.com", subject="Hello", body="Welcome"),
        SmsNotification(phone_number="+819011111111", message="Code: 123456"),
        PushNotification(device_token="device_abc", title="Alert", message="Important update"),
    ]

    for notification in notifications:
        delivery_info = sender.send(notification)
        assert delivery_info["status"] == "sent"

    assert len(sender.sent_notifications) == 3
    assert sender.sent_notifications[0]["type"] == "email"
    assert sender.sent_notifications[1]["type"] == "sms"
    assert sender.sent_notifications[2]["type"] == "push"


@patch("builtins.print")
def test_notification_sender_with_mocked_logging(mock_print):
    """Test NotificationSender with mocked logging output."""
    sender = NotificationSender()

    notification = SmsNotification(phone_number="+819099999999", message="Test SMS")

    delivery_info = sender.send(notification)

    assert delivery_info["channel"] == "sms"
    assert delivery_info["destination"] == "+819099999999"
    assert len(sender.sent_notifications) == 1


def test_email_notification_default_cc():
    """Test that EmailNotification has empty cc list by default."""
    email = EmailNotification(recipient="test@example.com", subject="No CC", body="Body text")

    assert email.cc == []
    assert email.type == "email"


def test_push_notification_default_badge():
    """Test that PushNotification has default badge_count of 0."""
    push = PushNotification(device_token="token_xyz", title="Test", message="Test message")

    assert push.badge_count == 0
    assert push.get_destination() == "token_xyz"


def test_notification_sender_with_mock_api():
    """Test NotificationSender with mocked external API."""
    sender = NotificationSender()
    mock_api = MagicMock()
    mock_api.send_email.return_value = {"id": "msg_123", "status": "delivered"}

    # Inject mock API
    sender.email_api = mock_api

    notification = EmailNotification(
        recipient="api@example.com", subject="API Test", body="Testing with mock"
    )

    delivery_info = sender.send(notification)

    assert delivery_info["channel"] == "email"
    assert delivery_info["status"] == "sent"
    assert len(sender.sent_notifications) == 1


def test_notification_json_round_trip():
    """Test that notifications can be serialized and deserialized."""
    from pydantic import TypeAdapter

    adapter = TypeAdapter(Notification)

    original = EmailNotification(
        recipient="roundtrip@example.com",
        subject="Round Trip",
        body="Test serialization",
        cc=["observer@example.com"],
    )

    # Serialize
    json_str = original.model_dump_json()

    # Deserialize
    import json

    restored = adapter.validate_python(json.loads(json_str))

    assert isinstance(restored, EmailNotification)
    assert restored.recipient == "roundtrip@example.com"
    assert restored.cc == ["observer@example.com"]
