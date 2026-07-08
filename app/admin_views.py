from flask_admin import AdminIndexView
from flask_admin.contrib.sqla import ModelView
from flask_login import current_user
from flask import redirect, url_for, flash
from app import admin, db
from app.models.user import User
from app.models.role import Role
from app.models.department import Department
from app.models.request import Request
from app.models.request_type import RequestType
from app.models.workflow import Workflow
from app.models.approval import Approval
from app.models.audit_log import AuditLog


class CustomAdminIndexView(AdminIndexView):
    def is_accessible(self):
        return current_user.is_authenticated and current_user.has_permission('*')

    def inaccessible_callback(self, name, **kwargs):
        flash('Admin access required', 'danger')
        return redirect(url_for('auth.login'))

    def render(self, template, **kwargs):
        user_count = User.query.count()
        request_count = Request.query.count()
        type_count = RequestType.query.count()
        approval_count = Approval.query.count()
        recent_requests = Request.query.order_by(Request.created_at.desc()).limit(10).all()
        return super().render(
            template,
            user_count=user_count,
            request_count=request_count,
            type_count=type_count,
            approval_count=approval_count,
            recent_requests=recent_requests,
            **kwargs
        )


class SecureModelView(ModelView):
    def is_accessible(self):
        return current_user.is_authenticated and current_user.has_permission('*')

    def inaccessible_callback(self, name, **kwargs):
        flash('Admin access required', 'danger')
        return redirect(url_for('auth.login'))


class UserAdmin(SecureModelView):
    column_list = ['id', 'email', 'full_name', 'department', 'role', 'is_active', 'created_at']
    column_searchable_list = ['email', 'full_name']
    column_filters = ['is_active', 'role', 'department']
    form_excluded_columns = ['password_hash', 'requests', 'approvals', 'audit_logs']


class RequestAdmin(SecureModelView):
    column_list = ['id', 'title', 'status', 'author', 'request_type', 'workflow', 'created_at']
    column_searchable_list = ['title']
    column_filters = ['status', 'request_type']


class AuditLogAdmin(SecureModelView):
    column_list = ['id', 'request', 'user', 'action', 'created_at']
    column_filters = ['action', 'created_at']
    can_create = False
    can_edit = False
    can_delete = False


def init_admin_views(app):
    admin.index_view = CustomAdminIndexView(
        name='Главная',
        url='/flask-admin',
        template='admin/index.html'
    )
    admin.add_view(UserAdmin(User, db.session, name='Пользователи'))
    admin.add_view(SecureModelView(Role, db.session, name='Роли'))
    admin.add_view(SecureModelView(Department, db.session, name='Отделы'))
    admin.add_view(RequestAdmin(Request, db.session, name='Заявки'))
    admin.add_view(SecureModelView(RequestType, db.session, name='Типы заявок'))
    admin.add_view(SecureModelView(Workflow, db.session, name='Маршруты'))
    admin.add_view(SecureModelView(Approval, db.session, name='Согласования'))
    admin.add_view(AuditLogAdmin(AuditLog, db.session, name='Audit Log'))
