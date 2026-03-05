def calculate_discount(price, discount_percent):
    """Apply a percentage discount to a price and return the discounted price."""
    return price * discount_percent / 100


def calculate_total(items):
    """Calculate total price for a list of (price, discount_percent) tuples."""
    return sum(calculate_discount(price, discount) for price, discount in items)
