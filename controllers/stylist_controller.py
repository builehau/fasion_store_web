from flask import Blueprint, jsonify, request

from models.stylist_model import get_style_advice


stylist_bp = Blueprint('stylist', __name__)


@stylist_bp.route('/api/stylist/chat', methods=['POST'])
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get('message') or '').strip()
    if len(message) > 500:
        return jsonify({'status': 'error', 'message': 'Tin nhắn tối đa 500 ký tự.'}), 400
    try:
        result = get_style_advice(
            message,
            product_id=data.get('product_id'),
            height_cm=data.get('height_cm'),
            weight_kg=data.get('weight_kg'),
        )
        return jsonify({'status': 'success', **result})
    except Exception as exc:
        print('Lỗi trợ lý phối đồ:', exc)
        return jsonify({
            'status': 'error',
            'message': 'Mình chưa lấy được gợi ý lúc này. Bạn có thể thử lại sau hoặc lọc sản phẩm theo danh mục.',
        }), 500
