from datetime import datetime
from enum import Enum as RoleEnum

from flask_login import UserMixin
from sqlalchemy import (Boolean,Column,DECIMAL,Date,DateTime,Enum,ForeignKey,Integer,String,Text,)
from sqlalchemy.orm import relationship

from eapp import app, db


class VaiTro(RoleEnum):
    KHACH_HANG = 1
    LE_TAN = 2
    KY_THUAT_VIEN = 3
    THU_NGAN = 4
    QUAN_LY = 5
    QUAN_TRI_VIEN = 6

    @property
    def label(self):
        return {
            VaiTro.KHACH_HANG: 'Khách hàng',
            VaiTro.LE_TAN: 'Lễ tân',
            VaiTro.KY_THUAT_VIEN: 'Kỹ thuật viên',
            VaiTro.THU_NGAN: 'Thu ngân',
            VaiTro.QUAN_LY: 'Quản lý',
            VaiTro.QUAN_TRI_VIEN: 'Quản trị viên',
        }[self]


class TrangThaiLichHen(RoleEnum):
    CHO_XAC_NHAN = 1
    DA_XAC_NHAN = 2
    DANG_THUC_HIEN = 3
    HOAN_THANH = 4
    DA_HUY = 5
    DA_TU_CHOI = 6

    @property
    def label(self):
        return {
            TrangThaiLichHen.CHO_XAC_NHAN: 'Chờ xác nhận',
            TrangThaiLichHen.DA_XAC_NHAN: 'Đã xác nhận',
            TrangThaiLichHen.DANG_THUC_HIEN: 'Đang thực hiện',
            TrangThaiLichHen.HOAN_THANH: 'Hoàn thành',
            TrangThaiLichHen.DA_HUY: 'Đã hủy',
            TrangThaiLichHen.DA_TU_CHOI: 'Đã từ chối',
        }[self]

    @property
    def badge_class(self):
        return {
            TrangThaiLichHen.CHO_XAC_NHAN: 'bg-warning text-dark',
            TrangThaiLichHen.DA_XAC_NHAN: 'bg-success',
            TrangThaiLichHen.DANG_THUC_HIEN: 'bg-info text-dark',
            TrangThaiLichHen.HOAN_THANH: 'bg-primary',
            TrangThaiLichHen.DA_HUY: 'bg-secondary',
            TrangThaiLichHen.DA_TU_CHOI: 'bg-danger',
        }[self]


DEFAULT_AVATAR = 'https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg'


class NguoiDung(db.Model, UserMixin):
    __tablename__ = 'nguoi_dung'

    maND = Column(Integer, primary_key=True, autoincrement=True)
    tenND = Column(String(50), nullable=False)
    sdt = Column(String(50), nullable=False)
    email = Column(String(50), nullable=False)
    tenDangNhap = Column(String(50), nullable=False, unique=True)
    matKhau = Column(String(100), nullable=False)
    avatar = Column(String(255), nullable=False, default=DEFAULT_AVATAR)
    vaiTro = Column(Enum(VaiTro), nullable=False)

    __mapper_args__ = {
        'polymorphic_on': vaiTro,
        'polymorphic_abstract': True
    }

    def __str__(self):
        return self.tenND

    def get_id(self):
        return str(self.maND)

    @property
    def initials(self):
        parts = [p for p in (self.tenND or '').strip().split() if p]
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        if parts:
            return parts[0][:2].upper()
        return 'ND'


class KhachHang(NguoiDung):
    __tablename__ = 'khach_hang'

    maKH = Column(Integer, ForeignKey('nguoi_dung.maND'), primary_key=True)

    lichHen = relationship('LichHen', backref='khachHang', lazy=True)

    __mapper_args__ = {
        'polymorphic_identity': VaiTro.KHACH_HANG
    }

    def __str__(self):
        return self.tenND


class NhanVien(NguoiDung):
    __tablename__ = 'nhan_vien'

    maNV = Column(Integer, ForeignKey('nguoi_dung.maND'), primary_key=True)
    ngayVaoLam = Column(Date)
    trangThai = Column(Boolean, default=True)
    cccd = Column(String(12), unique=True)

    __mapper_args__ = {
        'polymorphic_abstract': True
    }


class LeTan(NhanVien):
    __tablename__ = 'le_tan'

    maLT = Column(Integer, ForeignKey('nhan_vien.maNV'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': VaiTro.LE_TAN
    }


class KyThuatVien(NhanVien):
    __tablename__ = 'ky_thuat_vien'

    maKTV = Column(Integer, ForeignKey('nhan_vien.maNV'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': VaiTro.KY_THUAT_VIEN
    }


class ThuNgan(NhanVien):
    __tablename__ = 'thu_ngan'

    maTN = Column(Integer, ForeignKey('nhan_vien.maNV'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': VaiTro.THU_NGAN
    }


class QuanLy(NhanVien):
    __tablename__ = 'quan_ly'

    maQL = Column(Integer, ForeignKey('nhan_vien.maNV'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': VaiTro.QUAN_LY
    }


class QuanTriVien(NhanVien):
    __tablename__ = 'quan_tri_vien'

    maQTV = Column(Integer, ForeignKey('nhan_vien.maNV'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': VaiTro.QUAN_TRI_VIEN
    }


class LichHen(db.Model):
    __tablename__ = 'lich_hen'

    maLH = Column(Integer, autoincrement=True, primary_key=True)
    ngayDat = Column(DateTime, default=datetime.now, nullable=False)
    trangThai = Column(Enum(TrangThaiLichHen), default=TrangThaiLichHen.CHO_XAC_NHAN, nullable=False)
    ghiChu = Column(Text, nullable=True)
    ngayCapNhat = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=True)
    nguoiCapNhat = Column(String(50), nullable=True)
    maKhachHang = Column(Integer, ForeignKey('khach_hang.maKH'), nullable=False)
    maLeTan = Column(Integer, ForeignKey('le_tan.maLT'), nullable=True)

    leTan = relationship('LeTan', backref='lichHen', lazy=True)
    chiTietLH = relationship('ChiTietLichHen', backref='lichHen', cascade='all, delete-orphan', lazy=True)
    hoaDon = relationship('HoaDon', backref='lichHen', uselist=False, lazy=True)

    @property
    def ma_hien_thi(self):
        return f"LH{self.maLH:03d}"


class DichVu(db.Model):
    __tablename__ = 'dich_vu'

    maDV = Column(Integer, autoincrement=True, primary_key=True)
    tenDV = Column(String(100), nullable=False)
    giaDV = Column(DECIMAL(12, 2), nullable=False)
    thoiLuongDV = Column(Integer, nullable=False)
    moTa = Column(Text)
    trangThai = Column(Boolean, default=True, nullable=False)

    chiTietLH = relationship('ChiTietLichHen', backref='dichVu', lazy=True)

    @property
    def ma_hien_thi(self):
        return f"DV{self.maDV:03d}"

    def __str__(self):
        return self.tenDV


class ChiTietLichHen(db.Model):
    __tablename__ = 'chi_tiet_lich_hen'

    maChiTietLH = Column(Integer, autoincrement=True, primary_key=True)
    thoiLuong = Column(Integer, nullable=False)
    thoiGianBatDau = Column(DateTime, nullable=False)
    thoiGianKetThuc = Column(DateTime, nullable=False)
    donGiaApDung = Column(DECIMAL(12, 2), nullable=False)
    maDichVu = Column(Integer, ForeignKey('dich_vu.maDV'), nullable=False)
    maLichHen = Column(Integer, ForeignKey('lich_hen.maLH'), nullable=False)
    maKyThuatVien = Column(Integer, ForeignKey('ky_thuat_vien.maKTV'), nullable=True)

    kyThuatVien = relationship('KyThuatVien', backref='chiTietLH', lazy=True)


class PhieuDichVu(db.Model):
    __tablename__ = 'phieu_dich_vu'

    maPhieuDichVu = Column(Integer, autoincrement=True, primary_key=True)
    ngayLap = Column(DateTime, nullable=False, default=datetime.now)
    thoiLuongThucTe = Column(Integer, nullable=False)
    giaDV = Column(DECIMAL(12, 2), nullable=False)
    ghiChu = Column(Text)
    phanHoiKH = Column(String(360))
    maKTV = Column(Integer, ForeignKey('ky_thuat_vien.maKTV'), nullable=False)
    maChiTietLH = Column(Integer, ForeignKey('chi_tiet_lich_hen.maChiTietLH'), unique=True, nullable=False)

    kyThuatVien = relationship('KyThuatVien', backref='phieuDichVu', lazy=True)
    chiTietLH = relationship('ChiTietLichHen', backref=db.backref('phieuDichVu', uselist=False), lazy=True)


class HoaDon(db.Model):
    __tablename__ = 'hoa_don'

    maHD = Column(Integer, autoincrement=True, primary_key=True)
    trangThaiThanhToan = Column(Boolean, default=False, nullable=False)
    ngayLapHoaDon = Column(DateTime, default=datetime.now, nullable=False)
    ngayThanhToan = Column(DateTime, nullable=True)
    tongTienDV = Column(DECIMAL(12, 2), default=0, nullable=False)
    tongTienVAT = Column(DECIMAL(12, 2), default=0, nullable=False)
    tienGiamGia = Column(DECIMAL(12, 2), default=0, nullable=False)
    tongTien = Column(DECIMAL(12, 2), default=0, nullable=False)
    maThuNgan = Column(Integer, ForeignKey('thu_ngan.maTN'), nullable=False)
    maLichHen = Column(Integer, ForeignKey('lich_hen.maLH'), nullable=True)

    thuNgan = relationship('ThuNgan', backref='hoaDon', lazy=True)
    chiTietHD = relationship('ChiTietHoaDon', backref='hoaDon', lazy=True, cascade='all, delete-orphan')

    @property
    def ma_hien_thi(self):
        return f"HD{self.maHD:03d}"


class ChiTietHoaDon(db.Model):
    __tablename__ = 'chi_tiet_hoa_don'

    maCTHD = Column(Integer, autoincrement=True, primary_key=True)
    donGia = Column(DECIMAL(12, 2), nullable=False)
    tyLeGiamGia = Column(Integer, default=0, nullable=False)
    thanhTien = Column(DECIMAL(12, 2), nullable=False)
    tienVAT = Column(DECIMAL(12, 2), default=0, nullable=False)
    maHoaDon = Column(Integer, ForeignKey('hoa_don.maHD'), nullable=False)
    maPhieuDichVu = Column(Integer, ForeignKey('phieu_dich_vu.maPhieuDichVu'), nullable=False, unique=True)

    phieuDichVu = relationship('PhieuDichVu', backref='chiTietHD', lazy=True)


class QuyDinh(db.Model):
    __tablename__ = 'quy_dinh'

    maQuyDinh = Column(Integer, autoincrement=True, primary_key=True)
    vatMacDinh = Column(DECIMAL(12, 2), default=10, nullable=False)
    gioiHanKhachCuaNV = Column(Integer, default=5, nullable=False)
    chinhSachMaGiamGia = Column(Integer, default=1, nullable=False)
    giamGiaToiDa = Column(Integer, default=20, nullable=False)
    thoiLuongToiThieu = Column(Integer, default=15, nullable=False)
    thoiLuongToiDa = Column(Integer, default=120, nullable=False)
    ngayThayDoi = Column(DateTime, default=datetime.now, nullable=False)
    trangThai = Column(Boolean, default=True, nullable=False)
    maQuanLy = Column(Integer, ForeignKey('quan_ly.maQL'), nullable=False)

    quanLy = relationship('QuanLy', backref='quyDinh', lazy=True)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
