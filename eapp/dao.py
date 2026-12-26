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


def change_password(user, mat_khau_cu, mat_khau_moi):
    if user.matKhau != hash_password(mat_khau_cu):
        raise ValueError('Mật khẩu hiện tại không chính xác!')
    if not mat_khau_moi or len(mat_khau_moi.strip()) < 8:
        raise ValueError('Mật khẩu mới phải có ít nhất 8 ký tự!')
    user.matKhau = hash_password(mat_khau_moi)
    db.session.commit()


#================================================================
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

def create_nhan_vien(ten_nd, sdt, email, ten_dang_nhap, mat_khau, vai_tro: VaiTro, cccd=None, ngay_vao_lam=None):
    role_cls_map = {
        VaiTro.LE_TAN: LeTan,
        VaiTro.KY_THUAT_VIEN: KyThuatVien,
        VaiTro.THU_NGAN: ThuNgan,
        VaiTro.QUAN_LY: QuanLy,
        VaiTro.QUAN_TRI_VIEN: QuanTriVien,
    }
    cls = role_cls_map.get(vai_tro)
    if not cls:
        raise ValueError('Vai trò nhân viên không hợp lệ!')

    if NguoiDung.query.filter_by(tenDangNhap=ten_dang_nhap.strip()).first():
        raise ValueError('Tên đăng nhập đã tồn tại!')
    if cccd and NhanVien.query.filter_by(cccd=cccd.strip()).first():
        raise ValueError('Số CCCD đã tồn tại!')

    nv = cls(
        tenND=ten_nd.strip(),
        sdt=sdt.strip(),
        email=email.strip(),
        tenDangNhap=ten_dang_nhap.strip(),
        matKhau=hash_password(mat_khau),
        avatar=DEFAULT_AVATAR,
        ngayVaoLam=ngay_vao_lam or date.today(),
        trangThai=True,
        cccd=cccd.strip() if cccd else None,
    )
    db.session.add(nv)
    db.session.commit()
    return nv


def get_or_create_khach_hang(ten_nd, sdt, email=None):
    ten_nd = (ten_nd or '').strip()
    sdt = (sdt or '').strip()
    if not ten_nd or not sdt:
        raise ValueError('Vui lòng nhập họ tên và số điện thoại khách hàng!')

    existing = KhachHang.query.filter(KhachHang.sdt == sdt).first()
    if existing:
        if ten_nd and existing.tenND != ten_nd:
            existing.tenND = ten_nd
            db.session.commit()
        return existing

    base_username = f"kh_{sdt}"
    username = base_username
    idx = 1
    while NguoiDung.query.filter_by(tenDangNhap=username).first():
        idx += 1
        username = f"{base_username}_{idx}"

    kh = KhachHang(
        tenND=ten_nd,
        sdt=sdt,
        email=(email or f"{username}@spa.local").strip(),
        tenDangNhap=username,
        matKhau=hash_password('123456'),
        avatar=DEFAULT_AVATAR,
    )
    db.session.add(kh)
    db.session.commit()
    return kh


def load_khach_hang(kw=None):
    query = KhachHang.query
    if kw:
        kw = kw.strip()
        query = query.filter(
            or_(
                KhachHang.tenND.contains(kw),
                KhachHang.sdt.contains(kw),
                KhachHang.email.contains(kw),
            )
        )
    return query.order_by(KhachHang.maKH.desc()).all()


def load_nhan_vien(kw=None, vai_tro=None):
    query = NhanVien.query
    if vai_tro:
        query = query.filter(NhanVien.vaiTro == vai_tro)
    if kw:
        kw = kw.strip()
        query = query.filter(
            or_(
                NhanVien.tenND.contains(kw),
                NhanVien.sdt.contains(kw),
                NhanVien.cccd.contains(kw),
            )
        )
    return query.order_by(NhanVien.maNV.asc()).all()


#====================================================================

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


def save_dich_vu(ten_dv, gia_dv, thoi_luong_dv, mo_ta='', trang_thai=True, ma_dv=None):
    qd = get_active_quy_dinh()
    ten_dv = (ten_dv or '').strip()
    gia = Decimal(str(gia_dv))
    thoi_luong = int(thoi_luong_dv)

    if not ten_dv:
        raise ValueError('Tên dịch vụ không được để trống!')
    if gia <= 0:
        raise ValueError('Giá dịch vụ phải lớn hơn 0!')
    if thoi_luong < qd.thoiLuongToiThieu or thoi_luong > qd.thoiLuongToiDa:
        raise ValueError(
            f'Thời lượng dịch vụ phải từ {qd.thoiLuongToiThieu} đến {qd.thoiLuongToiDa} phút theo quy định!'
        )

    if ma_dv:
        dv = get_dich_vu(ma_dv)
        if not dv:
            raise ValueError('Không tìm thấy dịch vụ!')
        dv.tenDV = ten_dv
        dv.giaDV = gia
        dv.thoiLuongDV = thoi_luong
        dv.moTa = mo_ta
        dv.trangThai = bool(trang_thai)
    else:
        dv = DichVu(
            tenDV=ten_dv,
            giaDV=gia,
            thoiLuongDV=thoi_luong,
            moTa=mo_ta,
            trangThai=bool(trang_thai),
        )
        db.session.add(dv)

    db.session.commit()
    return dv


def get_dich_vu(ma_dv):
    return db.session.get(DichVu, int(ma_dv))

#============================================================================

class DefaultQuyDinh:
    vatMacDinh = Decimal('10.00')
    gioiHanKhachCuaNV = 5
    chinhSachMaGiamGia = 1
    giamGiaToiDa = 20
    thoiLuongToiThieu = 15
    thoiLuongToiDa = 120


def get_active_quy_dinh():
    qd = QuyDinh.query.filter_by(trangThai=True).order_by(QuyDinh.maQuyDinh.desc()).first()
    return qd if qd else DefaultQuyDinh()


#============================================================================

INACTIVE_APPOINTMENT_STATUSES = [TrangThaiLichHen.DA_HUY, TrangThaiLichHen.DA_TU_CHOI]

def count_khach_trong_ngay(ma_ktv, target_date: date, exclude_lich_hen_id=None) -> int:
    start_day = datetime.combine(target_date, datetime.min.time())
    end_day = datetime.combine(target_date, datetime.max.time())

    query = (
        db.session.query(func.count(func.distinct(ChiTietLichHen.maLichHen)))
        .join(LichHen, ChiTietLichHen.maLichHen == LichHen.maLH)
        .filter(
            ChiTietLichHen.maKyThuatVien == ma_ktv,
            ChiTietLichHen.thoiGianBatDau >= start_day,
            ChiTietLichHen.thoiGianBatDau <= end_day,
            ~LichHen.trangThai.in_(INACTIVE_APPOINTMENT_STATUSES),
        )
    )
    if exclude_lich_hen_id:
        query = query.filter(ChiTietLichHen.maLichHen != exclude_lich_hen_id)
    return query.scalar() or 0


def has_time_conflict(ma_ktv, bat_dau: datetime, ket_thuc: datetime, exclude_ct_id=None, exclude_lh_id=None) -> bool:
    query = (
        ChiTietLichHen.query
        .join(LichHen, ChiTietLichHen.maLichHen == LichHen.maLH)
        .filter(
            ChiTietLichHen.maKyThuatVien == ma_ktv,
            ~LichHen.trangThai.in_(INACTIVE_APPOINTMENT_STATUSES),
            ChiTietLichHen.thoiGianBatDau < ket_thuc,
            ChiTietLichHen.thoiGianKetThuc > bat_dau,
        )
    )
    if exclude_ct_id:
        query = query.filter(ChiTietLichHen.maChiTietLH != exclude_ct_id)
    if exclude_lh_id:
        query = query.filter(ChiTietLichHen.maLichHen != exclude_lh_id)
    return query.first() is not None


def check_ktv_hop_le(ma_ktv, bat_dau: datetime, ket_thuc: datetime, exclude_ct_id=None, exclude_lh_id=None):
    ktv = db.session.get(KyThuatVien, int(ma_ktv))
    if not ktv or not ktv.trangThai:
        return False, 'Kỹ thuật viên không tồn tại hoặc đã ngừng làm việc.'

    qd = get_active_quy_dinh()
    so_khach = count_khach_trong_ngay(ktv.maKTV, bat_dau.date(), exclude_lich_hen_id=exclude_lh_id)
    if so_khach >= qd.gioiHanKhachCuaNV:
        return False, f'Kỹ thuật viên {ktv.tenND} đã đạt giới hạn {qd.gioiHanKhachCuaNV} khách/ngày.'

    if has_time_conflict(ktv.maKTV, bat_dau, ket_thuc, exclude_ct_id=exclude_ct_id, exclude_lh_id=exclude_lh_id):
        return False, f'Kỹ thuật viên {ktv.tenND} bị trùng lịch vào khung giờ này.'

    return True, f'Còn trống ({so_khach}/{qd.gioiHanKhachCuaNV} khách/ngày)'


def get_available_ktvs(bat_dau: datetime, thoi_luong_phut: int, exclude_ct_id=None, exclude_lh_id=None):
    qd = get_active_quy_dinh()
    ket_thuc = bat_dau + timedelta(minutes=int(thoi_luong_phut))
    ktvs = KyThuatVien.query.filter_by(trangThai=True).order_by(KyThuatVien.tenND.asc()).all()

    results = []
    for ktv in ktvs:
        so_khach = count_khach_trong_ngay(ktv.maKTV, bat_dau.date(), exclude_lich_hen_id=exclude_lh_id)
        ok, msg = check_ktv_hop_le(ktv.maKTV, bat_dau, ket_thuc, exclude_ct_id=exclude_ct_id, exclude_lh_id=exclude_lh_id)
        results.append({
            'maKTV': ktv.maKTV,
            'tenND': ktv.tenND,
            'so_khach': so_khach,
            'gioi_han': qd.gioiHanKhachCuaNV,
            'available': ok,
            'reason': msg,
        })
    return results


def create_lich_hen( khach_hang_id: int, dich_vu_ids: list, bat_dau: datetime,ma_ktv=None, ma_le_tan=None,
    ghi_chu=None,auto_confirm=False,nguoi_cap_nhat=None,):
    if not dich_vu_ids:
        raise ValueError('Vui lòng chọn ít nhất một dịch vụ!')
    if bat_dau < datetime.now() - timedelta(minutes=5):
        raise ValueError('Thời gian đặt lịch không được ở quá khứ!')

    services = [get_dich_vu(dv_id) for dv_id in dich_vu_ids]
    services = [s for s in services if s is not None and s.trangThai]
    if not services:
        raise ValueError('Dịch vụ được chọn không hợp lệ!')

    total_duration = sum(s.thoiLuongDV for s in services)
    ket_thuc_tong = bat_dau + timedelta(minutes=total_duration)

    if auto_confirm and not ma_ktv:
        raise ValueError('Lễ tân cần chọn kỹ thuật viên thực hiện khi xác nhận đặt lịch trực tiếp!')

    if ma_ktv:
        ok, msg = check_ktv_hop_le(int(ma_ktv), bat_dau, ket_thuc_tong)
        if not ok:
            raise ValueError(msg)

    lh = LichHen(
        ngayDat=bat_dau,
        trangThai=TrangThaiLichHen.DA_XAC_NHAN if auto_confirm else TrangThaiLichHen.CHO_XAC_NHAN,
        ghiChu=(ghi_chu or '').strip() or None,
        maKhachHang=int(khach_hang_id),
        maLeTan=int(ma_le_tan) if ma_le_tan else None,
        ngayCapNhat=datetime.now(),
        nguoiCapNhat=nguoi_cap_nhat,
    )
    db.session.add(lh)
    db.session.flush()

    cursor = bat_dau
    for dv in services:
        end_t = cursor + timedelta(minutes=dv.thoiLuongDV)
        ct = ChiTietLichHen(
            thoiLuong=dv.thoiLuongDV,
            thoiGianBatDau=cursor,
            thoiGianKetThuc=end_t,
            donGiaApDung=dv.giaDV,
            maDichVu=dv.maDV,
            maLichHen=lh.maLH,
            maKyThuatVien=int(ma_ktv) if ma_ktv else None,
        )
        db.session.add(ct)
        cursor = end_t

    db.session.commit()
    return lh


def load_lich_hen(trang_thai=None, ma_ktv=None, ngay=None, kw=None, ma_kh=None):
    query = LichHen.query.join(KhachHang, LichHen.maKhachHang == KhachHang.maKH)

    if trang_thai:
        query = query.filter(LichHen.trangThai == trang_thai)

    if ma_kh:
        query = query.filter(LichHen.maKhachHang == int(ma_kh))

    if ma_ktv:
        query = query.filter(
            LichHen.chiTietLH.any(ChiTietLichHen.maKyThuatVien == int(ma_ktv))
        )

    if ngay:
        if isinstance(ngay, str):
            ngay = datetime.strptime(ngay, '%Y-%m-%d').date()
        start_day = datetime.combine(ngay, datetime.min.time())
        end_day = datetime.combine(ngay, datetime.max.time())
        query = query.filter(LichHen.ngayDat >= start_day, LichHen.ngayDat <= end_day)

    if kw:
        kw = kw.strip()
        query = query.filter(
            or_(
                KhachHang.tenND.contains(kw),
                KhachHang.sdt.contains(kw),
            )
        )
    return query.order_by(LichHen.ngayDat.desc(), LichHen.maLH.desc()).all()


def get_lich_hen(ma_lh):
    return db.session.get(LichHen, int(ma_lh))


def confirm_lich_hen(ma_lh, ma_le_tan, ma_ktv, nguoi_cap_nhat):
    lh = get_lich_hen(ma_lh)
    if not lh:
        raise ValueError('Không tìm thấy lịch hẹn!')
    if lh.trangThai != TrangThaiLichHen.CHO_XAC_NHAN:
        raise ValueError('Chỉ có thể xác nhận lịch hẹn đang ở trạng thái Chờ xác nhận!')
    if not ma_ktv:
        raise ValueError('Vui lòng chọn nhân viên kỹ thuật thực hiện!')

    for ct in lh.chiTietLH:
        ok, msg = check_ktv_hop_le(int(ma_ktv), ct.thoiGianBatDau, ct.thoiGianKetThuc, exclude_lh_id=lh.maLH)
        if not ok:
            raise ValueError(msg)
        ct.maKyThuatVien = int(ma_ktv)

    lh.trangThai = TrangThaiLichHen.DA_XAC_NHAN
    lh.maLeTan = int(ma_le_tan)
    lh.ngayCapNhat = datetime.now()
    lh.nguoiCapNhat = nguoi_cap_nhat
    db.session.commit()
    return lh


def reject_lich_hen(ma_lh, ma_le_tan, nguoi_cap_nhat):
    lh = get_lich_hen(ma_lh)
    if not lh:
        raise ValueError('Không tìm thấy lịch hẹn!')
    if lh.trangThai != TrangThaiLichHen.CHO_XAC_NHAN:
        raise ValueError('Chỉ có thể từ chối lịch hẹn đang chờ xác nhận!')
    lh.trangThai = TrangThaiLichHen.DA_TU_CHOI
    lh.maLeTan = int(ma_le_tan)
    lh.ngayCapNhat = datetime.now()
    lh.nguoiCapNhat = nguoi_cap_nhat
    db.session.commit()
    return lh


def cancel_lich_hen(ma_lh, nguoi_cap_nhat):
    lh = get_lich_hen(ma_lh)
    if not lh:
        raise ValueError('Không tìm thấy lịch hẹn!')
    if lh.trangThai in [TrangThaiLichHen.HOAN_THANH, TrangThaiLichHen.DA_HUY]:
        raise ValueError('Không thể hủy lịch hẹn này!')
    lh.trangThai = TrangThaiLichHen.DA_HUY
    lh.ngayCapNhat = datetime.now()
    lh.nguoiCapNhat = nguoi_cap_nhat
    db.session.commit()
    return lh


#==============================================================================

def load_lich_phan_cong(ma_ktv, trang_thai=None, ngay=None, kw=None):
    query = (
        ChiTietLichHen.query
        .join(LichHen, ChiTietLichHen.maLichHen == LichHen.maLH)
        .join(KhachHang, LichHen.maKhachHang == KhachHang.maKH)
        .filter(
            ChiTietLichHen.maKyThuatVien == int(ma_ktv),
            LichHen.trangThai.in_([
                TrangThaiLichHen.DA_XAC_NHAN,
                TrangThaiLichHen.DANG_THUC_HIEN,
                TrangThaiLichHen.HOAN_THANH,
            ]),
        )
    )
    if trang_thai:
        query = query.filter(LichHen.trangThai == trang_thai)
    if ngay:
        if isinstance(ngay, str):
            ngay = datetime.strptime(ngay, '%Y-%m-%d').date()
        start_day = datetime.combine(ngay, datetime.min.time())
        end_day = datetime.combine(ngay, datetime.max.time())
        query = query.filter(ChiTietLichHen.thoiGianBatDau >= start_day, ChiTietLichHen.thoiGianBatDau <= end_day)
    if kw:
        kw = kw.strip()
        query = query.filter(
            or_(
                KhachHang.tenND.contains(kw),
                KhachHang.sdt.contains(kw),
            )
        )
    return query.order_by(ChiTietLichHen.thoiGianBatDau.desc()).all()


def get_chi_tiet_lich_hen(ma_ct_lh):
    return db.session.get(ChiTietLichHen, int(ma_ct_lh))


def save_phieu_dich_vu(ma_ktv, ma_ct_lh, thoi_luong_thuc_te, ghi_chu, phan_hoi_kh, trang_thai_lh, nguoi_cap_nhat):
    ct = get_chi_tiet_lich_hen(ma_ct_lh)
    if not ct:
        raise ValueError('Không tìm thấy chi tiết lịch hẹn!')
    if ct.maKyThuatVien != int(ma_ktv):
        raise ValueError('Bạn không được phân công thực hiện dịch vụ này!')

    qd = get_active_quy_dinh()
    thoi_luong = int(thoi_luong_thuc_te)
    if thoi_luong < qd.thoiLuongToiThieu or thoi_luong > qd.thoiLuongToiDa:
        raise ValueError(
            f'Thời lượng thực tế phải từ {qd.thoiLuongToiThieu} đến {qd.thoiLuongToiDa} phút theo quy định!'
        )

    if ct.phieuDichVu:
        pdv = ct.phieuDichVu
        pdv.thoiLuongThucTe = thoi_luong
        pdv.ghiChu = (ghi_chu or '').strip()
        pdv.phanHoiKH = (phan_hoi_kh or '').strip()
        pdv.ngayLap = datetime.now()
    else:
        pdv = PhieuDichVu(
            ngayLap=datetime.now(),
            thoiLuongThucTe=thoi_luong,
            giaDV=ct.donGiaApDung,
            ghiChu=(ghi_chu or '').strip(),
            phanHoiKH=(phan_hoi_kh or '').strip(),
            maKTV=int(ma_ktv),
            maChiTietLH=ct.maChiTietLH,
        )
        db.session.add(pdv)

    if trang_thai_lh in [TrangThaiLichHen.DANG_THUC_HIEN, TrangThaiLichHen.HOAN_THANH]:
        ct.lichHen.trangThai = trang_thai_lh
    else:
        ct.lichHen.trangThai = TrangThaiLichHen.HOAN_THANH

    ct.lichHen.ngayCapNhat = datetime.now()
    ct.lichHen.nguoiCapNhat = nguoi_cap_nhat
    db.session.commit()
    return pdv

# ==============================================================================
def load_lich_hen_cho_thanh_toan():
    """Các lịch hẹn đã hoàn thành, đã lập phiếu dịch vụ và chưa có hóa đơn."""
    appointments = (
        LichHen.query
        .filter(LichHen.trangThai == TrangThaiLichHen.HOAN_THANH)
        .order_by(LichHen.ngayDat.desc())
        .all()
    )
    results = []
    for lh in appointments:
        if lh.hoaDon:
            continue
        has_pdv = any(ct.phieuDichVu is not None for ct in lh.chiTietLH)
        if has_pdv:
            results.append(lh)
    return results


def create_hoa_don(ma_thu_ngan, ma_lh, ty_le_giam_by_pdv: dict):
    lh = get_lich_hen(ma_lh)
    if not lh:
        raise ValueError('Không tìm thấy lịch hẹn!')
    if lh.trangThai != TrangThaiLichHen.HOAN_THANH:
        raise ValueError('Lịch hẹn chưa hoàn thành nên chưa thể lập hóa đơn!')
    if lh.hoaDon:
        raise ValueError('Lịch hẹn này đã được lập hóa đơn thanh toán!')

    pdvs = [ct.phieuDichVu for ct in lh.chiTietLH if ct.phieuDichVu is not None]
    if not pdvs:
        raise ValueError('Chưa có phiếu dịch vụ nào được lập cho lịch hẹn này!')

    qd = get_active_quy_dinh()
    vat_pct = Decimal(str(qd.vatMacDinh))

    tong_dv = Decimal('0')
    tong_giam = Decimal('0')
    tong_vat = Decimal('0')
    tong_thanh_toan = Decimal('0')

    hd = HoaDon(
        trangThaiThanhToan=True,
        ngayLapHoaDon=datetime.now(),
        ngayThanhToan=datetime.now(),
        maThuNgan=int(ma_thu_ngan),
        maLichHen=lh.maLH,
    )
    db.session.add(hd)
    db.session.flush()

    for pdv in pdvs:
        rate = int(ty_le_giam_by_pdv.get(str(pdv.maPhieuDichVu), 0) or 0)
        if rate < 0:
            raise ValueError('Tỷ lệ giảm giá không được âm!')
        if qd.chinhSachMaGiamGia == 0 and rate > 0:
            raise ValueError('Hiện tại Spa đang tạm tắt chính sách giảm giá!')
        if rate > qd.giamGiaToiDa:
            raise ValueError(
                f'Mức giảm giá cho "{pdv.chiTietLH.dichVu.tenDV}" ({rate}%) vượt quá quy định tối đa {qd.giamGiaToiDa}%!'
            )

        calc = calculate_line_amounts(pdv.giaDV, rate, vat_pct)
        cthd = ChiTietHoaDon(
            donGia=calc['don_gia'],
            tyLeGiamGia=rate,
            thanhTien=calc['thanh_tien'],
            tienVAT=calc['tien_vat'],
            maHoaDon=hd.maHD,
            maPhieuDichVu=pdv.maPhieuDichVu,
        )
        db.session.add(cthd)

        tong_dv += calc['don_gia']
        tong_giam += calc['tien_giam']
        tong_vat += calc['tien_vat']
        tong_thanh_toan += calc['thanh_tien']

    hd.tongTienDV = tong_dv
    hd.tienGiamGia = tong_giam
    hd.tongTienVAT = tong_vat
    hd.tongTien = tong_thanh_toan

    db.session.commit()
    return hd


def load_hoa_don(kw=None, trang_thai=None):
    query = HoaDon.query
    if trang_thai in ['paid', 'unpaid']:
        query = query.filter(HoaDon.trangThaiThanhToan == (trang_thai == 'paid'))
    if kw:
        kw = kw.strip()
        query = (
            query.join(LichHen, HoaDon.maLichHen == LichHen.maLH, isouter=True)
            .join(KhachHang, LichHen.maKhachHang == KhachHang.maKH, isouter=True)
            .filter(
                or_(
                    KhachHang.tenND.contains(kw),
                    KhachHang.sdt.contains(kw),
                )
            )
        )
    return query.order_by(HoaDon.ngayLapHoaDon.desc()).all()


def get_hoa_don(ma_hd):
    return db.session.get(HoaDon, int(ma_hd))

# ==============================================================================

def get_overview_stats():
    today = date.today()
    start_today = datetime.combine(today, datetime.min.time())
    end_today = datetime.combine(today, datetime.max.time())

    lich_hen_hom_nay = LichHen.query.filter(
        LichHen.ngayDat >= start_today,
        LichHen.ngayDat <= end_today,
        ~LichHen.trangThai.in_(INACTIVE_APPOINTMENT_STATUSES),
    ).count()

    cho_xac_nhan = LichHen.query.filter(
        LichHen.trangThai == TrangThaiLichHen.CHO_XAC_NHAN
    ).count()

    tong_khach_hang = KhachHang.query.count()

    now = datetime.now()
    doanh_thu_thang = (
        db.session.query(func.coalesce(func.sum(HoaDon.tongTien), 0))
        .filter(
            HoaDon.trangThaiThanhToan == True,
            extract('month', HoaDon.ngayThanhToan) == now.month,
            extract('year', HoaDon.ngayThanhToan) == now.year,
        )
        .scalar()
        or 0
    )

    lich_hen_gan_day = LichHen.query.order_by(LichHen.ngayDat.desc()).limit(6).all()

    return {
        'lich_hen_hom_nay': lich_hen_hom_nay,
        'cho_xac_nhan': cho_xac_nhan,
        'tong_khach_hang': tong_khach_hang,
        'doanh_thu_thang': float(doanh_thu_thang),
        'lich_hen_gan_day': lich_hen_gan_day,
    }

