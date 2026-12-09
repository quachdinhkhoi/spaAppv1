from datetime import date, datetime, timedelta
from decimal import Decimal
from sqlalchemy import extract, func, or_
from eapp import db
from eapp.models import (ChiTietHoaDon,ChiTietLichHen,DEFAULT_AVATAR,DichVu,HoaDon,KhachHang,KyThuatVien,LeTan,LichHen
,NguoiDung,NhanVien,PhieuDichVu,QuanLy,QuanTriVien,QuyDinh,ThuNgan,TrangThaiLichHen,VaiTro,)
from eapp.utils import calculate_line_amounts, hash_password


def authenticate(username: str, password: str):
    if not username or not password:
        return None
    hashed = hash_password(password)
    return NguoiDung.query.filter(
        NguoiDung.tenDangNhap == username.strip(),
        NguoiDung.matKhau == hashed,).first()


def get_user_by_id(user_id):
    if not user_id:
        return None
    return db.session.get(NguoiDung, int(user_id))


def register_khach_hang(ten_nd, sdt, email, ten_dang_nhap, mat_khau, avatar=None):
    ten_nd = (ten_nd or '').strip()
    sdt = (sdt or '').strip()
    email = (email or '').strip()
    ten_dang_nhap = (ten_dang_nhap or '').strip()

    if not all([ten_nd, sdt, email, ten_dang_nhap, mat_khau]):
        raise ValueError('Vui lòng nhập đầy đủ thông tin bắt buộc!')

    if NguoiDung.query.filter_by(tenDangNhap=ten_dang_nhap).first():
        raise ValueError('Tên đăng nhập đã tồn tại!')

    kh = KhachHang(
        tenND=ten_nd,
        sdt=sdt,
        email=email,
        tenDangNhap=ten_dang_nhap,
        matKhau=hash_password(mat_khau),
        avatar=avatar or DEFAULT_AVATAR,
    )
    db.session.add(kh)
    db.session.commit()
    return kh


def change_password(user, mat_khau_cu, mat_khau_moi):
    if user.matKhau != hash_password(mat_khau_cu):
        raise ValueError('Mật khẩu hiện tại không chính xác!')
    if not mat_khau_moi or len(mat_khau_moi.strip()) < 8:
        raise ValueError('Mật khẩu mới phải có ít nhất 8 ký tự!')
    user.matKhau = hash_password(mat_khau_moi)
    db.session.commit()


def load_dich_vu(kw=None, include_inactive=False):
    query = DichVu.query
    if not include_inactive:
        query = query.filter(DichVu.trangThai == True)
    if kw:
        kw = kw.strip()
        query = query.filter(
            or_(
                DichVu.tenDV.contains(kw),
                DichVu.moTa.contains(kw),
            )
        )
    return query.order_by(DichVu.maDV.asc()).all()


def get_dich_vu(ma_dv):
    return db.session.get(DichVu, int(ma_dv))


