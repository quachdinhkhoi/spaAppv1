import os
import sys
from datetime import datetime
from flask import flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from eapp import app, dao, login
from eapp.models import KyThuatVien, TrangThaiLichHen, VaiTro
from eapp.utils import role_required, format_vnd


def _home_route_for_user(user):
    if not user or not user.is_authenticated:
        return url_for('index')
    mapping = {
        VaiTro.KHACH_HANG: 'index',
        VaiTro.LE_TAN: 'lich_hen_list',
        VaiTro.KY_THUAT_VIEN: 'phan_cong_list',
        VaiTro.THU_NGAN: 'hoa_don_list',
        VaiTro.QUAN_LY: 'quy_dinh_view',
        VaiTro.QUAN_TRI_VIEN: 'bao_cao_view',
    }
    return url_for(mapping.get(user.vaiTro, 'overview'))


def _parse_datetime(ngay_str: str, gio_str: str) -> datetime:
    if not ngay_str or not gio_str:
        raise ValueError('Vui lòng chọn đầy đủ ngày và giờ hẹn!')
    try:
        return datetime.strptime(f"{ngay_str.strip()} {gio_str.strip()}", "%Y-%m-%d %H:%M")
    except ValueError:
        raise ValueError('Định dạng ngày hoặc giờ hẹn không hợp lệ!')


@app.context_processor
def common_context():
    return {
        'VaiTro': VaiTro,
        'TrangThaiLichHen': TrangThaiLichHen,
        'quy_dinh': dao.get_active_quy_dinh(),
        'format_vnd': format_vnd,
    }


@login.user_loader
def load_user(user_id):
    return dao.get_user_by_id(user_id)


@app.route('/')
def index():
    kw = request.args.get('kw', '')
    dich_vu = dao.load_dich_vu(kw=kw)
    return render_template('index.html', dich_vus=dich_vu, kw=kw)


@app.route('/login', methods=['GET'])
def login_view():
    if current_user.is_authenticated:
        return redirect(_home_route_for_user(current_user))
    return render_template('login.html')


@app.route('/login', methods=['POST'])
def login_process():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '')

    if not username or not password:
        return render_template('login.html', err_msg='Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu!')

    u = dao.authenticate(username=username, password=password)
    if not u:
        return render_template('login.html', err_msg='Tên đăng nhập hoặc mật khẩu không đúng!')

    if hasattr(u, 'trangThai') and not u.trangThai:
        return render_template('login.html', err_msg='Tài khoản nhân viên này đã ngừng hoạt động!')

    login_user(user=u)
    flash(f'Chào mừng {u.tenND} ({u.vaiTro.label}) đăng nhập thành công!', 'success')

    next_url = request.args.get('next')
    if next_url and next_url.startswith('/'):
        return redirect(next_url)
    return redirect(_home_route_for_user(u))


@app.route('/register', methods=['GET', 'POST'])
def register_view():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        ten_nd = request.form.get('tenND', '')
        sdt = request.form.get('sdt', '')
        email = request.form.get('email', '')
        username = request.form.get('tenDangNhap', '')
        password = request.form.get('matKhau', '')
        confirm = request.form.get('confirm', '')

        if password != confirm:
            return render_template('register.html', err_msg='Mật khẩu xác nhận không khớp!')

        try:
            dao.register_khach_hang(ten_nd, sdt, email, username, password)
            flash('Đăng ký tài khoản khách hàng thành công! Hãy đăng nhập.', 'success')
            return redirect(url_for('login_view'))
        except Exception as ex:
            return render_template('register.html', err_msg=str(ex))
    return render_template('register.html')


@app.route('/logout')
@login_required
def logout_view():
    logout_user()
    flash('Bạn đã đăng xuất khỏi hệ thống.', 'info')
    return redirect(url_for('login_view'))


@app.route('/doi-mat-khau', methods=['GET', 'POST'])
@login_required
def doi_mat_khau():
    if request.method == 'POST':
        old_pw = request.form.get('matKhauCu', '')
        new_pw = request.form.get('matKhauMoi', '')
        confirm = request.form.get('xacNhan', '')
        if new_pw != confirm:
            return render_template('doi_mat_khau.html', err_msg='Mật khẩu mới không khớp!')
        try:
            dao.change_password(current_user, old_pw, new_pw)
            flash('Đổi mật khẩu thành công!', 'success')
            return redirect(_home_route_for_user(current_user))
        except Exception as ex:
            return render_template('doi_mat_khau.html', err_msg=str(ex))
    return render_template('doi_mat_khau.html')


@app.route('/dat-lich-online', methods=['GET', 'POST'])
@role_required(VaiTro.KHACH_HANG)
def dat_lich_online():
    dich_vus = dao.load_dich_vu()
    selected_dv = request.args.get('ma_dv', type=int)

    if request.method == 'POST':
        ma_dv = request.form.get('maDichVu', type=int)
        ngay_hen = request.form.get('ngayHen', '')
        gio_hen = request.form.get('gioHen', '')
        ma_ktv = request.form.get('maKyThuatVien', type=int)
        ghi_chu = request.form.get('ghiChu', '')

        try:
            bat_dau = _parse_datetime(ngay_hen, gio_hen)
            lh = dao.create_lich_hen(
                khach_hang_id=current_user.maND,
                dich_vu_ids=[ma_dv] if ma_dv else [],
                bat_dau=bat_dau,
                ma_ktv=ma_ktv or None,
                ma_le_tan=None,
                ghi_chu=ghi_chu,
                auto_confirm=False,
                nguoi_cap_nhat=current_user.tenND,
            )
            flash(
                f'Đặt lịch online thành công (Mã #{lh.ma_hien_thi}). Lễ tân sẽ xác nhận và thông báo lại bạn!',
                'success',
            )
            return redirect(url_for('lich_hen_cua_toi'))
        except Exception as ex:
            return render_template(
                'dat_lich_online.html',
                dich_vus=dich_vus,
                selected_dv=ma_dv or selected_dv,
                err_msg=str(ex),
            )
    return render_template('dat_lich_online.html', dich_vus=dich_vus, selected_dv=selected_dv)


@app.route('/lich-hen-cua-toi')
@role_required(VaiTro.KHACH_HANG)
def lich_hen_cua_toi():
    lich_hens = dao.load_lich_hen(ma_kh=current_user.maND)
    return render_template('lich_hen_cua_toi.html', lich_hens=lich_hens)


#============================================================

@app.route('/lich-hen')
@role_required(VaiTro.LE_TAN, VaiTro.QUAN_LY, VaiTro.QUAN_TRI_VIEN)
def lich_hen_list():
    tt_val = request.args.get('trang_thai', type=int)
    trang_thai = TrangThaiLichHen(tt_val) if tt_val else None
    ma_ktv = request.args.get('ma_ktv', type=int)
    ngay = request.args.get('ngay', '')
    kw = request.args.get('kw', '')

    lich_hens = dao.load_lich_hen(trang_thai=trang_thai, ma_ktv=ma_ktv, ngay=ngay or None, kw=kw)
    ktvs = KyThuatVien.query.filter_by(trangThai=True).order_by(KyThuatVien.tenND.asc()).all()
    stats = dao.get_overview_stats()

    return render_template(
        'lich_hen/list.html',
        lich_hens=lich_hens,
        ktvs=ktvs,
        stats=stats,
        filter_tt=tt_val,
        filter_ktv=ma_ktv,
        filter_ngay=ngay,
        kw=kw,
    )


@app.route('/lich-hen/them', methods=['GET', 'POST'])
@role_required(VaiTro.LE_TAN, VaiTro.QUAN_LY)
def lich_hen_create():
    dich_vus = dao.load_dich_vu()

    if request.method == 'POST':
        ten_kh = request.form.get('tenND', '').strip()
        sdt = request.form.get('sdt', '').strip()
        ma_dv = request.form.get('maDichVu', type=int)
        ngay_hen = request.form.get('ngayHen', '')
        gio_hen = request.form.get('gioHen', '')
        ma_ktv = request.form.get('maKyThuatVien', type=int)
        ghi_chu = request.form.get('ghiChu', '')

        try:
            kh = dao.get_or_create_khach_hang(ten_kh, sdt)
            bat_dau = _parse_datetime(ngay_hen, gio_hen)
            ma_lt = current_user.maND if current_user.vaiTro == VaiTro.LE_TAN else None
            lh = dao.create_lich_hen(
                khach_hang_id=kh.maKH,
                dich_vu_ids=[ma_dv] if ma_dv else [],
                bat_dau=bat_dau,
                ma_ktv=ma_ktv,
                ma_le_tan=ma_lt,
                ghi_chu=ghi_chu,
                auto_confirm=True,
                nguoi_cap_nhat=current_user.tenND,
            )
            flash(
                f'Đã tạo & xác nhận lịch hẹn #{lh.ma_hien_thi} cho khách {kh.tenND}. Đã gửi thông báo xác nhận!',
                'success',
            )
            return redirect(url_for('lich_hen_list'))
        except Exception as ex:
            return render_template(
                'lich_hen/create.html',
                dich_vus=dich_vus,
                err_msg=str(ex),
                form_data=request.form,
            )
    return render_template('lich_hen/create.html', dich_vus=dich_vus, form_data={})



if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)
