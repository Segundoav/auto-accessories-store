"""Views of the Auto Accessories Store.

Each view receives a web request, reads or changes the database, and returns
an HTML page built from a template.
"""

from decimal import Decimal

from django.contrib import messages
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CheckoutForm, ProductForm
from .models import Order, OrderItem, Product


class StockError(Exception):
    """Raised when a product does not have enough stock at checkout."""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def parse_int(value, default=None):
    """Convert a form value to int, or return default if it is not a number."""
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


def get_cart_items(request):
    """Return (items, total) for the cart stored in the session.

    Each item is a dict with the product, quantity and subtotal. Products
    that no longer exist are removed from the cart.
    """
    cart = request.session.get("cart", {})
    items = []
    total = Decimal("0.00")
    for product_id, quantity in list(cart.items()):
        product = Product.objects.filter(pk=product_id).first()
        if product is None:
            cart.pop(product_id)
            request.session.modified = True
            continue
        subtotal = product.price * quantity
        items.append({"product": product, "quantity": quantity, "subtotal": subtotal})
        total += subtotal
    return items, total


# ---------------------------------------------------------------------------
# Store pages
# ---------------------------------------------------------------------------

def catalog(request):
    """Show the product catalog, with optional category filter and search."""
    category = request.GET.get("category", "").strip()
    search = request.GET.get("q", "").strip()

    products = Product.objects.all()
    if category in Product.Category.values:
        products = products.filter(category=category)
    else:
        category = ""
    if search:
        products = products.filter(name__icontains=search)

    context = {
        "products": products.order_by("name"),
        "selected_category": category,
        "search": search,
    }
    return render(request, "shop/catalog.html", context)


def product_detail(request, product_id):
    """Show one product with an add-to-cart form."""
    product = get_object_or_404(Product, pk=product_id)
    return render(request, "shop/product.html", {"product": product})


def cart(request):
    """Show the shopping cart."""
    items, total = get_cart_items(request)
    return render(request, "shop/cart.html", {"items": items, "total": total})


@require_POST
def cart_add(request, product_id):
    """Add a product to the cart, checking quantity and stock."""
    product = get_object_or_404(Product, pk=product_id)
    quantity = parse_int(request.POST.get("quantity"), default=0)

    if quantity < 1:
        messages.error(request, "Quantity must be a whole number of at least 1.")
        return redirect("product_detail", product_id=product_id)

    cart_data = request.session.get("cart", {})
    already_in_cart = cart_data.get(str(product_id), 0)
    if already_in_cart + quantity > product.stock:
        available = max(product.stock - already_in_cart, 0)
        messages.error(
            request, f"Only {available} more unit(s) of {product.name} available."
        )
        return redirect("product_detail", product_id=product_id)

    cart_data[str(product_id)] = already_in_cart + quantity
    request.session["cart"] = cart_data
    messages.success(request, f"Added {quantity} x {product.name} to your cart.")
    return redirect("cart")


@require_POST
def cart_update(request, product_id):
    """Change the quantity of a cart item (0 removes it)."""
    product = get_object_or_404(Product, pk=product_id)
    quantity = parse_int(request.POST.get("quantity"))
    cart_data = request.session.get("cart", {})

    if quantity is None or quantity < 0:
        messages.error(request, "Quantity must be a whole number of 0 or more.")
    elif quantity > product.stock:
        messages.error(
            request, f"Only {product.stock} unit(s) of {product.name} in stock."
        )
    elif quantity == 0:
        cart_data.pop(str(product_id), None)
        request.session["cart"] = cart_data
        messages.success(request, f"Removed {product.name} from your cart.")
    else:
        cart_data[str(product_id)] = quantity
        request.session["cart"] = cart_data
        messages.success(request, "Cart updated.")
    return redirect("cart")


@require_POST
def cart_remove(request, product_id):
    """Remove a product from the cart."""
    cart_data = request.session.get("cart", {})
    cart_data.pop(str(product_id), None)
    request.session["cart"] = cart_data
    messages.success(request, "Item removed from your cart.")
    return redirect("cart")


def checkout(request):
    """Show the checkout form and place the order."""
    items, total = get_cart_items(request)
    if not items:
        messages.error(request, "Your cart is empty.")
        return redirect("catalog")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                order = place_order(form.cleaned_data, items, total)
            except StockError as error:
                messages.error(request, f"{error} Please update your cart.")
                return redirect("cart")
            request.session.pop("cart", None)
            return redirect("order_confirmation", order_id=order.pk)
    else:
        form = CheckoutForm()

    return render(
        request, "shop/checkout.html", {"form": form, "items": items, "total": total}
    )


def place_order(data, items, total):
    """Save the order and reduce stock. Everything succeeds or nothing is saved."""
    with transaction.atomic():
        for item in items:
            product = item["product"]
            # The filter makes sure stock never goes below zero.
            updated = Product.objects.filter(
                pk=product.pk, stock__gte=item["quantity"]
            ).update(stock=F("stock") - item["quantity"])
            if updated == 0:
                raise StockError(f"Not enough stock for {product.name}.")

        order = Order.objects.create(
            customer_name=data["customer_name"],
            customer_email=data["customer_email"],
            shipping_address=data["shipping_address"],
            total=total,
        )
        OrderItem.objects.bulk_create(
            [
                OrderItem(
                    order=order,
                    product=item["product"],
                    product_name=item["product"].name,
                    unit_price=item["product"].price,
                    quantity=item["quantity"],
                )
                for item in items
            ]
        )
    return order


def order_confirmation(request, order_id):
    """Show the order confirmation page."""
    order = get_object_or_404(Order, pk=order_id)
    return render(
        request,
        "shop/confirmation.html",
        {"order": order, "items": order.items.all()},
    )


# ---------------------------------------------------------------------------
# Admin pages (at /manage/)
# ---------------------------------------------------------------------------

def manage(request):
    """List all products with stock and edit/delete buttons, plus latest orders."""
    context = {
        "products": Product.objects.order_by("id"),
        "orders": Order.objects.order_by("-id")[:10],
    }
    return render(request, "shop/manage.html", context)


def manage_new(request):
    """Add a new product."""
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"Product '{product.name}' was added.")
            return redirect("manage")
    else:
        form = ProductForm()
    return render(request, "shop/product_form.html", {"form": form, "mode": "new"})


def manage_edit(request, product_id):
    """Edit an existing product."""
    product = get_object_or_404(Product, pk=product_id)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"Product '{product.name}' was updated.")
            return redirect("manage")
    else:
        form = ProductForm(instance=product)
    return render(request, "shop/product_form.html", {"form": form, "mode": "edit"})


@require_POST
def manage_delete(request, product_id):
    """Delete a product. Old orders keep the product name and price."""
    product = get_object_or_404(Product, pk=product_id)
    name = product.name
    product.delete()
    messages.success(request, f"Product '{name}' was deleted.")
    return redirect("manage")
