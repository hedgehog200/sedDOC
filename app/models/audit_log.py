from datetime import datetime, timezone
from app import db


class AuditLog(db.Model):
    __tablename__ = 'audit_logs'

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey('requests.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    action = db.Column(db.String(50), nullable=False)
    old_value = db.Column(db.Text, nullable=True)
    new_value = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship('User', backref='audit_logs')

    @staticmethod
    def log(request_id, user_id, action, old_value=None, new_value=None):
        log = AuditLog(
            request_id=request_id,
            user_id=user_id,
            action=action,
            old_value=str(old_value) if old_value else None,
            new_value=str(new_value) if new_value else None,
        )
        db.session.add(log)
        return log

    def __repr__(self):
        return f'<AuditLog {self.id}: {self.action}>'
