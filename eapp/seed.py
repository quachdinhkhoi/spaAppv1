import os
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from eapp import app, db
from eapp.models import (ChiTietHoaDon, ChiTietLichHen, DEFAULT_AVATAR, DichVu, HoaDon, KhachHang,KyThuatVien,
    LeTan,LichHen, NguoiDung, PhieuDichVu, QuanLy,QuanTriVien, QuyDinh, ThuNgan, TrangThaiLichHen,VaiTro,)
from eapp.utils import calculate_line_amounts, hash_password


def seed_data(reset=False):
    with app.app_context():
        if reset:
            db.drop_all()
        db.create_all()

        if NguoiDung.query.first():
            print('Dữ liệu đã tồn tại trong CSDL. Bỏ qua seed (truyền reset=True nếu muốn tạo lại).')
            return

        pw = hash_password('123456')

        lt = LeTan(
            tenND='Quách Khôi',
            sdt='0901000001',
            email='letan@spa.vn',
            tenDangNhap='letan',
            matKhau=pw,
            avatar=DEFAULT_AVATAR,
            ngayVaoLam=date(2025, 1, 10),
            trangThai=True,
            cccd='079099000001',
        )
        ktv1 = KyThuatVien(
            tenND='Nguyễn Hồng',
            sdt='0901000002',
            email='hong.ktv@spa.vn',
            tenDangNhap='ktv1',
            matKhau=pw,
            avatar=DEFAULT_AVATAR,
            ngayVaoLam=date(2025, 2, 1),
            trangThai=True,
            cccd='079099000002',
        )
        ktv2 = KyThuatVien(
            tenND='Lê Ngọc Ánh',
            sdt='0901000003',
            email='anh.ktv@spa.vn',
            tenDangNhap='ktv2',
            matKhau=pw,
            avatar=DEFAULT_AVATAR,
            ngayVaoLam=date(2025, 3, 15),
            trangThai=True,
            cccd='079099000003',
        )
        tn = ThuNgan(
            tenND='Phạm Minh Triết',
            sdt='0901000004',
            email='thungan@spa.vn',
            tenDangNhap='thungan',
            matKhau=pw,
            avatar=DEFAULT_AVATAR,
            ngayVaoLam=date(2025, 1, 20),
            trangThai=True,
            cccd='079099000004',
        )
        ql = QuanLy(
            tenND='Phạm Nguyễn Khôi Nguyên',
            sdt='0901000005',
            email='quanly@spa.vn',
            tenDangNhap='quanly',
            matKhau=pw,
            avatar=DEFAULT_AVATAR,
            ngayVaoLam=date(2024, 11, 1),
            trangThai=True,
            cccd='079099000005',
        )
        qtv = QuanTriVien(
            tenND='Quản Trị Viên Spa',
            sdt='0901000006',
            email='admin@spa.vn',
            tenDangNhap='admin',
            matKhau=pw,
            avatar=DEFAULT_AVATAR,
            ngayVaoLam=date(2024, 10, 1),
            trangThai=True,
            cccd='079099000006',
        )

        kh1 = KhachHang(
            tenND='Trần Thu Hằng',
            sdt='0901234567',
            email='thuhang@gmail.com',
            tenDangNhap='khach1',
            matKhau=pw,
            avatar=DEFAULT_AVATAR,
        )
        kh2 = KhachHang(
            tenND='Nguyễn Minh Anh',
            sdt='0909888777',
            email='minhanh@gmail.com',
            tenDangNhap='khach2',
            matKhau=pw,
            avatar=DEFAULT_AVATAR,
        )
        kh3 = KhachHang(
            tenND='Lê Thanh Bình',
            sdt='0912345678',
            email='thanhbinh@gmail.com',
            tenDangNhap='khach3',
            matKhau=pw,
            avatar=DEFAULT_AVATAR,
        )

        db.session.add_all([lt, ktv1, ktv2, tn, ql, qtv, kh1, kh2, kh3])
        db.session.flush()

        qd = QuyDinh(
            vatMacDinh=Decimal('10.00'),
            gioiHanKhachCuaNV=5,
            chinhSachMaGiamGia=1,
            giamGiaToiDa=20,
            thoiLuongToiThieu=15,
            thoiLuongToiDa=120,
            ngayThayDoi=datetime.now(),
            trangThai=True,
            maQuanLy=ql.maQL,
        )
        db.session.add(qd)

        dv1 = DichVu(
            tenDV='Massage Body',
            giaDV=Decimal('450000.00'),
            thoiLuongDV=60,
            moTa='Massage toàn thân thư giãn bằng tinh dầu thảo mộc.',
            trangThai=True,
        )
        dv2 = DichVu(
            tenDV='Massage mặt',
            giaDV=Decimal('300000.00'),
            thoiLuongDV=45,
            moTa='Chăm sóc da mặt chuyên sâu, cấp ẩm và nâng cơ nhẹ.',
            trangThai=True,
        )
        dv3 = DichVu(
            tenDV='Chăm sóc da chuyên sâu',
            giaDV=Decimal('550000.00'),
            thoiLuongDV=75,
            moTa='Làm sạch sâu, điện di vitamin C phục hồi làn da.',
            trangThai=True,
        )
        dv4 = DichVu(
            tenDV='Tắm trắng thảo dược',
            giaDV=Decimal('750000.00'),
            thoiLuongDV=90,
            moTa='Ủ dưỡng trắng an toàn từ nguyên liệu thiên nhiên.',
            trangThai=True,
        )
        dv5 = DichVu(
            tenDV='Gội đầu dưỡng sinh',
            giaDV=Decimal('200000.00'),
            thoiLuongDV=45,
            moTa='Gội đầu kết hợp bấm huyệt cổ vai gáy giảm căng thẳng.',
            trangThai=True,
        )
        db.session.add_all([dv1, dv2, dv3, dv4, dv5])
        db.session.flush()

        now = datetime.now().replace(minute=0, second=0, microsecond=0)
        today_14 = now.replace(hour=14)
        tomorrow_10 = (now + timedelta(days=1)).replace(hour=10)
        yesterday_10 = (now - timedelta(days=1)).replace(hour=10)
        last_week_15 = (now - timedelta(days=7)).replace(hour=15)

        db.session.commit()
        print('Đã khởi tạo database và dữ liệu mẫu thành công!')


if __name__ == '__main__':
    seed_data(reset=True)
