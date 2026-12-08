"""Values that every template can use without each view sending them."""

from .models import Product


def store_globals(request):
    """Return the cart item count and the list of categories with icons."""
    cart = request.session.get("cart", {})
    categories = [
        {"name": value, "icon": Product.ICONS.get(value, "")}
        for value in Product.Category.values
    ]
    return {"cart_count": sum(cart.values()), "categories": categories}
