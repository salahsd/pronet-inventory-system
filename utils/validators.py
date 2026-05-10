# -*- coding: utf-8 -*-
"""
PRONET - Input Validators
التحقق من صحة المدخلات
"""

import re


def validate_required(value: str, field_name: str = "الحقل") -> tuple[bool, str]:
    """Check if a required field is not empty."""
    if not value or not value.strip():
        return False, f"{field_name} مطلوب"
    return True, ""


def validate_number(value: str, field_name: str = "الرقم",
                    allow_zero: bool = False, allow_negative: bool = False) -> tuple[bool, str]:
    """Validate that a value is a valid number."""
    try:
        num = float(value)
        if not allow_zero and num == 0:
            return False, f"{field_name} لا يمكن أن يكون صفراً"
        if not allow_negative and num < 0:
            return False, f"{field_name} لا يمكن أن يكون سالباً"
        return True, ""
    except (ValueError, TypeError):
        return False, f"{field_name} يجب أن يكون رقماً صحيحاً"


def validate_integer(value: str, field_name: str = "الرقم",
                     min_val: int = None, max_val: int = None) -> tuple[bool, str]:
    """Validate that a value is a valid integer within optional bounds."""
    try:
        num = int(value)
        if min_val is not None and num < min_val:
            return False, f"{field_name} يجب أن يكون {min_val} على الأقل"
        if max_val is not None and num > max_val:
            return False, f"{field_name} يجب أن لا يتجاوز {max_val}"
        return True, ""
    except (ValueError, TypeError):
        return False, f"{field_name} يجب أن يكون عدداً صحيحاً"


def validate_price(value: str, field_name: str = "السعر") -> tuple[bool, str]:
    """Validate that a value is a valid price (positive number)."""
    try:
        price = float(value)
        if price < 0:
            return False, f"{field_name} لا يمكن أن يكون سالباً"
        return True, ""
    except (ValueError, TypeError):
        return False, f"{field_name} يجب أن يكون رقماً صحيحاً"


def validate_phone(value: str) -> tuple[bool, str]:
    """Validate Algerian phone number format."""
    if not value or not value.strip():
        return True, ""  # Phone is optional
    
    # Remove spaces, dashes, and dots
    clean = re.sub(r'[\s\-\.]', '', value)
    
    # Accept Algerian phone formats: 05/06/07 + 8 digits, or +213...
    if re.match(r'^(0[567]\d{8}|\+213[567]\d{8})$', clean):
        return True, ""
    
    # Accept any number with 9-15 digits (international)
    if re.match(r'^\+?\d{9,15}$', clean):
        return True, ""
    
    return False, "رقم الهاتف غير صحيح"


def validate_barcode(value: str) -> tuple[bool, str]:
    """Validate barcode format."""
    if not value or not value.strip():
        return True, ""  # Barcode can be auto-generated
    
    # Barcode should be alphanumeric, 4-20 characters
    clean = value.strip()
    if not re.match(r'^[A-Za-z0-9\-]{4,20}$', clean):
        return False, "الباركود يجب أن يكون 4-20 حرف/رقم"
    return True, ""


def validate_username(value: str) -> tuple[bool, str]:
    """Validate username format."""
    if not value or not value.strip():
        return False, "اسم المستخدم مطلوب"
    
    clean = value.strip()
    if len(clean) < 3:
        return False, "اسم المستخدم يجب أن يكون 3 أحرف على الأقل"
    if len(clean) > 30:
        return False, "اسم المستخدم يجب أن لا يتجاوز 30 حرفاً"
    if not re.match(r'^[A-Za-z0-9_]+$', clean):
        return False, "اسم المستخدم يجب أن يحتوي على حروف إنجليزية وأرقام فقط"
    return True, ""


def validate_password(value: str) -> tuple[bool, str]:
    """Validate password strength."""
    if not value:
        return False, "كلمة المرور مطلوبة"
    if len(value) < 4:
        return False, "كلمة المرور يجب أن تكون 4 أحرف على الأقل"
    return True, ""


def format_currency(amount: float, symbol: str = "د.ج") -> str:
    """
    Format a number as currency.
    Example: 1500.50 -> '1,500.50 د.ج'
    """
    try:
        formatted = f"{amount:,.2f}"
        return f"{formatted} {symbol}"
    except (ValueError, TypeError):
        return f"0.00 {symbol}"


def format_quantity(qty: int) -> str:
    """Format quantity with comma separators."""
    try:
        return f"{int(qty):,}"
    except (ValueError, TypeError):
        return "0"
