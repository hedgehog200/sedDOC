import os
import uuid
from werkzeug.utils import secure_filename
from app import db
from app.models.request import Request
from app.models.approval import Approval
from app.models.attachment import Attachment
from app.models.audit_log import AuditLog
from app.models.user import User
from app.models.workflow import Workflow
from app.services.notification_service import NotificationService


class RequestService:

    @staticmethod
    def create(user, type_id, title, description='', data=None, workflow_id=None):
        req = Request(
            type_id=type_id,
            author_id=user.id,
            workflow_id=workflow_id,
            status='draft',
            title=title,
            description=description,
            data=data or {},
        )
        db.session.add(req)
        db.session.commit()
        AuditLog.log(req.id, user.id, 'created')
        return req

    @staticmethod
    def submit(user, request_id):
        req = db.session.get(Request, request_id)
        if not req:
            return None, 'Request not found'
        if req.author_id != user.id:
            return None, 'Only author can submit'
        if req.status != 'draft':
            return None, f'Cannot submit in status {req.status}'

        req.status = 'pending'
        workflow = req.workflow or (req.request_type.workflow if req.request_type else None)

        if workflow and workflow.steps:
            step_zero = workflow.steps[0]
            approvers = RequestService._get_approvers_for_step(step_zero, req)

            for approver in approvers:
                approval = Approval(
                    request_id=req.id,
                    step_number=step_zero['step'],
                    approver_id=approver.id,
                    status='pending',
                )
                db.session.add(approval)

            for approver in approvers:
                NotificationService.notify(
                    approver,
                    f'Новая заявка на согласование: {req.title}',
                    f'Заявка #{req.id} от {user.full_name} требует вашего согласования.',
                )

        AuditLog.log(req.id, user.id, 'submitted', old_value='draft', new_value='pending')
        db.session.commit()
        return req, None

    @staticmethod
    def approve(user, request_id, comment=''):
        req = db.session.get(Request, request_id)
        if not req:
            return None, 'Request not found'
        if req.status != 'pending':
            return None, f'Cannot approve in status {req.status}'

        approval = Approval.query.filter_by(
            request_id=req.id, approver_id=user.id, status='pending'
        ).first()
        if not approval:
            return None, 'No pending approval found for you'

        approval.approve(comment)
        AuditLog.log(req.id, user.id, 'approved', new_value=f'Step {approval.step_number} approved')

        pending = Approval.query.filter_by(
            request_id=req.id, status='pending'
        ).count()

        if pending == 0:
            req.status = 'approved'
            AuditLog.log(req.id, user.id, 'approved', old_value='pending', new_value='approved')
            NotificationService.notify(
                req.author,
                f'Заявка одобрена: {req.title}',
                f'Ваша заявка #{req.id} полностью одобрена.',
            )

        db.session.commit()
        return req, None

    @staticmethod
    def reject(user, request_id, comment=''):
        req = db.session.get(Request, request_id)
        if not req:
            return None, 'Request not found'
        if req.status != 'pending':
            return None, f'Cannot reject in status {req.status}'

        approval = Approval.query.filter_by(
            request_id=req.id, approver_id=user.id, status='pending'
        ).first()
        if not approval:
            return None, 'No pending approval found for you'

        approval.reject(comment)
        req.status = 'rejected'
        AuditLog.log(req.id, user.id, 'rejected', old_value='pending', new_value='rejected')

        NotificationService.notify(
            req.author,
            f'Заявка отклонена: {req.title}',
            f'Ваша заявка #{req.id} отклонена. Причина: {comment}',
        )

        db.session.commit()
        return req, None

    @staticmethod
    def return_to_rework(user, request_id, comment=''):
        req = db.session.get(Request, request_id)
        if not req:
            return None, 'Request not found'
        if req.status != 'pending':
            return None, f'Cannot return in status {req.status}'

        approval = Approval.query.filter_by(
            request_id=req.id, approver_id=user.id, status='pending'
        ).first()
        if not approval:
            return None, 'No pending approval found for you'

        approval.reject(comment)
        req.status = 'rework'
        AuditLog.log(req.id, user.id, 'returned', old_value='pending', new_value='rework')

        NotificationService.notify(
            req.author,
            f'Заявка на доработку: {req.title}',
            f'Ваша заявка #{req.id} возвращена на доработку. Причина: {comment}',
        )

        db.session.commit()
        return req, None

    @staticmethod
    def add_attachment(user, request_id, file_storage):
        req = db.session.get(Request, request_id)
        if not req:
            return None, 'Request not found'
        if req.author_id != user.id and req.status != 'draft':
            return None, 'Cannot attach files at this stage'

        ext = file_storage.filename.rsplit('.', 1)[-1].lower() if '.' in file_storage.filename else ''
        unique_name = f'{uuid.uuid4().hex}.{ext}'
        upload_folder = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'uploads'
        )
        os.makedirs(upload_folder, exist_ok=True)
        file_path = os.path.join(upload_folder, unique_name)
        file_storage.save(file_path)

        attachment = Attachment(
            request_id=req.id,
            filename=unique_name,
            original_filename=secure_filename(file_storage.filename),
            file_path=file_path,
            file_size=os.path.getsize(file_path),
            mime_type=file_storage.content_type or 'application/octet-stream',
        )
        db.session.add(attachment)
        db.session.commit()
        return attachment, None

    @staticmethod
    def get_user_requests(user, status=None, type_id=None, search=None):
        query = Request.query.filter_by(author_id=user.id)
        if status:
            query = query.filter_by(status=status)
        if type_id:
            query = query.filter_by(type_id=type_id)
        if search:
            query = query.filter(Request.title.ilike(f'%{search}%'))
        return query.order_by(Request.created_at.desc()).all()

    @staticmethod
    def get_pending_approvals(user):
        approvals = Approval.query.filter_by(
            approver_id=user.id, status='pending'
        ).all()
        return [a.request for a in approvals if a.request]

    @staticmethod
    def _get_approvers_for_step(step, request):
        role_name = step.get('role', 'manager')
        role = __import__('app.models.role', fromlist=['Role']).Role
        role_obj = role.query.filter_by(name=role_name).first()
        if not role_obj:
            return []

        if role_name == 'manager' and request.author.department:
            dept_manager = User.query.filter_by(
                department_id=request.author.department_id,
                role_id=role_obj.id,
                is_active=True
            ).all()
            if dept_manager:
                return dept_manager

        return User.query.filter_by(role_id=role_obj.id, is_active=True).all()

    @staticmethod
    def get_by_id(request_id):
        return db.session.get(Request, request_id)
