import os
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from eapp import app, db
from eapp.models import DichVu
from eapp.utils import calculate_line_amounts, hash_password


def seed_data(reset=False):
    with app.app_context():
        if reset:
            db.drop_all()
        db.create_all()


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
