"""Tests for event system using discriminated unions."""

import json
from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest
from pydantic import ValidationError

from src.events import (
    Event,
    EventProcessor,
    PurchaseEvent,
    UserLoginEvent,
    UserRegisteredEvent,
)


def test_user_registered_event_validation():
    """Test UserRegisteredEvent creation and validation."""
    event_data = {
        "type": "user_registered",
        "user_id": "u123",
        "email": "test@example.com",
        "registration_source": "mobile",
    }

    from pydantic import TypeAdapter

    adapter = TypeAdapter(Event)
    event = adapter.validate_python(event_data)

    assert isinstance(event, UserRegisteredEvent)
    assert event.user_id == "u123"
    assert event.email == "test@example.com"
    assert event.registration_source == "mobile"


def test_event_discriminator_routing():
    """Test that discriminator correctly routes to different event types."""
    from pydantic import TypeAdapter

    adapter = TypeAdapter(Event)

    # Test user_login type
    login_data = {
        "type": "user_login",
        "user_id": "u456",
        "ip_address": "192.168.1.1",
        "user_agent": "Mozilla/5.0",
    }
    login_event = adapter.validate_python(login_data)
    assert isinstance(login_event, UserLoginEvent)
    assert login_event.ip_address == "192.168.1.1"

    # Test purchase type
    purchase_data = {
        "type": "purchase",
        "user_id": "u789",
        "order_id": "ord_001",
        "amount": 1500.0,
        "currency": "USD",
    }
    purchase_event = adapter.validate_python(purchase_data)
    assert isinstance(purchase_event, PurchaseEvent)
    assert purchase_event.amount == 1500.0


def test_invalid_event_type_raises_error():
    """Test that invalid event type raises ValidationError."""
    from pydantic import TypeAdapter

    adapter = TypeAdapter(Event)

    invalid_data = {"type": "invalid_event", "user_id": "u999"}

    with pytest.raises(ValidationError) as exc_info:
        adapter.validate_python(invalid_data)

    assert (
        "discriminator" in str(exc_info.value).lower() or "invalid" in str(exc_info.value).lower()
    )


@patch("src.events.datetime")
def test_event_processor_with_mocked_time(mock_datetime):
    """Test EventProcessor with mocked datetime."""
    # Mock datetime.now to return a fixed time
    fixed_time = datetime(2024, 1, 15, 12, 0, 0)
    mock_datetime.now.return_value = fixed_time
    mock_datetime.side_effect = lambda *args, **kwargs: datetime(*args, **kwargs)

    processor = EventProcessor()

    event = UserRegisteredEvent(user_id="u_test", email="user@example.com", timestamp=fixed_time)

    result = processor.process(event)

    assert "Welcome new user user@example.com!" in result
    assert len(processor.processed_events) == 1
    assert processor.processed_events[0]["user_id"] == "u_test"


def test_event_processor_tracks_all_events():
    """Test that EventProcessor correctly tracks all processed events."""
    processor = EventProcessor()

    events = [
        UserRegisteredEvent(user_id="u1", email="user1@example.com"),
        UserLoginEvent(user_id="u1", ip_address="127.0.0.1", user_agent="TestAgent"),
        PurchaseEvent(user_id="u1", order_id="ord_1", amount=999.99),
    ]

    for event in events:
        processor.process(event)

    assert len(processor.processed_events) == 3
    assert processor.processed_events[0]["type"] == "user_registered"
    assert processor.processed_events[1]["type"] == "user_login"
    assert processor.processed_events[2]["type"] == "purchase"


def test_event_json_serialization():
    """Test that events can be serialized to and deserialized from JSON."""
    from pydantic import TypeAdapter

    adapter = TypeAdapter(Event)

    original_event = PurchaseEvent(
        user_id="u_serialize", order_id="ord_json", amount=500.0, currency="EUR"
    )

    # Serialize to JSON
    json_str = original_event.model_dump_json()
    json_data = json.loads(json_str)

    # Deserialize from JSON
    restored_event = adapter.validate_python(json_data)

    assert isinstance(restored_event, PurchaseEvent)
    assert restored_event.user_id == "u_serialize"
    assert restored_event.order_id == "ord_json"
    assert restored_event.amount == 500.0
    assert restored_event.currency == "EUR"


def test_event_processor_with_mock_storage():
    """Test EventProcessor with mocked external storage."""
    mock_storage = MagicMock()
    mock_storage.save.return_value = True

    processor = EventProcessor()
    # Inject mock storage
    processor.external_storage = mock_storage

    event = UserLoginEvent(user_id="u_mock", ip_address="10.0.0.1", user_agent="MockAgent")
    result = processor.process(event)

    assert "logged in" in result
    assert len(processor.processed_events) == 1


def test_purchase_event_default_currency():
    """Test that PurchaseEvent uses JPY as default currency."""
    event = PurchaseEvent(user_id="u_default", order_id="ord_def", amount=1000.0)

    assert event.currency == "JPY"
    assert event.amount == 1000.0
