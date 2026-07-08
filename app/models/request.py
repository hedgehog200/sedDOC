from datetime import datetime, timezone
from app import db


class Request(db.Model):
    __tablename__ = 'requests'

    id = db.Column(db.Integer, primary_key=True)
    type_id = db.Column(db.Integer, db.ForeignKey('request_types.id'), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    workflow_id = db.Column(db.Integer, db.ForeignKey('workflows.id'), nullable=True)
    status = db.Column(
        db.String(20),
        default='draft',
        index=True
    )
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    data = db.Column(db.JSON, default=dict)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    approvals = db.relationship('Approval', backref='request', lazy='dynamic',
                                cascade='all, delete-orphan')
    attachments = db.relationship('Attachment', backref='request', lazy='dynamic',
                                  cascade='all, delete-orphan')
    audit_logs = db.relationship('AuditLog', backref='request', lazy='dynamic',
                                 cascade='all, delete-orphan')

    STATUSES = ['draft', 'pending', 'rework', 'approved', 'rejected', 'archived']
    STATUS_LABELS = {
        'draft': 'Черновик',
        'pending': 'На согласовании',
        'rework': 'На доработке',
        'approved': 'Одобрено',
        'rejected': 'Отклонено',
        'archived': 'Архив',
    }

    @property
    def status_label(self):
        return self.STATUS_LABELS.get(self.status, self.status)

    @property
    def type_name(self):
        return self.request_type.name if self.request_type else ''

    @property
    def author_name(self):
        return self.author.full_name if self.author else ''

    @property
    def current_step(self):
        pending = Approval.query.filter_by(
            request_id=self.id, status='pending'
        ).order_by(Approval.step_number).first()
        if pending:
            return pending.step_number
        return None

    def can_edit(self, user):
        return self.status == 'draft' and self.author_id == user.id

    def can_submit(self, user):
        return self.status == 'draft' and self.author_id == user.id

    def __repr__(self):
        return f'<Request {self.id}: {self.title}>'
