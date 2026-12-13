import hashlib
from decimal import Decimal
from functools import wraps

from flask import flash, redirect, url_for
from flask_login import current_user

def hash_password(password: str) -> str:
    return hashlib.md5((password or '').strip().encode('utf-8')).hexdigest()


def format_vnd(amount) -> str:
    if amount is None:
        return '0'
    return f"{float(amount):,.0f}".replace(',', '.')


def calculate_line_amounts(don_gia, ty_le_giam_gia, vat_percent):
    don_gia = Decimal(str(don_gia or 0))
    ty_le_giam = Decimal(str(ty_le_giam_gia or 0))
    vat_percent = Decimal(str(vat_percent or 0))

    tien_giam = (don_gia * ty_le_giam / Decimal('100')).quantize(Decimal('0.01'))
    tien_sau_giam = don_gia - tien_giam
    tien_vat = (tien_sau_giam * vat_percent / Decimal('100')).quantize(Decimal('0.01'))
    thanh_tien = (tien_sau_giam + tien_vat).quantize(Decimal('0.01'))

    return {
        'don_gia': don_gia,
        'tien_giam': tien_giam,
        'tien_sau_giam': tien_sau_giam,
        'tien_vat': tien_vat,
        'thanh_tien': thanh_tien,
    }


def role_required(*roles):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Vui lòng đăng nhập để thực hiện!','warning')
                return redirect(url_for('login_view'))
            if roles and current_user.vaiTro not in roles:
                flash('Bạn không có quyền truy cập chức năng này!', 'danger')
                return redirect(url_for('index'))
            return func(*args, **kwargs)
        return wrapper
    return decorator



