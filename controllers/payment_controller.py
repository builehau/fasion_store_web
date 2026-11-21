import os

from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for

from models.payment_model import (create_sepay_attempt, create_vnpay_attempt,
                                  expire_stale_payment_orders, handle_sepay_webhook,
                                  handle_vnpay_callback)
from models.checkout_model import get_db_connection
from services.sepay_service import bank_account, make_qr_url, sepay_is_configured
from services.vnpay_service import vnpay_is_configured


payment_bp = Blueprint('payment', __name__)


@payment_bp.route('/payment/qr/<int:invoice_id>')
def sepay_qr(invoice_id):
    customer_id = session.get('user_id') or session.get('customer_id')
    if not customer_id:
        return redirect(url_for('auth.login', next=request.url))
    conn = get_db_connection()
    try:
        invoice = conn.execute('SELECT * FROM invoices WHERE id=? AND ma_kh=?',
                               (invoice_id, customer_id)).fetchone()
        if not invoice:
            flash('Không tìm thấy đơn hàng.', 'error')
            return redirect(url_for('profile.profile'))
        purpose = 'deposit' if invoice['phuong_thuc_tt'] == 'COD' else 'full'
        attempt = conn.execute('''
            SELECT * FROM payment_attempts WHERE invoice_id=? AND provider='sepay' AND purpose=?
            ORDER BY id DESC LIMIT 1
        ''', (invoice_id, purpose)).fetchone()
        if not attempt:
            flash('Đơn hàng chưa có thông tin chuyển khoản QR.', 'error')
            return redirect(url_for('profile.profile'))
        amount = int(attempt['amount'])
        qr_url = make_qr_url(amount, attempt['gateway_ref'])
        account_name = os.environ.get('SEPAY_ACCOUNT_NAME', '').strip()
        remaining = max(0, int(invoice['tong_tien']) - int(invoice['deposit_paid_amount'] or 0))
        return render_template('user/payment_qr.html', invoice=dict(invoice), attempt=dict(attempt),
                               amount=amount, qr_url=qr_url, bank_account=bank_account(),
                               account_name=account_name, purpose=purpose, remaining=remaining,
                               sepay_configured=sepay_is_configured())
    finally:
        conn.close()


@payment_bp.route('/api/payment/status/<int:invoice_id>')
def payment_status(invoice_id):
    customer_id = session.get('user_id') or session.get('customer_id')
    if not customer_id:
        return jsonify({'status': 'unauthorized'}), 401
    conn = get_db_connection()
    try:
        invoice = conn.execute('''SELECT payment_status,trang_thai,deposit_amount,deposit_paid_amount,
                                 tong_tien FROM invoices WHERE id=? AND ma_kh=?''',
                               (invoice_id, customer_id)).fetchone()
        if not invoice:
            return jsonify({'status': 'not_found'}), 404
        return jsonify({
            'status': 'success', 'payment_status': invoice['payment_status'],
            'order_status': invoice['trang_thai'],
            'deposit_paid': int(invoice['deposit_paid_amount'] or 0),
            'deposit_amount': int(invoice['deposit_amount'] or 0),
            'remaining_cod': max(0, int(invoice['tong_tien']) - int(invoice['deposit_paid_amount'] or 0)),
        })
    finally:
        conn.close()


@payment_bp.route('/payment/sepay/webhook', methods=['POST'])
def sepay_webhook():
    result, status_code = handle_sepay_webhook(request.get_json(silent=True),
                                               request.headers.get('Authorization'))
    return jsonify(result), status_code


@payment_bp.route('/payment/vnpay/return')
def vnpay_return():
    result = handle_vnpay_callback(request.args.to_dict(flat=True))
    if result['code'] == '00' and result['success']:
        flash('VNPay đã xác nhận thanh toán. Đơn hàng đang được xử lý.', 'success')
    elif result['code'] == '00':
        flash('Thanh toán chưa thành công. Bạn có thể thử lại trong hồ sơ đơn hàng.', 'error')
    else:
        flash('Chưa xác nhận được kết quả giao dịch. Vui lòng kiểm tra lại trong hồ sơ đơn hàng.', 'error')
    return redirect(url_for('profile.profile'))


@payment_bp.route('/payment/vnpay/ipn', methods=['GET', 'POST'])
def vnpay_ipn():
    """Server-to-server callback configured in the VNPay merchant portal."""
    params = request.values.to_dict(flat=True)
    result = handle_vnpay_callback(params)
    return jsonify({'RspCode': result['code'], 'Message': result['message']}), 200


@payment_bp.route('/payment/vnpay/retry/<int:invoice_id>')
def retry_vnpay(invoice_id):
    customer_id = session.get('user_id') or session.get('customer_id')
    if not customer_id:
        return redirect(url_for('auth.login', next=request.url))
    if not vnpay_is_configured():
        flash('Thanh toán trực tuyến chưa được cấu hình cho cửa hàng.', 'error')
        return redirect(url_for('profile.profile'))

    expire_stale_payment_orders()
    try:
        payment_url = create_vnpay_attempt(invoice_id, customer_id, request.remote_addr or '127.0.0.1')
        return redirect(payment_url)
    except ValueError as exc:
        flash(str(exc), 'error')
    except Exception as exc:
        print('Không thể tạo lại liên kết VNPay:', exc)
        flash('Không thể tạo liên kết thanh toán lúc này. Vui lòng thử lại sau.', 'error')
    return redirect(url_for('profile.profile'))
