from datetime import datetime, timezone
from app import db


class Approval(db.Model):
    __tablename__ = 'approvals'

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey('requests.id'), nullable=False)
    step_number = db.Column(db.Integer, nullable=False)
    approver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(20), default='pending', index=True)
    comment = db.Column(db.Text, default='')
    decided_at = db.Column(db.DateTime, nullable=True)
    due_date = db.Column(db.DateTime, nullable=True)

    STATUSES = ['pending', 'approved', 'rejected']

    def approve(self, comment=''):
        self.status = 'approved'
        self.comment = comment
        self.decided_at = datetime.now(timezone.utc)

    def reject(self, comment=''):
        self.status = 'rejected'
        self.comment = comment
        self.decided_at = datetime.now(timezone.utc)

    def __repr__(self):
        return f'<Approval {self.id}: request={self.request_id} step={self.step_number}>'
