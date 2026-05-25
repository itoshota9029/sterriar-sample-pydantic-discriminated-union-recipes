"""Tests for payment method handling using discriminated unions."""

from unittest.mock import patch

import pytest
from pydantic import ValidationError

from src.payments import (
    BankTransferPayment,
    CreditCardPayment,
    DigitalWalletPayment,
    PaymentMethod,
    PaymentProcessor,
)


def test_credit_card_payment_validation():
    """Test CreditCardPayment creation and validation."""
    card = CreditCardPayment(
        type="credit_card",
        card_number="4111111111111111",
        cardholder_name="John Doe",
        expiry_month=12,
        expiry_year=2025,
        cvv="123",
    )

    assert card.type == "credit_card"
    assert card.mask_card_number() == "****-****-****-1111"
    assert card.expiry_month == 12


def test_invalid_expiry_month_raises_error():
    """Test that invalid expiry month raises ValidationError."""
    with pytest.raises(ValidationError):
        CreditCardPayment(
            card_number="4111111111111111",
            cardholder_name="Jane Doe",
            expiry_month=13,  # Invalid: must be 1-12
            expiry_year=2025,
            cvv="456",
        )


def test_payment_method_discriminator():
    """Test that PaymentMethod discriminator routes correctly."""
    from pydantic import TypeAdapter

    adapter = TypeAdapter(PaymentMethod)

    # Test bank transfer
    bank_data = {
        "type": "bank_transfer",
        "bank_name": "Test Bank",
        "account_number": "1234567890",
        "account_holder": "Alice Smith",
        "branch_code": "001",
    }
    bank = adapter.validate_python(bank_data)
    assert isinstance(bank, BankTransferPayment)
    assert bank.get_display_name() == "Test Bank - Alice Smith"

    # Test digital wallet
    wallet_data = {
        "type": "digital_wallet",
        "wallet_provider": "PayPay",
        "wallet_id": "wallet_abc123",
        "verified": True,
    }
    wallet = adapter.validate_python(wallet_data)
    assert isinstance(wallet, DigitalWalletPayment)
    assert "✓" in wallet.get_display_name()


def test_digital_wallet_unverified_display():
    """Test DigitalWalletPayment display for unverified wallet."""
    wallet = DigitalWalletPayment(wallet_provider="LINE Pay", wallet_id="line_xyz", verified=False)

    display_name = wallet.get_display_name()
    assert "⚠" in display_name
    assert "LINE Pay" in display_name


def test_payment_processor_processes_payment():
    """Test that PaymentProcessor processes payments correctly."""
    processor = PaymentProcessor()

    payment_method = CreditCardPayment(
        card_number="5555555555554444",
        cardholder_name="Bob Johnson",
        expiry_month=6,
        expiry_year=2026,
        cvv="789",
    )

    transaction = processor.process(payment_method, 2500.0)

    assert transaction["method"] == "credit_card"
    assert transaction["amount"] == 2500.0
    assert transaction["status"] == "completed"
    assert "txn_" in transaction["transaction_id"]
    assert len(processor.processed_payments) == 1


def test_payment_processor_increments_transaction_id():
    """Test that PaymentProcessor increments transaction IDs."""
    processor = PaymentProcessor()

    payment1 = BankTransferPayment(
        bank_name="Bank A",
        account_number="111111",
        account_holder="User A",
    )
    payment2 = DigitalWalletPayment(wallet_provider="Wallet B", wallet_id="wallet_b", verified=True)

    txn1 = processor.process(payment1, 1000.0)
    txn2 = processor.process(payment2, 1500.0)

    assert txn1["transaction_id"] == "txn_000001"
    assert txn2["transaction_id"] == "txn_000002"
    assert len(processor.processed_payments) == 2


@patch("src.payments.PaymentProcessor.process")
def test_payment_processor_with_mocked_process(mock_process):
    """Test PaymentProcessor with mocked process method."""
    mock_process.return_value = {
        "transaction_id": "mock_txn_001",
        "method": "credit_card",
        "amount": 5000.0,
        "status": "completed",
    }

    processor = PaymentProcessor()
    payment = CreditCardPayment(
        card_number="4242424242424242",
        cardholder_name="Mock User",
        expiry_month=3,
        expiry_year=2027,
        cvv="321",
    )

    result = processor.process(payment, 5000.0)

    assert result["transaction_id"] == "mock_txn_001"
    mock_process.assert_called_once_with(payment, 5000.0)


def test_payment_json_serialization():
    """Test that payment methods can be serialized to JSON."""
    from pydantic import TypeAdapter

    adapter = TypeAdapter(PaymentMethod)

    original = DigitalWalletPayment(
        wallet_provider="Test Wallet", wallet_id="test_123", verified=True
    )

    json_str = original.model_dump_json()

    import json

    restored = adapter.validate_python(json.loads(json_str))

    assert isinstance(restored, DigitalWalletPayment)
    assert restored.wallet_provider == "Test Wallet"
    assert restored.verified is True


def test_invalid_payment_type_raises_error():
    """Test that invalid payment type raises ValidationError."""
    from pydantic import TypeAdapter

    adapter = TypeAdapter(PaymentMethod)

    invalid_data = {"type": "cash", "amount": 100}

    with pytest.raises(ValidationError):
        adapter.validate_python(invalid_data)
