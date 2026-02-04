# 🛒 Advanced E-commerce Backend (Django REST Framework)

## Overview
This project is an **API-first e-commerce backend** built using **Django and Django REST Framework**.

It focuses on **secure authentication, role-based access control, cart & order workflows**, and clean REST API design.  
The backend is designed to be consumed by any frontend (React, mobile app, etc.).

---

## Features Implemented

### Authentication & Users
- User registration & login
- JWT-based authentication
- Role-based access (admin vs customer)

### Products & Categories
- Product listing & detail APIs
- Product creation, update, delete
- Only **admin or product creator** can edit/delete
- Categories managed by admin

### Cart Management
- Add product to cart
- Update quantity
- Remove product from cart
- Cart scoped per authenticated user

### Orders
- Place order from cart
- Order history for customers
- Admin access to all orders

---

## Access Rules (Important)

| Action | Who Can Perform |
|------|----------------|
| View products | All users |
| Create product | Admin |
| Edit/Delete product | Admin / Product creator |
| Add to cart | Authenticated users |
| Place order | Authenticated users |
| View order history | Order owner / Admin |

Invalid actions are rejected at the API level.

---

## Tech Stack

- Python
- Django
- Django REST Framework
- JWT Authentication
- SQLite / PostgreSQL (configurable)

---

## Architecture Highlights

- API-first design
- Clean separation of apps (users, products, cart, orders)
- Permission-based access control
- Stateless authentication using JWT
- Scalable backend structure

---

## API Modules

- `/api/auth/`
- `/api/products/`
- `/api/categories/`
- `/api/cart/`
- `/api/orders/`

---

## Frontend Scope

This repository contains **backend implementation only**.  
The APIs are designed to be consumed by a React or mobile frontend.

---

## How to Run Locally

```bash
git clone <repo-url>
cd advanced-ecommerce
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
