# Overview

Auto Accessories Store is a dynamic web application built with Django and Python. Customers can browse car accessories, filter them by category or search by name, open a product page, add items to a shopping cart, and finish a simulated checkout (no real payment is taken). An admin area lets the store owner add, edit, and delete products (including a product photo) and see the latest orders. The pages are built on the server: Django runs Python code, reads the SQLite database, and fills HTML templates with the results.

To start the test server on your computer:

1. Install Django: `pip install -r requirements.txt`
2. Create the database and the sample products: `python manage.py migrate`
3. Start the server: `python manage.py runserver`
4. Open **http://127.0.0.1:8000/** in your browser. The first page is the product catalog.

My purpose for writing this software was to practice how a real web application works from end to end as a software engineer: URL routing, views, templates, forms with validation, business rules (cart totals and stock checks), and a relational database with Django models.

[Software Demo Video](https://www.youtube.com/watch?v=kx2G2gSG8y4)

# Web Pages

| Page | Address | What is created dynamically |
|---|---|---|
| Catalog | `/` | The list of products from the database. It changes with the category filter and the search text the user types. Shows live stock. |
| Product details | `/product/<id>/` | The name, description, price, and stock of the chosen product, and an add-to-cart form limited to the available stock. |
| Cart | `/cart/` | The items saved in the user's session, each subtotal, and the total. The user can update quantities or remove items. |
| Checkout | `/checkout/` | The order summary and a form that is validated (name, email, address). When the order is placed, stock is reduced and the order is saved. |
| Order confirmation | `/order/<id>/` | The saved order: customer data, items, prices, and total. |
| Admin products | `/manage/` | All products with their stock, plus the latest orders. |
| Add / Edit product | `/manage/new/` and `/manage/<id>/edit/` | A form for the product, with an optional photo upload. Django validates the price, stock, and category before saving. |

How the pages connect: the Catalog links to Product details, which sends the user to the Cart after "Add to cart". The Cart leads to Checkout, and a successful checkout redirects to the Order confirmation. The "Admin" link in the menu opens the Admin products page, which links to the Add and Edit forms and returns there after saving.

# Development Environment

* Language: Python 3.10 or newer
* Web framework: Django 5.2 (URL routing, views, templates, forms, sessions, ORM)
* Libraries: Pillow (needed by Django to handle uploaded product photos)
* Database: SQLite (the file `db.sqlite3` is created by `python manage.py migrate`)
* Front end: HTML templates with the Django template language, and plain CSS
* Tests: Django `TestCase` (16 tests in `shop/tests.py`, run with `python manage.py test`)
* Tools: Visual Studio Code, Git, and GitHub

# Useful Websites

* [Django Documentation](https://docs.djangoproject.com/en/5.2/)
* [Django Tutorial: Writing your first app](https://docs.djangoproject.com/en/5.2/intro/tutorial01/)
* [Django Forms](https://docs.djangoproject.com/en/5.2/topics/forms/)
* [Django Models and Databases](https://docs.djangoproject.com/en/5.2/topics/db/models/)
* [Django Template Language](https://docs.djangoproject.com/en/5.2/ref/templates/language/)
* [Wikipedia: Django (web framework)](https://en.wikipedia.org/wiki/Django_(web_framework))

# Future Work

* Add a login so only the store owner can open the admin pages.
* Add several photos per product (a gallery).
* Add a real payment service and order emails.
* Add order status (pending, shipped) and a customer order history page.
* Deploy the app to a public web server.
