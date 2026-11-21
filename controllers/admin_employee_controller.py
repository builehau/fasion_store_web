from flask import Blueprint, render_template, request, jsonify, session
from models.admin_employee_model import get_all_employees, get_roles, save_employee, delete_employee

admin_emp_bp = Blueprint('admin_emp', __name__, url_prefix='/admin')

@admin_emp_bp.route('/employees')
def manage_employees():
    search = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)
    
    employees, total_pages = get_all_employees(search, page, 10)
    roles = get_roles()
    
    return render_template('admin/employees.html', 
                           employees=employees, 
                           roles=roles,
                           search=search, 
                           current_page=page, 
                           total_pages=total_pages)

@admin_emp_bp.route('/api/employee/save', methods=['POST'])
def api_save_emp():
    data = request.get_json()
    emp_id = data.pop('id', None)
    success, msg = save_employee(data, emp_id)
    return jsonify({'status': 'success' if success else 'error', 'message': msg})

@admin_emp_bp.route('/api/employee/delete', methods=['POST'])
def api_delete_emp():
    data = request.get_json()
    success, msg = delete_employee(data.get('id'))
    return jsonify({'status': 'success' if success else 'error', 'message': msg})