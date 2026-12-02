from datetime import datetime
from decimal import Decimal

from sqlalchemy import Integer, Column, String, Text, DateTime, ForeignKey, Boolean, Enum, Date, Double, text
from sqlalchemy.orm import relationship
from sqlalchemy.util.cython import double

from eapp import db, app
from flask_login import UserMixin
from enum import Enum as RoleEnum



class VaiTro(RoleEnum):
    KHACH_HANG = 1
    LE_TAN = 2
    KY_THUAT_VIEN = 3
    THU_NGAN = 4
    QUAN_LY = 5
    QUAN_TRI_VIEN = 6

class TrangThaiLichHen(RoleEnum):
    CHO_XAC_NHAN = 1
    DA_XAC_NHAN = 2
    DANG_THUC_HIEN = 3
    HOAN_THANH = 4
    DA_HUY = 5

class NguoiDung(db.Model, UserMixin):
    __tablename__ = 'nguoi_dung'
    maND = Column(Integer, primary_key=True, autoincrement=True)
    tenND = Column(String(50), nullable=False)
    sdt = Column(String(50), nullable=False)
    email = Column(String(50), nullable=False)
    tenDangNhap = Column(String(50), nullable=False, unique=True)
    matKhau = Column(String(100), nullable=False)
    avatar = Column(String(100), nullable=False)
    vaiTro = Column(Enum(VaiTro), nullable=False, default=VaiTro.KHACH_HANG)

    __mapper_args__ = {
        'polymorphic_on': VaiTro,
        'polymorphic_abstract': True
    }

    def __str__(self):
        return self.tenND

    def __get_id__(self):
        return self.maND


class KhachHang(NguoiDung):
    __tablename__ = 'khach_hang'
    maKH = Column(Integer, autoincrement=True, ForeignKey= ('nguoi_dung.maND') , primary_key=True)
    lichHen = relationship('LichHen', backref='khachHang', lazy=True)

    __mapper_args__ = {
        'polymorphic_identity':VaiTro.KHACH_HANG
    }
    def __str__(self):
        return self.tenND


class NhanVien(NguoiDung):
    __tablename__ = 'nhan_vien'
    maNV = Column(Integer, ForeignKey = ('nguoi_dung.maND'), primary_key=True)
    ngayVaoLam = Column(Date)
    trangThai = Column(Boolean, default=True)
    cccd = Column(String(12))

    __mapper_args__ = {
        'polymorphic_abstract': True
    }


class LeTan(NhanVien):
    __tablename__ = 'le_tan'
    maLT = Column(Integer, ForeignKey('nhan_vien.maNV'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': VaiTro.LE_TAN
    }

    def __str__(self):
        return self.tenND


class KyThuatVien(NhanVien):
    __tablename__ = 'ky_thuat_vien'
    maKTV = Column(Integer, ForeignKey('nhan_vien.maNV'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': VaiTro.KY_THUAT_VIEN
    }

    def __str__(self):
        return self.tenND


class ThuNgan(NhanVien):
    __tablename__ = 'thu_ngan'
    maTN = Column(Integer, ForeignKey('nhan_vien.maNV'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': VaiTro.THU_NGAN
    }

    def __str__(self):
        return self.tenND


class QuanLy(NhanVien):
    __tablename__ = 'quan_ly'
    maQL = Column(Integer, ForeignKey('nhan_vien.maNV'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': VaiTro.QUAN_LY
    }

    def __str__(self):
        return self.tenND


class QuanTriVien(NhanVien):
    __tablename__ = 'quan_tri_vien'
    maQTV = Column(Integer, ForeignKey('nhan_vien.maNV'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': VaiTro.QUAN_TRI_VIEN
    }

    def __str__(self):
        return self.tenND


class LichHen(db.Model):
    __tablename__ = 'lich_hen'
    maLH = Column(Integer, autoincrement= True, primary_key=True)
    ngayDat = Column(DateTime, default=datetime.datetime.now, nullable=False)
    trangThai = Column(Enum(TrangThaiLichHen), default=TrangThaiLichHen.CHO_XAC_NHAN)
    maKhachHang = Column(Integer, ForeignKey('khach_hang.maKH'), nullable=False)
    maLeTan = Column(Integer, ForeignKey('le_tan.maNV'), nullable=True)
    leTan = relationship('LeTan', backref='lichHen', lazy=True)
    chiTietLH = relationship('ChiTietLichHen', backref='lichHen', lazy=True)


class DichVu(db.Model):
    __tablename__ = 'dich_vu'
    maDV = Column(Integer, autoincrement=True, primary_key=True)
    tenDV = Column(String(100), nullable=False)
    giaDV = Column(Decimal, nullable=False)
    thoiLuongDV = Column(Double, nullable=False)
    moTa = Column(Text)
    chiTietLH = relationship('ChiTietLichHen', backref='dichVu', lazy=True)


class ChiTietLichHen(db.Model):
    __tablename__ = 'chi_tiet_lich_hen'
    maChiTietLH = Column(Integer, autoincrement=True, primary_key=True)
    thoiLuong = Column(Double, nullable=False)
    thoiGianBatDau = Column(DateTime, nullable=False)
    thoiGianKetThuc = Column(DateTime, nullable=False)
    donGiaApDung = Column(Decimal, nullable=False)
    maDichVu = Column(Integer, ForeignKey('dich_vu.maDV'), nullable=False)
    maLichHen = Column(Integer, ForeignKey('lich_hen.maLH'), nullable=False)
    maKyThuatVien = Column(Integer, ForeignKey('ky_thuat_vien.maKTV'), nullable=False)
    kyThuatVien = relationship('KyThuatVien', backref='chiTietLH', lazy=True)


class PhieuDichVu(db.Model):
    __tablename__ = 'phieu_dich_vu'
    maPhieuDichVu = Column(Integer, autoincrement=True, primary_key=True)
    ngayLap = Column(DateTime, nullable=False, default=datetime.now())
    thoiLuongThucTe = Column(DateTime, nullable=False)
    giaDV = Column(Decimal, nullable=False)
    ghiChu = Column(Text)
    phanHoiKH = Column(String(360))
    maKTV = Column(Integer, ForeignKey('ky_thuat_vien.maKTV'), nullable=False)
    maChiTietLH = Column(Integer, ForeignKey('chi_tiet_lich_hen.maChiTietLH'),nullable=False)

