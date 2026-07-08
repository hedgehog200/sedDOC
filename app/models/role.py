from app import db


class Role(db.Model):
    __tablename__ = 'roles'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    permissions = db.Column(db.JSON, default=dict)

    users = db.relationship('User', backref='role', lazy='dynamic')

    @staticmethod
    def seed():
        roles = [
            {'name': 'employee', 'permissions': {'create_requests': True, 'view_own': True}},
            {'name': 'manager', 'permissions': {'create_requests': True, 'view_own': True, 'approve': True, 'view_department': True}},
            {'name': 'accountant', 'permissions': {'create_requests': True, 'view_own': True, 'approve': True, 'view_financial': True}},
            {'name': 'admin', 'permissions': {'*': True}},
        ]
        for r in roles:
            if not Role.query.filter_by(name=r['name']).first():
                db.session.add(Role(**r))
        db.session.commit()

    def __repr__(self):
        return f'<Role {self.name}>'
