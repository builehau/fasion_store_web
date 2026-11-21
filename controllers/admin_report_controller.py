import sqlite3
import os
from flask import Blueprint, render_template, request, jsonify, session
from models.admin_report_model import get_detailed_report_data, update_feedback_status
from models.admin_demand_model import get_demand_insights
from utils.smart_helpers import log_action

admin_report_bp = Blueprint('admin_report', __name__, url_prefix='/admin')

def get_db_connection():
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'store.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

@admin_report_bp.route('/reports')
def view_reports():
    order_status, emp_progress, feedbacks, revenue, customers, pending_cancel, needs_processing, completion_rate, pending_feedback_count = get_detailed_report_data()
    
    return render_template('admin/reports.html',
                           order_status=order_status,
                           emp_progress=emp_progress,
                           feedbacks=feedbacks,
                           revenue=revenue,
                           customers=customers,
                           pending_cancel=pending_cancel,
                           needs_processing=needs_processing,
                           completion_rate=completion_rate,
                           pending_feedback_count=pending_feedback_count)

@admin_report_bp.route('/demand')
def view_demand():
    insights, top_searches = get_demand_insights()
    restock = sum(1 for row in insights if row['recommendation'] == 'Cân nhắc nhập thêm')
    reduce = sum(1 for row in insights if row['recommendation'] == 'Giảm nhập, ưu tiên đẩy tồn')
    max_score = max((int(row['demand_score']) for row in insights), default=0)
    for row in insights:
        row['demand_percent'] = round(int(row['demand_score']) * 100 / max_score) if max_score else 0
    signals = {
        'views': sum(int(row['views']) for row in insights),
        'searches': sum(int(row['searches']) for row in insights),
        'favorites': sum(int(row['favorites']) for row in insights),
        'sold': sum(int(row['sold']) for row in insights),
    }
    signals['total'] = sum(signals.values())
    return render_template('admin/demand.html', insights=insights, top_searches=top_searches,
                           restock=restock, reduce=reduce, signals=signals,
                           max_score=max_score)

@admin_report_bp.route('/api/feedback/reply', methods=['POST'])
def api_reply_feedback():
    data = request.get_json()
    fb_id = data.get('id')
    reply_content = data.get('reply_content', 'Quản trị viên đã tiếp nhận, kiểm tra và xử lý xong báo cáo của bạn. Cảm ơn bạn đã đóng góp ý kiến!')
    
    if update_feedback_status(fb_id):
        conn = get_db_connection()
        try:
            # 1. TÌM ID KHÁCH HÀNG VÀ GỬI THÔNG BÁO
            conn.execute("CREATE TABLE IF NOT EXISTS notifications (id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER NOT NULL, title TEXT NOT NULL, content TEXT NOT NULL, is_read INTEGER DEFAULT 0, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
            fb = conn.execute("SELECT customer_id, chu_de FROM feedbacks WHERE id = ?", (fb_id,)).fetchone()
            if fb and fb['customer_id']:
                conn.execute("""
                    INSERT INTO notifications (customer_id, title, content) 
                    VALUES (?, ?, ?)
                """, (fb['customer_id'], f"Phản hồi về: {fb['chu_de']}", reply_content))
            
            # 2. GHI NHẬT KÝ HỆ THỐNG
            log_action(conn, None, "Phản hồi báo cáo", f"Đã trả lời Report ID: {fb_id}")
            conn.commit()
        except Exception as e:
            print("Lỗi khi gửi thông báo/nhật ký:", e)
        finally:
            conn.close()
            
        return jsonify({'status': 'success', 'message': 'Đã phản hồi và gửi thông báo cho khách!'})
        
    return jsonify({'status': 'error', 'message': 'Lỗi cập nhật trạng thái!'}), 500
