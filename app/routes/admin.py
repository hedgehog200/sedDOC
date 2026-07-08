from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models.user import User
from app.models.role import Role
from app.models.department import Department
from app.models.request_type import RequestType
from app.models.workflow import Workflow

admin_bp = Blueprint('admin_panel', __name__, url_prefix='/admin')


def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.has_permission('*'):
            flash('Admin access required', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/')
@login_required
@admin_required
def index():
    stats = {
        'users': User.query.count(),
        'departments': Department.query.count(),
        'request_types': RequestType.query.count(),
        'workflows': Workflow.query.count(),
    }
    return render_template('admin_panel/index.html', stats=stats)


@admin_bp.route('/users')
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin_panel/users.html', users=all_users)


@admin_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        flash('User not found', 'danger')
        return redirect(url_for('admin_panel.users'))

    if request.method == 'POST':
        user.full_name = request.form.get('full_name', user.full_name)
        user.email = request.form.get('email', user.email)
        user.role_id = int(request.form.get('role_id')) if request.form.get('role_id') else user.role_id
        user.department_id = int(request.form.get('department_id')) if request.form.get('department_id') else user.department_id
        user.is_active = request.form.get('is_active') == 'on'
        db.session.commit()
        flash('User updated', 'success')
        return redirect(url_for('admin_panel.users'))

    roles = Role.query.all()
    departments = Department.query.all()
    return render_template('admin_panel/edit_user.html', user=user, roles=roles, departments=departments)


@admin_bp.route('/users/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_user():
    if request.method == 'POST':
        from app.services.auth_service import AuthService
        email = request.form.get('email')
        password = request.form.get('password')
        full_name = request.form.get('full_name')
        department_id = request.form.get('department_id')
        role_id = request.form.get('role_id')

        department_id = int(department_id) if department_id else None
        user, error = AuthService.register(email, password, full_name, department_id)
        if error:
            flash(error, 'danger')
        else:
            if role_id:
                user.role_id = int(role_id)
            db.session.commit()
            flash('User created', 'success')
            return redirect(url_for('admin_panel.users'))

    roles = Role.query.all()
    departments = Department.query.all()
    return render_template('admin_panel/create_user.html', roles=roles, departments=departments)


@admin_bp.route('/request-types')
@login_required
@admin_required
def request_types():
    types = RequestType.query.all()
    return render_template('admin_panel/request_types.html', types=types)


@admin_bp.route('/request-types/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_request_type():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description', '')
        workflow_id = request.form.get('workflow_id')
        fields_json = request.form.get('fields_json', '[]')

        if not name:
            flash('Name is required', 'danger')
            return redirect(url_for('admin_panel.create_request_type'))

        try:
            import json
            schema = {'fields': json.loads(fields_json)}
        except json.JSONDecodeError:
            schema = {'fields': []}

        req_type = RequestType(
            name=name,
            description=description,
            schema=schema,
            workflow_id=int(workflow_id) if workflow_id else None,
            is_active=True,
        )
        db.session.add(req_type)
        db.session.commit()
        flash('Request type created', 'success')
        return redirect(url_for('admin_panel.request_types'))

    workflows = Workflow.query.all()
    return render_template('admin_panel/create_request_type.html', workflows=workflows)


@admin_bp.route('/request-types/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_request_type(id):
    req_type = db.session.get(RequestType, id)
    if not req_type:
        flash('Request type not found', 'danger')
        return redirect(url_for('admin_panel.request_types'))

    if request.method == 'POST':
        req_type.name = request.form.get('name', req_type.name)
        req_type.description = request.form.get('description', req_type.description)
        workflow_id = request.form.get('workflow_id')
        req_type.workflow_id = int(workflow_id) if workflow_id else None
        fields_json = request.form.get('fields_json', '[]')

        try:
            import json
            req_type.schema = {'fields': json.loads(fields_json)}
        except json.JSONDecodeError:
            pass

        db.session.commit()
        flash('Request type updated', 'success')
        return redirect(url_for('admin_panel.request_types'))

    workflows = Workflow.query.all()
    return render_template('admin_panel/edit_request_type.html', req_type=req_type, workflows=workflows)


@admin_bp.route('/request-types/<int:id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_request_type(id):
    req_type = db.session.get(RequestType, id)
    if req_type:
        req_type.is_active = not req_type.is_active
        db.session.commit()
    return '', 204


@admin_bp.route('/request-types/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_request_type(id):
    req_type = db.session.get(RequestType, id)
    if req_type:
        db.session.delete(req_type)
        db.session.commit()
        flash('Request type deleted', 'success')
    return redirect(url_for('admin_panel.request_types'))


@admin_bp.route('/workflows')
@login_required
@admin_required
def workflows():
    all_workflows = Workflow.query.all()
    return render_template('admin_panel/workflows.html', workflows=all_workflows)
