# ShopSmart — Django E-commerce Portfolio Project

ShopSmart is a beginner-friendly full-stack online store built with Django, Python, Bootstrap 5, HTML, CSS, and JavaScript.

## Features
- Responsive product catalogue, product detail pages, search, and category filtering
- Session-based shopping cart with quantity updates and removal
- Checkout form and order/order-item records in the database
- Inventory decrement when an order is placed
- Django admin for managing categories, products, and orders
- Django's built-in login/logout views
- SQLite locally and PostgreSQL through `DATABASE_URL` in production
- WhiteNoise static-file serving and Render deployment configuration

## Run locally on Windows PowerShell

```powershell
cd path\to\shopsmart
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py makemigrations store
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ for the shop and http://127.0.0.1:8000/admin/ for the admin dashboard. Add categories and products in the admin. Add a public image URL if you want a product image; without one, the site shows a styled placeholder.

## Deploy on Render
1. Push this project to a GitHub repository.
2. In Render, create a Blueprint from the repository and use `render.yaml`, or create a Python web service manually.
3. Build command: `./build.sh`
4. Start command: `gunicorn shopsmart.wsgi:application`
5. Use a PostgreSQL database and set `DATABASE_URL`; set `SECRET_KEY` to a strong secret and `DEBUG` to `False`.
6. After the first deploy, create a superuser from Render's Shell using `python manage.py createsuperuser` if Shell is available.

## Important scope note
Checkout currently records a demo Cash on Delivery order; it does not take online card payments or send confirmation emails. Before using this for real customers, add payment-provider integration, robust shipping/tax rules, automated tests, privacy/security review, and production monitoring.

## Portfolio documentation
Describe the problem, key features, stack, screenshots, GitHub link, live demo link, challenges, and lessons learned. Do not claim payment integration unless it has actually been implemented and tested.
