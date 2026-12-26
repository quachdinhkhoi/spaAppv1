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


#===============================================================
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

    login_user(user=u)
    flash(f'Đăng nhập thành công!', 'success')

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


#===================================================================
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
                f'Đặt lịch online thành công. Lễ tân sẽ xác nhận và thông báo lại bạn!','success',)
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

    return render_template( 'lich_hen/list.html',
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
            flash(f'Đã tạo & xác nhận lịch hẹn.','success',)
            return redirect(url_for('lich_hen_list'))
        except Exception as ex:
            return render_template(
                'lich_hen/create.html',
                dich_vus=dich_vus,
                err_msg=str(ex),
                form_data=request.form,
            )
    return render_template('lich_hen/create.html', dich_vus=dich_vus, form_data={})


@app.route('/api/available-ktvs')
@login_required
def api_available_ktvs():
    ma_dv = request.args.get('ma_dv', type=int)
    ngay = request.args.get('ngay', '')
    gio = request.args.get('gio', '')
    exclude_lh_id = request.args.get('exclude_lh_id', type=int)

    try:
        bat_dau = _parse_datetime(ngay, gio)
        dv = dao.get_dich_vu(ma_dv) if ma_dv else None
        thoi_luong = dv.thoiLuongDV if dv else 60
        options = dao.get_available_ktvs(bat_dau, thoi_luong, exclude_lh_id=exclude_lh_id)
        return jsonify({'ok': True, 'ktvs': options})
    except Exception as ex:
        return jsonify({'ok': False, 'error': str(ex), 'ktvs': []})


@app.route('/lich-hen/<int:ma_lh>')
@role_required(VaiTro.LE_TAN, VaiTro.QUAN_LY, VaiTro.QUAN_TRI_VIEN, VaiTro.THU_NGAN)
def lich_hen_detail(ma_lh):
    lh = dao.get_lich_hen(ma_lh)
    if not lh:
        flash('Không tìm thấy lịch hẹn!', 'danger')
        return redirect(url_for('lich_hen_list'))
    return render_template('lich_hen/detail.html', lh=lh)


@app.route('/lich-hen/<int:ma_lh>/xac-nhan', methods=['GET', 'POST'])
@role_required(VaiTro.LE_TAN, VaiTro.QUAN_LY)
def lich_hen_confirm(ma_lh):
    lh = dao.get_lich_hen(ma_lh)
    if not lh:
        flash('Không tìm thấy lịch hẹn!', 'danger')
        return redirect(url_for('lich_hen_list'))

    ct = lh.chiTietLH[0] if lh.chiTietLH else None
    bat_dau = ct.thoiGianBatDau if ct else lh.ngayDat
    thoi_luong = sum(c.thoiLuong for c in lh.chiTietLH) if lh.chiTietLH else 60
    ktv_options = dao.get_available_ktvs(bat_dau, thoi_luong, exclude_lh_id=lh.maLH)

    if request.method == 'POST':
        action = request.form.get('action', 'confirm')
        ma_lt = current_user.maND if current_user.vaiTro == VaiTro.LE_TAN else None
        try:
            if action == 'reject':
                if not ma_lt:
                    first_lt = dao.load_nhan_vien(vai_tro=VaiTro.LE_TAN)
                    ma_lt = first_lt[0].maLT if first_lt else None
                dao.reject_lich_hen(ma_lh, ma_lt, current_user.tenND)
                flash(f'Đã từ chối lịch hẹn.', 'warning')
                return redirect(url_for('lich_hen_list'))
            else:
                ma_ktv = request.form.get('maKyThuatVien', type=int)
                if not ma_lt:
                    first_lt = dao.load_nhan_vien(vai_tro=VaiTro.LE_TAN)
                    if not first_lt:
                        raise ValueError('Chưa có tài khoản lễ tân trong hệ thống!')
                    ma_lt = first_lt[0].maLT
                dao.confirm_lich_hen(ma_lh, ma_lt, ma_ktv, current_user.tenND)
                flash(f'Xác nhận lịch hẹn thành công!','success',)
                return redirect(url_for('lich_hen_list'))
        except Exception as ex:
            return render_template('lich_hen/confirm.html'
                                   , lh=lh, ct=ct, ktv_options=ktv_options,err_msg=str(ex),)
    return render_template('lich_hen/confirm.html', lh=lh, ct=ct, ktv_options=ktv_options)


@app.route('/lich-hen/<int:ma_lh>/sua', methods=['GET', 'POST'])
@role_required(VaiTro.LE_TAN, VaiTro.QUAN_LY)
def lich_hen_edit(ma_lh):
    lh = dao.get_lich_hen(ma_lh)
    if not lh:
        flash('Không tìm thấy lịch hẹn!', 'danger')
        return redirect(url_for('lich_hen_list'))

    dich_vus = dao.load_dich_vu()
    ct = lh.chiTietLH[0] if lh.chiTietLH else None

    if request.method == 'POST':
        ten_kh = request.form.get('tenND', '').strip()
        sdt = request.form.get('sdt', '').strip()
        ma_dv = request.form.get('maDichVu', type=int)
        ngay_hen = request.form.get('ngayHen', '')
        gio_hen = request.form.get('gioHen', '')
        ma_ktv = request.form.get('maKyThuatVien', type=int)
        ghi_chu = request.form.get('ghiChu', '')

        try:
            bat_dau = _parse_datetime(ngay_hen, gio_hen)
            dao.update_lich_hen(
                ma_lh=ma_lh,
                ten_kh=ten_kh,
                sdt=sdt,
                ma_dv=ma_dv,
                bat_dau=bat_dau,
                ma_ktv=ma_ktv,
                ghi_chu=ghi_chu,
                nguoi_cap_nhat=current_user.tenND,
            )
            flash(f'Đã cập nhật lịch hẹn!', 'success')
            return redirect(url_for('lich_hen_detail', ma_lh=ma_lh))
        except Exception as ex:
            ktvs = KyThuatVien.query.filter_by(trangThai=True).all()
            return render_template(
                'lich_hen/edit.html',
                lh=lh,
                ct=ct,
                dich_vus=dich_vus,
                ktvs=ktvs,
                err_msg=str(ex),
            )
    ktvs = KyThuatVien.query.filter_by(trangThai=True).all()
    return render_template('lich_hen/edit.html', lh=lh, ct=ct, dich_vus=dich_vus, ktvs=ktvs)

@app.route('/lich-hen/<int:ma_lh>/huy', methods=['POST'])
@login_required
def lich_hen_cancel(ma_lh):
    lh = dao.get_lich_hen(ma_lh)
    if not lh:
        flash('Không tìm thấy lịch hẹn!', 'danger')
        return redirect(url_for('index'))

    if current_user.vaiTro == VaiTro.KHACH_HANG and lh.maKhachHang != current_user.maND:
        flash('Bạn không có quyền hủy lịch hẹn của người khác!', 'danger')
        return redirect(url_for('lich_hen_cua_toi'))

    try:
        dao.cancel_lich_hen(ma_lh, current_user.tenND)
        flash(f'Đã hủy lịch hẹn.', 'info')
    except Exception as ex:
        flash(str(ex), 'danger')

    if current_user.vaiTro == VaiTro.KHACH_HANG:
        return redirect(url_for('lich_hen_cua_toi'))
    return redirect(url_for('lich_hen_list'))


#==========================================================================
@app.route('/dich-vu', methods=['GET', 'POST'])
def dich_vu_list():
    if request.method == 'POST':
        if not current_user.is_authenticated or current_user.vaiTro != VaiTro.QUAN_LY:
            flash('Chỉ Quản lý mới có quyền thêm hoặc sửa dịch vụ!', 'danger')
            return redirect(url_for('dich_vu_list'))

        ma_dv = request.form.get('maDV', type=int)
        ten_dv = request.form.get('tenDV', '')
        gia_dv = request.form.get('giaDV', '')
        thoi_luong = request.form.get('thoiLuongDV', type=int)
        mo_ta = request.form.get('moTa', '')
        trang_thai = request.form.get('trangThai') == 'on'

        try:
            dao.save_dich_vu(ten_dv, gia_dv, thoi_luong, mo_ta, trang_thai=trang_thai, ma_dv=ma_dv)
            flash('Lưu thông tin dịch vụ thành công!', 'success')
            return redirect(url_for('dich_vu_list'))
        except Exception as ex:
            flash(str(ex), 'danger')

    kw = request.args.get('kw', '')
    include_inactive = current_user.is_authenticated and current_user.vaiTro in [VaiTro.QUAN_LY, VaiTro.QUAN_TRI_VIEN]
    dich_vus = dao.load_dich_vu(kw=kw, include_inactive=include_inactive)
    return render_template('dich_vu/list.html', dich_vus=dich_vus, kw=kw)


#============================================================================
@app.route('/phan-cong')
@role_required(VaiTro.KY_THUAT_VIEN, VaiTro.QUAN_LY)
def phan_cong_list():
    tt_val = request.args.get('trang_thai', type=int)
    trang_thai = TrangThaiLichHen(tt_val) if tt_val else None
    ngay = request.args.get('ngay', '')
    kw = request.args.get('kw', '')

    if current_user.vaiTro == VaiTro.KY_THUAT_VIEN:
        items = dao.load_lich_phan_cong(current_user.maND, trang_thai=trang_thai, ngay=ngay or None, kw=kw)
    else:
        ktv_id = request.args.get('ma_ktv', type=int)
        if ktv_id:
            items = dao.load_lich_phan_cong(ktv_id, trang_thai=trang_thai, ngay=ngay or None, kw=kw)
        else:
            all_ktvs = dao.load_nhan_vien(vai_tro=VaiTro.KY_THUAT_VIEN)
            items = []
            for k in all_ktvs:
                items.extend(dao.load_lich_phan_cong(k.maKTV, trang_thai=trang_thai, ngay=ngay or None, kw=kw))

    return render_template(
        'ky_thuat_vien/phan_cong.html',
        items=items,
        filter_tt=tt_val,
        filter_ngay=ngay,
        kw=kw,
    )


@app.route('/phan-cong/<int:ma_ct_lh>/phieu-dich-vu', methods=['GET', 'POST'])
@role_required(VaiTro.KY_THUAT_VIEN)
def lap_phieu_dich_vu(ma_ct_lh):
    ct = dao.get_chi_tiet_lich_hen(ma_ct_lh)
    if not ct or ct.maKyThuatVien != current_user.maND:
        flash('Không tìm thấy lịch phân công hợp lệ của bạn!', 'danger')
        return redirect(url_for('phan_cong_list'))

    if request.method == 'POST':
        thoi_luong_thuc_te = request.form.get('thoiLuongThucTe', type=int)
        ghi_chu = request.form.get('ghiChu', '')
        phan_hoi = request.form.get('phanHoiKH', '')
        tt_val = request.form.get('trangThaiThucHien', type=int)
        trang_thai_lh = TrangThaiLichHen(tt_val) if tt_val else TrangThaiLichHen.HOAN_THANH

        try:
            dao.save_phieu_dich_vu(
                ma_ktv=current_user.maND,
                ma_ct_lh=ma_ct_lh,
                thoi_luong_thuc_te=thoi_luong_thuc_te,
                ghi_chu=ghi_chu,
                phan_hoi_kh=phan_hoi,
                trang_thai_lh=trang_thai_lh,
                nguoi_cap_nhat=current_user.tenND,
            )
            flash(f'Đã lưu phiếu dịch vụ cho lịch hẹn!', 'success')
            return redirect(url_for('phan_cong_list'))
        except Exception as ex:
            return render_template('ky_thuat_vien/phieu_dich_vu.html', ct=ct, err_msg=str(ex))

    return render_template('ky_thuat_vien/phieu_dich_vu.html', ct=ct)

#=============================================================
@app.route('/hoa-don')
@role_required(VaiTro.THU_NGAN, VaiTro.QUAN_LY, VaiTro.QUAN_TRI_VIEN)
def hoa_don_list():
    kw = request.args.get('kw', '')
    cho_thanh_toan = dao.load_lich_hen_cho_thanh_toan()
    hoa_dons = dao.load_hoa_don(kw=kw)
    return render_template(
        'hoa_don/list.html',
        cho_thanh_toan=cho_thanh_toan,
        hoa_dons=hoa_dons,
        kw=kw,
    )


@app.route('/hoa-don/lap/<int:ma_lh>', methods=['GET', 'POST'])
@role_required(VaiTro.THU_NGAN)
def hoa_don_create(ma_lh):
    lh = dao.get_lich_hen(ma_lh)
    if not lh:
        flash('Không tìm thấy lịch hẹn!', 'danger')
        return redirect(url_for('hoa_don_list'))

    pdvs = [ct.phieuDichVu for ct in lh.chiTietLH if ct.phieuDichVu is not None]
    if not pdvs:
        flash('Lịch hẹn này chưa có phiếu dịch vụ từ kỹ thuật viên!', 'warning')
        return redirect(url_for('hoa_don_list'))

    if lh.hoaDon:
        return redirect(url_for('hoa_don_detail', ma_hd=lh.hoaDon.maHD))

    if request.method == 'POST':
        discounts = {}
        for pdv in pdvs:
            discounts[str(pdv.maPhieuDichVu)] = request.form.get(f'giam_{pdv.maPhieuDichVu}', type=int, default=0)

        try:
            hd = dao.create_hoa_don(current_user.maND, ma_lh, discounts)
            flash(f'Thanh toán & lập hóa đơn #{hd.ma_hien_thi} thành công!', 'success')
            return redirect(url_for('hoa_don_detail', ma_hd=hd.maHD))
        except Exception as ex:
            return render_template('hoa_don/create.html', lh=lh, pdvs=pdvs, err_msg=str(ex))

    return render_template('hoa_don/create.html', lh=lh, pdvs=pdvs)


@app.route('/hoa-don/<int:ma_hd>')
@role_required(VaiTro.THU_NGAN, VaiTro.QUAN_LY, VaiTro.QUAN_TRI_VIEN)
def hoa_don_detail(ma_hd):
    hd = dao.get_hoa_don(ma_hd)
    if not hd:
        flash('Không tìm thấy hóa đơn!', 'danger')
        return redirect(url_for('hoa_don_list'))
    return render_template('hoa_don/detail.html', hd=hd)

#=============================================================
@app.route('/overview')
@login_required
def overview():
    if current_user.vaiTro == VaiTro.KHACH_HANG:
        return redirect(url_for('lich_hen_cua_toi'))
    stats = dao.get_overview_stats()
    return render_template('overview.html', stats=stats)


@app.route('/khach-hang')
@role_required(VaiTro.LE_TAN, VaiTro.THU_NGAN, VaiTro.QUAN_LY, VaiTro.QUAN_TRI_VIEN)
def khach_hang_list():
    kw = request.args.get('kw', '')
    khach_hangs = dao.load_khach_hang(kw=kw)
    return render_template('khach_hang/list.html', khach_hangs=khach_hangs, kw=kw)


@app.route('/nhan-vien', methods=['GET', 'POST'])
@role_required(VaiTro.QUAN_LY, VaiTro.QUAN_TRI_VIEN, VaiTro.LE_TAN)
def nhan_vien_list():
    if request.method == 'POST':
        if current_user.vaiTro not in [VaiTro.QUAN_LY, VaiTro.QUAN_TRI_VIEN]:
            flash('Chỉ Quản lý hoặc Quản trị viên mới được thêm nhân viên!', 'danger')
            return redirect(url_for('nhan_vien_list'))

        try:
            vai_tro = VaiTro(int(request.form.get('vaiTro')))
            dao.create_nhan_vien(
                ten_nd=request.form.get('tenND'),
                sdt=request.form.get('sdt'),
                email=request.form.get('email'),
                ten_dang_nhap=request.form.get('tenDangNhap'),
                mat_khau=request.form.get('matKhau'),
                vai_tro=vai_tro,
                cccd=request.form.get('cccd'),
            )
            flash('Thêm nhân viên mới thành công!', 'success')
            return redirect(url_for('nhan_vien_list'))
        except Exception as ex:
            flash(str(ex), 'danger')

    kw = request.args.get('kw', '')
    nhan_viens = dao.load_nhan_vien(kw=kw)
    return render_template('nhan_vien/list.html', nhan_viens=nhan_viens, kw=kw)


if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)
