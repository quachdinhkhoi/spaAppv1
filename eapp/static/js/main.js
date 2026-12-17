async function refreshAvailableKTVs(config) {
    const dvEl = document.getElementById(config.dvId);
    const ngayEl = document.getElementById(config.ngayId);
    const gioEl = document.getElementById(config.gioId);
    const ktvEl = document.getElementById(config.ktvId);
    const infoEl = config.infoId ? document.getElementById(config.infoId) : null;

    if (!dvEl || !ngayEl || !gioEl || !ktvEl) return;

    const maDv = dvEl.value;
    const ngay = ngayEl.value;
    const gio = gioEl.value;

    if (!ngay || !gio) return;

    const currentVal = ktvEl.value;
    const params = new URLSearchParams({
        ma_dv: maDv || '',
        ngay: ngay,
        gio: gio,
    });
    if (config.excludeLhId) {
        params.append('exclude_lh_id', config.excludeLhId);
    }

    try {
        const res = await fetch(`/api/available-ktvs?${params.toString()}`);
        const data = await res.json();
        if (!data.ok) return;

        ktvEl.innerHTML = '';
        const defaultOpt = document.createElement('option');
        defaultOpt.value = '';
        defaultOpt.textContent = config.optionalLabel || '-- Chọn nhân viên --';
        ktvEl.appendChild(defaultOpt);

        let availableCount = 0;
        for (const ktv of data.ktvs) {
            const opt = document.createElement('option');
            opt.value = ktv.maKTV;
            if (ktv.available) {
                availableCount++;
                opt.textContent = `${ktv.tenND} (${ktv.so_khach}/${ktv.gioi_han} khách/ngày)`;
            } else {
                opt.textContent = `${ktv.tenND} - Không khả dụng (${ktv.reason})`;
                opt.disabled = true;
            }
            if (String(ktv.maKTV) === String(currentVal) && ktv.available) {
                opt.selected = true;
            }
            ktvEl.appendChild(opt);
        }

        if (infoEl) {
            if (availableCount === 0) {
                infoEl.className = 'alert alert-danger py-2 px-3 small mt-2 mb-0';
                infoEl.innerHTML = '<i class="bi bi-exclamation-triangle me-1"></i> Không có kỹ thuật viên khả dụng ở khung giờ này (trùng lịch hoặc đạt giới hạn khách/ngày). Vui lòng chọn ngày/giờ khác!';
            } else {
                infoEl.className = 'alert alert-info py-2 px-3 small mt-2 mb-0';
                infoEl.innerHTML = `<i class="bi bi-info-circle me-1"></i> Có <strong>${availableCount}</strong> kỹ thuật viên còn lịch trống và chưa đạt giới hạn khách/ngày.`;
            }
        }
    } catch (err) {
        console.error('Lỗi kiểm tra KTV:', err);
    }
}

function initKtvAvailabilityChecker(config) {
    const ids = [config.dvId, config.ngayId, config.gioId];
    for (const id of ids) {
        const el = document.getElementById(id);
        if (el) {
            el.addEventListener('change', () => refreshAvailableKTVs(config));
        }
    }
    refreshAvailableKTVs(config);
}