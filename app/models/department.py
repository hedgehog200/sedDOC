from app import db


class Department(db.Model):
    __tablename__ = 'departments'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=True)
    manager_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    parent = db.relationship('Department', remote_side=[id], backref='children')
    users = db.relationship('User', backref='department', lazy='dynamic',
                            foreign_keys='User.department_id')

    @staticmethod
    def seed():
        depts = ['IT', 'HR', 'Finance', 'Sales', 'Marketing', 'Operations']
        for name in depts:
            if not Department.query.filter_by(name=name).first():
                db.session.add(Department(name=name))
        db.session.commit()

    def __repr__(self):
        return f'<Department {self.name}>'
