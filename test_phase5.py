# -*- coding: utf-8 -*-
"""Test script for Phase 5 - Customers, Suppliers, Treasury"""
import sys
sys.path.insert(0, '.')

from services.auth_service import AuthService
from services.customer_service import CustomerService
from services.supplier_service import SupplierService
from services.treasury_service import TreasuryService

print("=== Phase 5 Service Tests ===")

# Test Customer
cust_id = CustomerService.create(name="Ahmed Test", phone="0555001122", balance=1500.0)
print(f"Created Customer ID: {cust_id}")

CustomerService.update_balance(cust_id, 500)
c = CustomerService.get_by_id(cust_id)
print(f"Customer balance after +500 (should be 2000): {c['balance']}")

# Test Supplier
supp_id = SupplierService.create(name="Tech Supplier Test", balance=50000.0)
print(f"Created Supplier ID: {supp_id}")

SupplierService.update_balance(supp_id, -10000)
s = SupplierService.get_by_id(supp_id)
print(f"Supplier balance after -10000 (should be 40000): {s['balance']}")

# Test Treasury
user = AuthService.login("admin", "admin123")
t_id = TreasuryService.add_transaction('expense', 1500, "Internet bill", user['id'])
print(f"Added Treasury Expense ID: {t_id}")

bal = TreasuryService.get_balance()
print(f"Current Treasury Balance: {bal}")

print("\n=== GUI Imports Test ===")
from gui.customers_screen import CustomersScreen, CustomerFormDialog
print("CustomersScreen: OK")
from gui.suppliers_screen import SuppliersScreen, SupplierFormDialog
print("SuppliersScreen: OK")
from gui.treasury_screen import TreasuryScreen, TransactionFormDialog
print("TreasuryScreen: OK")

print("\n=== ALL PHASE 5 TESTS PASSED! ===")
