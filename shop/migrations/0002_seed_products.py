"""Add the 10 sample products so the catalog is not empty on first run."""

from decimal import Decimal

from django.db import migrations

SAMPLE_PRODUCTS = [
    ("Leather Seat Cover Set", "Interior", "89.90", 12, "Universal fit front and rear seat covers in black leather."),
    ("Rubber Floor Mats", "Interior", "34.50", 25, "Heavy-duty, waterproof mats with a non-slip back."),
    ("Steering Wheel Cover", "Interior", "15.00", 40, "Soft grip cover that fits most 14-15 inch steering wheels."),
    ("LED Headlight Bulbs", "Exterior", "49.99", 18, "Pair of bright white LED bulbs, easy plug-and-play install."),
    ("Roof Cargo Carrier", "Exterior", "129.00", 6, "Aerodynamic 400-liter cargo box with a lock."),
    ("Car Phone Mount", "Electronics", "19.99", 50, "Dashboard mount with a strong grip and 360 degree rotation."),
    ("Dual USB Car Charger", "Electronics", "12.75", 60, "Fast-charging adapter with two USB ports."),
    ("Dash Camera 1080p", "Electronics", "74.00", 9, "Full HD dash cam with night vision and loop recording."),
    ("Microfiber Cleaning Kit", "Cleaning", "22.40", 30, "Towels, brushes and a spray bottle for a full interior clean."),
    ("Emergency Safety Kit", "Safety", "39.95", 15, "Reflective triangle, first aid kit, jumper cables and flashlight."),
]


def add_products(apps, schema_editor):
    """Create the sample products."""
    Product = apps.get_model("shop", "Product")
    for name, category, price, stock, description in SAMPLE_PRODUCTS:
        Product.objects.create(
            name=name,
            category=category,
            price=Decimal(price),
            stock=stock,
            description=description,
        )


def remove_products(apps, schema_editor):
    """Delete the sample products (used when the migration is reversed)."""
    Product = apps.get_model("shop", "Product")
    Product.objects.filter(name__in=[p[0] for p in SAMPLE_PRODUCTS]).delete()


class Migration(migrations.Migration):
    """Data migration that inserts the sample products."""

    dependencies = [("shop", "0001_initial")]

    operations = [migrations.RunPython(add_products, remove_products)]
