"""Forms (with validation) used by the Auto Accessories Store."""

from django import forms

from .models import Product


class ProductForm(forms.ModelForm):
    """Admin form to add or edit a product. Django validates every field."""

    class Meta:
        model = Product
        fields = ["name", "category", "price", "stock", "description", "image"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}


class CheckoutForm(forms.Form):
    """Checkout form for the customer's contact and shipping data."""

    customer_name = forms.CharField(label="Full name", min_length=2, max_length=80)
    customer_email = forms.EmailField(label="Email")
    shipping_address = forms.CharField(
        label="Shipping address",
        min_length=5,
        max_length=200,
        widget=forms.Textarea(attrs={"rows": 3}),
    )
