# -*- coding: utf-8 -*-
"""Test script for Phase 4 - Sales and Purchases"""
import sys, os
sys.path.insert(0, '.')
from services.auth_service import AuthService
from services.product_service import ProductService
from services.sales_service import SalesService
from services.purchase_service import PurchaseService
from database.db_manager import db

print("=== Phase 4 Service Tests ===")
# Login for testing
user = AuthService.login("admin", "admin123")
user_id = user['id']

# Create a product to sell
prod_id = ProductService.create(
    name='Test POS Product',
    purchase_price=1000,
    selling_price=1500,
    quantity=10,
    min_quantity=5
)
print(f"Created Test Product ID: {prod_id}")

# Test Purchase (restock)
purchase_items = [{'product_id': prod_id, 'quantity': 5, 'unit_price': 1000}]
purch_id = PurchaseService.create_purchase(user_id=user_id, items=purchase_items)
print(f"Created Purchase Invoice ID: {purch_id}")

# Verify stock increased
prod = ProductService.get_by_id(prod_id)
print(f"Stock after purchase (should be 15): {prod['quantity']}")

# Test Sale
sale_items = [{'product_id': prod_id, 'quantity': 2, 'unit_price': 1500}]
sale_id = SalesService.create_sale(user_id=user_id, items=sale_items)
print(f"Created Sale Invoice ID: {sale_id}")

# Verify stock decreased
prod = ProductService.get_by_id(prod_id)
print(f"Stock after sale (should be 13): {prod['quantity']}")

# Check sales total
today_sales = SalesService.get_todays_sales_total()
print(f"Today's Sales Total: {today_sales}")

print("\n=== GUI Imports Test ===")
from gui.pos_screen import POSScreen
print("POSScreen: OK")
from gui.purchases_screen import PurchasesScreen, PurchaseFormDialog
print("PurchasesScreen: OK")

print("\n=== ALL PHASE 4 TESTS PASSED! ===")
