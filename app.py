import os
import secrets
import threading
import time

from flask import Flask, flash, jsonify, redirect, request, session, url_for

from controllers.admin_audit_controller import admin_audit_bp
from controllers.admin_customer_controller import admin_customer_bp
from controllers.admin_dashboard_controller import admin_dashboard_bp
from controllers.admin_employee_controller import admin_emp_bp
from controllers.admin_manufacturer_controller import admin_nsx_bp
from controllers.admin_order_controller import admin_order_bp
from controllers.admin_product_controller import admin_product_bp
from controllers.admin_report_controller import admin_report_bp
from controllers.admin_revenue_controller import admin_revenue_bp
from controllers.admin_voucher_controller import admin_voucher_bp
from controllers.auth_controller import auth_bp
from controllers.cart_controller import cart_bp
from controllers.checkout_controller import checkout_bp
from controllers.contact_controller import contact_bp
from controllers.home_controller import home_bp
from controllers.payment_controller import payment_bp
from controllers.product_controller import product_bp
from controllers.profile_controller import profile_bp
from controllers.store_collection_controller import store_collection_bp
from controllers.stylist_controller import stylist_bp
from controllers.user_pages_controller import user_pages_bp
from utils.db_migrations import migrate_database


app = Flask(__name__)

secret_key = os.environ.get('FLASK_SECRET_KEY', '').strip()
production_mode = os.environ.get('APP_ENV', '').lower() == 'production' or os.environ.get('FLASK_ENV', '').lower() == 'production'
if not secret_key:
    if production_mode:
        raise RuntimeError('FLASK_SECRET_KEY must be configured before running in production.')
    secret_key = secrets.token_hex(32)
    app.logger.warning('FLASK_SECRET_KEY is not set; sessions will reset when the process restarts.')
secure_cookie_setting = os.environ.get('SESSION_COOKIE_SECURE')
secure_cookie = production_mode if secure_cookie_setting is None else secure_cookie_setting.lower() in ('1', 'true', 'yes')
app.config.update(
    SECRET_KEY=secret_key,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    SESSION_COOKIE_SECURE=secure_cookie,
    MAX_CONTENT_LENGTH=2 * 1024 * 1024,
)
migrate_database()

_payment_cleanup_lock = threading.Lock()
_payment_cleanup_last = 0.0


@app.before_request
def expire_abandoned_online_orders():
    global _payment_cleanup_last
    now = time.monotonic()
    if now - _payment_cleanup_last < 60 or not _payment_cleanup_lock.acquire(blocking=False):
        return None
    try:
        from models.payment_model import expire_stale_payment_orders
        expire_stale_payment_orders()
        _payment_cleanup_last = now
    finally:
        _payment_cleanup_lock.release()
    return None


@app.before_request
def enforce_admin_access():
    if not request.path.startswith('/admin'):
        return None
    if not session.get('admin_id'):
        if request.path.startswith('/admin/api/') or request.is_json:
            return jsonify({'status': 'unauthorized', 'message': 'Vui lòng đăng nhập quản trị.'}), 401
        return redirect(url_for('auth.login', next=request.url))

    role = session.get('employee_role')
    endpoint = request.endpoint or ''
    if role == 'Quản lý':
        return None
    if endpoint.startswith('admin_product.'):
        allowed = {'NV Kho'}
    elif endpoint.startswith('admin_order.'):
        allowed = {'NV xác nhận đơn'}
    else:
        allowed = set()
    if role not in allowed:
        if request.path.startswith('/admin/api/') or request.is_json:
            return jsonify({'status': 'forbidden', 'message': 'Bạn không có quyền thực hiện thao tác này.'}), 403
        flash('Bạn không có quyền truy cập trang quản trị này.', 'error')
        destination = '/admin/orders' if role == 'NV xác nhận đơn' else '/admin/products' if role == 'NV Kho' else '/login'
        return redirect(destination)
    return None


for blueprint in (
    auth_bp, home_bp, product_bp, profile_bp, cart_bp, checkout_bp,
    admin_order_bp, admin_product_bp, admin_nsx_bp, admin_customer_bp,
    admin_emp_bp, admin_report_bp, contact_bp, admin_revenue_bp,
    admin_dashboard_bp, store_collection_bp, admin_voucher_bp,
    admin_audit_bp, user_pages_bp, payment_bp,
    stylist_bp,
):
    app.register_blueprint(blueprint)


if __name__ == '__main__':
    app.run(debug=False)
