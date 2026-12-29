"""Business tools exposed to the agent (no chat loop here)."""

from langchain_core.tools import tool

from my_shop.data import load_data


@tool
def get_price(item: str) -> str:
    """Look up the price of a menu or catalog item."""
    data = load_data()
    items = data.get("items", {})
    currency = data.get("currency", "PKR")
    key = item.strip().lower()

    if key in items:
        return f"{key} costs {items[key]} {currency}"
    return f"Sorry, '{item}' is not on the menu."


TOOLS = {
    get_price.name: get_price,
}


if __name__ == "__main__":
    result = get_price.invoke({"item": "nonexistent_item_xyz"})
    assert "not on the menu" in result.lower()
    print("tools.py tests passed:", result)
