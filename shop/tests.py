"""Automated tests for the Auto Accessories Store.

Run with:  python manage.py test
"""

from django.test import TestCase
from django.urls import reverse

from .models import Order, Product

VALID_CUSTOMER = {
    "customer_name": "Test Customer",
    "customer_email": "test@example.com",
    "shipping_address": "123 Example Street",
}


class StoreTests(TestCase):
    """Tests for the catalog, cart, checkout and admin pages.

    The sample products are created by the data migration. Django gives
    every test a clean copy of the database.
    """

    def stock_of(self, product_id):
        """Return the current stock of a product straight from the database."""
        return Product.objects.get(pk=product_id).stock

    def add_to_cart(self, product_id, quantity):
        """Send the add-to-cart form for a product."""
        return self.client.post(
            reverse("cart_add", args=[product_id]), {"quantity": quantity}
        )

    # --- Catalog -----------------------------------------------------------
    def test_catalog_lists_products(self):
        """The catalog page shows the sample products."""
        response = self.client.get(reverse("catalog"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Leather Seat Cover Set")

    def test_category_filter(self):
        """Filtering by category only shows products of that category."""
        response = self.client.get(reverse("catalog"), {"category": "Safety"})
        self.assertContains(response, "Emergency Safety Kit")
        self.assertNotContains(response, "Rubber Floor Mats")

    def test_search(self):
        """Searching by name only shows matching products."""
        response = self.client.get(reverse("catalog"), {"q": "dash"})
        self.assertContains(response, "Dash Camera")
        self.assertNotContains(response, "Steering Wheel Cover")

    def test_product_detail_and_404(self):
        """A real product opens; a missing product returns 404."""
        self.assertEqual(self.client.get(reverse("product_detail", args=[1])).status_code, 200)
        self.assertEqual(self.client.get(reverse("product_detail", args=[9999])).status_code, 404)

    # --- Cart --------------------------------------------------------------
    def test_add_to_cart_and_total(self):
        """Adding products to the cart calculates the correct total."""
        self.add_to_cart(3, 2)  # 15.00 each
        self.add_to_cart(7, 1)  # 12.75
        self.assertContains(self.client.get(reverse("cart")), "$42.75")

    def test_cannot_add_more_than_stock(self):
        """The cart rejects a quantity larger than the stock."""
        self.add_to_cart(5, 7)  # only 6 in stock
        self.assertContains(self.client.get(reverse("cart")), "Your cart is empty")

    def test_invalid_quantity_rejected(self):
        """The cart rejects zero, negative, text and empty quantities."""
        for bad in ["0", "-3", "abc", ""]:
            response = self.client.post(
                reverse("cart_add", args=[1]), {"quantity": bad}, follow=True
            )
            self.assertContains(response, "Quantity must be a whole number")

    def test_update_and_remove(self):
        """Updating a quantity changes the total; removing empties the cart."""
        self.add_to_cart(1, 2)
        self.client.post(reverse("cart_update", args=[1]), {"quantity": 3})
        self.assertContains(self.client.get(reverse("cart")), "$269.70")
        self.client.post(reverse("cart_remove", args=[1]))
        self.assertContains(self.client.get(reverse("cart")), "Your cart is empty")

    # --- Checkout ----------------------------------------------------------
    def test_checkout_with_empty_cart_redirects(self):
        """Checkout with an empty cart redirects away."""
        self.assertEqual(self.client.get(reverse("checkout")).status_code, 302)

    def test_checkout_validation(self):
        """Checkout rejects a bad name, email and address."""
        self.add_to_cart(1, 1)
        response = self.client.post(
            reverse("checkout"),
            {"customer_name": "A", "customer_email": "bad", "shipping_address": "x"},
        )
        self.assertContains(response, "Enter a valid email address")
        self.assertEqual(Order.objects.count(), 0)

    def test_successful_order_reduces_stock(self):
        """A valid order shows the confirmation, lowers stock and clears the cart."""
        before = self.stock_of(2)
        self.add_to_cart(2, 4)  # 34.50 each
        response = self.client.post(reverse("checkout"), VALID_CUSTOMER, follow=True)
        self.assertContains(response, "Your order is confirmed")
        self.assertContains(response, "$138.00")
        self.assertEqual(self.stock_of(2), before - 4)
        self.assertContains(self.client.get(reverse("cart")), "Your cart is empty")

    def test_stock_changed_after_adding_to_cart(self):
        """If stock drops after adding to the cart, checkout is refused."""
        self.add_to_cart(5, 5)
        Product.objects.filter(pk=5).update(stock=2)
        response = self.client.post(reverse("checkout"), VALID_CUSTOMER, follow=True)
        self.assertContains(response, "Not enough stock")
        self.assertEqual(self.stock_of(5), 2)
        self.assertEqual(Order.objects.count(), 0)

    # --- Admin -------------------------------------------------------------
    def test_admin_add_edit_delete(self):
        """The admin can add, edit and delete a product."""
        new = {"name": "Test Item", "category": "Interior", "price": "10.50",
               "stock": "5", "description": "Demo"}
        response = self.client.post(reverse("manage_new"), new, follow=True)
        self.assertContains(response, "<td>Test Item</td>")

        product = Product.objects.get(name="Test Item")
        new["name"] = "Renamed Item"
        response = self.client.post(
            reverse("manage_edit", args=[product.pk]), new, follow=True
        )
        self.assertContains(response, "<td>Renamed Item</td>")

        response = self.client.post(reverse("manage_delete", args=[product.pk]), follow=True)
        self.assertContains(response, "was deleted")
        self.assertNotContains(response, "<td>Renamed Item</td>")

    def test_admin_validation(self):
        """The admin form rejects invalid category, price and stock values."""
        bad = {"name": "", "category": "Nope", "price": "-1", "stock": "x", "description": ""}
        response = self.client.post(reverse("manage_new"), bad)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required")
        self.assertContains(response, "Ensure this value is greater than or equal to 0.01")
        self.assertContains(response, "Enter a whole number")

    def test_deleting_product_keeps_old_orders(self):
        """Old orders still show a product after it is deleted."""
        self.add_to_cart(3, 1)
        self.client.post(reverse("checkout"), VALID_CUSTOMER)
        self.client.post(reverse("manage_delete", args=[3]))
        order = Order.objects.get()
        response = self.client.get(reverse("order_confirmation", args=[order.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Steering Wheel Cover")
    def test_product_can_be_added_with_a_photo(self):
        """A product saved with a photo shows that photo in the catalog."""
        import shutil
        import tempfile
        from io import BytesIO

        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from PIL import Image

        # Build a tiny real PNG in memory and use a temporary media folder.
        buffer = BytesIO()
        Image.new("RGB", (10, 10), "blue").save(buffer, format="PNG")
        photo = SimpleUploadedFile("cover.png", buffer.getvalue(), content_type="image/png")
        media_dir = tempfile.mkdtemp()
        try:
            with override_settings(MEDIA_ROOT=media_dir):
                data = {
                    "name": "Photo Test Cover",
                    "category": "Interior",
                    "price": "10.00",
                    "stock": "5",
                    "description": "With a photo.",
                    "image": photo,
                }
                response = self.client.post(reverse("manage_new"), data)
                self.assertEqual(response.status_code, 302)
                product = Product.objects.get(name="Photo Test Cover")
                self.assertTrue(product.image)
                self.assertContains(self.client.get(reverse("catalog")), product.image.url)
        finally:
            shutil.rmtree(media_dir, ignore_errors=True)
