"""Extracts and validates messy WhatsApp orders into orders.json."""

import json
from pathlib import Path

from langchain.chat_models import init_chat_model
from langchain_core.exceptions import OutputParserException

from my_shop.config import MODEL, PROVIDER
from my_shop.data import load_data
from my_shop.models import Order

TEST_MESSAGES = [
    "Salam! 2 cupcakes aur 1 chocolate cake chahiye. Ali, house 12 Gulberg",
    "1 pizza and 2 brownies please, Model Town",
    "hi do you deliver to Johar Town?",
    "zero brownies please, just testing the bot. Sara",
]


def main() -> None:
    data = load_data()
    prices = {k.lower(): v for k, v in data.get("items", {}).items()}
    currency = data.get("currency", "PKR")

    llm = init_chat_model(MODEL, model_provider=PROVIDER, temperature=0)
    extractor = llm.with_structured_output(Order)
    saved_orders: list[dict] = []

    for message in TEST_MESSAGES:
        print(f"\nMessage: {message}")
        try:
            order = extractor.invoke(message)
        except OutputParserException:
            print("  CHECK: the AI reply did not fit the Order model. Enter this one by hand.")
            continue
        except Exception as exc:
            print(f"  CHECK: could not parse order ({exc}). Enter this one by hand.")
            continue

        if not order.is_order:
            print("  Not an order: needs a human reply.")
            continue

        for line in order.items:
            print(f"  {line.quantity} x {line.item}")
        print(f"  Customer: {order.customer_name}, Address: {order.address}")
        print(f"  Total: {order.total(prices):,.0f} {currency}")

        for issue in order.problems(prices, message):
            print(f"  CHECK: {issue}")

        saved_orders.append(order.model_dump())

    out_path = Path(__file__).parent / "orders.json"
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(saved_orders, f, indent=2, ensure_ascii=False)
    print(f"\nSaved {len(saved_orders)} orders to orders.json")


if __name__ == "__main__":
    main()
