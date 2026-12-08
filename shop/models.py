"""Database tables for the Auto Accessories Store."""

from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Product(models.Model):
    """A car accessory that customers can buy."""

    class Category(models.TextChoices):
        """The allowed product categories."""

        INTERIOR = "Interior", "Interior"
        EXTERIOR = "Exterior", "Exterior"
        ELECTRONICS = "Electronics", "Electronics"
        CLEANING = "Cleaning", "Cleaning"
        SAFETY = "Safety", "Safety"

    # Category name -> emoji used as a simple "picture" for each product.
    ICONS = {
        "Interior": "🪑",
        "Exterior": "🚗",
        "Electronics": "🔌",
        "Cleaning": "🧽",
        "Safety": "🦺",
    }

    name = models.CharField(max_length=80)
    category = models.CharField(max_length=20, choices=Category.choices)
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    stock = models.PositiveIntegerField()
    description = models.TextField(max_length=500, blank=True)
    # Optional photo of the product. It is saved in the "media/products/" folder.
    image = models.ImageField(upload_to="products/", blank=True)

    @property
    def icon(self):
        """Return the emoji for this product's category."""
        return self.ICONS.get(self.category, "🛠️")

    def __str__(self):
        """Show the product name in the shell and error messages."""
        return self.name


class Order(models.Model):
    """A completed (simulated) purchase."""

    customer_name = models.CharField(max_length=80)
    customer_email = models.EmailField()
    shipping_address = models.CharField(max_length=200)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Show the order number."""
        return f"Order #{self.pk}"


class OrderItem(models.Model):
    """One product line inside an order.

    The name and price are copied here, so old orders stay correct even if
    the product is edited or deleted later.
    """

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    product_name = models.CharField(max_length=80)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField()

    @property
    def subtotal(self):
        """Return unit price multiplied by quantity."""
        return self.unit_price * self.quantity

    def __str__(self):
        """Show a short description of the line."""
        return f"{self.quantity} x {self.product_name}"
