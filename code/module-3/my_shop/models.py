"""Pydantic order models with strict validation and business-rule checks."""

from pydantic import BaseModel, Field, ValidationError


class OrderItem(BaseModel):
    """A single line item requested by a customer."""

    item: str = Field(..., min_length=1, description="Exact name of the menu item.")
    quantity: int = Field(..., gt=0, description="Positive whole number of units ordered.")


class Order(BaseModel):
    """Structured customer order extracted from a WhatsApp message."""

    is_order: bool = Field(
        ..., description="True if the message is placing an order, False otherwise."
    )
    customer_name: str = Field(
        default="", description="Customer name as written in the message, or empty string."
    )
    address: str = Field(
        default="", description="Delivery address as written in the message, or empty string."
    )
    items: list[OrderItem] = Field(
        default_factory=list, description="List of items and quantities ordered."
    )
    phone: str = Field(
        default="", description="Optional customer phone number if present."
    )

    def total(self, prices: dict[str, int | float]) -> float:
        """Sum the price of all valid menu items in this order."""
        total_amount = 0.0
        for line in self.items:
            key = line.item.strip().lower()
            if key in prices:
                total_amount += prices[key] * line.quantity
        return total_amount

    def problems(self, prices: dict[str, int | float], message: str) -> list[str]:
        """Flag off-menu items or customer names that do not appear in the message."""
        issues: list[str] = []
        for line in self.items:
            key = line.item.strip().lower()
            if key not in prices:
                issues.append(f"'{line.item}' is not on the menu")
        if self.customer_name and self.customer_name.lower() not in message.lower():
            issues.append(
                f"customer '{self.customer_name}' is not in the message (invented?)"
            )
        return issues


if __name__ == "__main__":
    sample_prices = {"cupcake": 250, "brownie": 300, "chocolate cake": 1500}

    # Test 1: valid order
    valid = Order(
        is_order=True,
        customer_name="Ali",
        address="Gulberg",
        items=[OrderItem(item="cupcake", quantity=2), OrderItem(item="brownie", quantity=1)],
    )
    assert valid.total(sample_prices) == 800
    assert valid.problems(sample_prices, "2 cupcakes and 1 brownie. Ali, Gulberg") == []

    # Test 2: off-menu and invented name check
    bad_order = Order(
        is_order=True,
        customer_name="Bilal",
        address="Model Town",
        items=[OrderItem(item="pizza", quantity=1)],
    )
    probs = bad_order.problems(sample_prices, "1 pizza please, Model Town")
    assert any("pizza" in p for p in probs)
    assert any("Bilal" in p for p in probs)

    # Test 3: ValidationError on quantity <= 0
    try:
        OrderItem(item="brownie", quantity=0)
        raise AssertionError("Expected ValidationError for quantity=0")
    except ValidationError:
        pass

    print("models.py tests passed.")
