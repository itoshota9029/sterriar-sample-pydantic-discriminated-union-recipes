"""Payment method handling using discriminated unions."""

from typing import Annotated, Literal

from pydantic import BaseModel, Discriminator, Field


class CreditCardPayment(BaseModel):
    """Credit card payment method."""

    type: Literal["credit_card"] = "credit_card"
    card_number: str  # In production, this should be tokenized
    cardholder_name: str
    expiry_month: int = Field(ge=1, le=12)
    expiry_year: int
    cvv: str = Field(min_length=3, max_length=4)

    def mask_card_number(self) -> str:
        """Return masked card number for display."""
        return f"****-****-****-{self.card_number[-4:]}"


class BankTransferPayment(BaseModel):
    """Bank transfer payment method."""

    type: Literal["bank_transfer"] = "bank_transfer"
    bank_name: str
    account_number: str
    account_holder: str
    branch_code: str = ""

    def get_display_name(self) -> str:
        """Return display name for the payment method."""
        return f"{self.bank_name} - {self.account_holder}"


class DigitalWalletPayment(BaseModel):
    """Digital wallet payment method (e.g., PayPay, LINE Pay)."""

    type: Literal["digital_wallet"] = "digital_wallet"
    wallet_provider: str
    wallet_id: str
    verified: bool = False

    def get_display_name(self) -> str:
        """Return display name for the payment method."""
        status = "✓" if self.verified else "⚠"
        return f"{self.wallet_provider} {status}"


# Discriminated union of all payment types
PaymentMethod = Annotated[
    CreditCardPayment | BankTransferPayment | DigitalWalletPayment,
    Discriminator("type"),
]


class PaymentProcessor:
    """Process payments using different methods."""

    def __init__(self):
        self.processed_payments: list[dict] = []

    def process(self, payment_method: PaymentMethod, amount: float) -> dict[str, str | float]:
        """Process a payment and return transaction info."""
        method_type = payment_method.type
        transaction_id = f"txn_{len(self.processed_payments) + 1:06d}"

        transaction = {
            "transaction_id": transaction_id,
            "method": method_type,
            "amount": amount,
            "status": "completed",
        }

        self.processed_payments.append(payment_method.model_dump(mode="json"))
        return transaction
