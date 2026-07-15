# ChillGrill Ordering System

A restaurant ordering website with Stripe payment integration, built for a street food business in Thailand.

## Features
- Category-based menu system (shawarma, hot dogs, kebab, pizza, salads, snacks, desserts, drinks)
- Shopping cart and checkout flow
- Stripe Checkout integration — supports card payments, Apple Pay, and PromptPay (Thai payment method)
- Automatic receipt printing to a networked thermal printer
- Order tracking with unique order IDs

## Tech Stack
- Python / Flask (backend)
- HTML / CSS / JavaScript (frontend — no framework, built for speed and simplicity)
- Stripe Checkout API
- Socket programming for thermal printer integration

## Setup
1. Clone this repo
2. Install dependencies: `pip install flask stripe`
3. Copy `.env.example` to `.env` and fill in your Stripe keys
4. Run: `python server.py`

## Note
This is a portfolio showcase of the backend logic. Real API keys and business-specific configuration have been removed.
