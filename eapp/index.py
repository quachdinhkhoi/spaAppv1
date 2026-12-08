import os
import sys
from datetime import datetime
from flask import flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from eapp import app, dao
# , login)
from eapp.models import KyThuatVien, TrangThaiLichHen, VaiTro
@app.route('/')
def index():
    return render_template('index.html')
@app.route('/overview')
def overview():
    return render_template('overview.html')

if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)
