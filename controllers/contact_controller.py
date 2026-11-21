import sqlite3
import os
from flask import Blueprint, render_template, request, flash, redirect, url_for, session

contact_bp = Blueprint('contact', __name__)

def get_db_connection():
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'store.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

@contact_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        ten_kh = request.form.get('ten_kh')
        email = request.form.get('email')
        chu_de = request.form.get('chu_de')
        noi_dung = request.form.get('noi_dung')
        
        # Bắt ID của khách hàng đang đăng nhập
        customer_id = session.get('user_id') or session.get('customer_id')

        conn = get_db_connection()
        
        # Tạo bảng feedbacks (Thêm cột customer_id)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS feedbacks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER,
                ten_kh TEXT NOT NULL,
                email TEXT NOT NULL,
                chu_de TEXT NOT NULL,
                noi_dung TEXT NOT NULL,
                ngay_gui TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                trang_thai TEXT DEFAULT 'Chờ xử lý'
            )
        """)
        
        # Tự động cập nhật cột customer_id nếu bảng cũ chưa có
        try:
            conn.execute("ALTER TABLE feedbacks ADD COLUMN customer_id INTEGER")
        except:
            pass

        # Ghi dữ liệu
        conn.execute("INSERT INTO feedbacks (customer_id, ten_kh, email, chu_de, noi_dung) VALUES (?, ?, ?, ?, ?)",
                     (customer_id, ten_kh, email, chu_de, noi_dung))
        conn.commit()
        conn.close()

        flash("Cảm ơn bạn! Phản hồi của bạn đã được gửi đến ban quản trị.", "success")
        return redirect(url_for('contact.contact'))

    return render_template('user/contact.html')