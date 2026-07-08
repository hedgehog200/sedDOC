from app import db


class Workflow(db.Model):
    __tablename__ = 'workflows'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, default='')
    steps = db.Column(db.JSON, default=list)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    requests = db.relationship('Request', backref='workflow', lazy='dynamic')

    @staticmethod
    def seed():
        workflows = [
            {
                'name': 'Линейное согласование',
                'description': 'Последовательное согласование: руководитель -> бухгалтер',
                'steps': [
                    {'step': 1, 'role': 'manager', 'type': 'approval', 'label': 'Согласование руководителем'},
                    {'step': 2, 'role': 'accountant', 'type': 'approval', 'label': 'Согласование бухгалтером'},
                ]
            },
            {
                'name': 'Параллельное согласование',
                'description': 'Одновременное согласование руководителем и бухгалтером',
                'steps': [
                    {'step': 1, 'role': 'manager', 'type': 'parallel', 'label': 'Согласование руководителем'},
                    {'step': 1, 'role': 'accountant', 'type': 'parallel', 'label': 'Согласование бухгалтером'},
                    {'step': 2, 'role': 'admin', 'type': 'approval', 'label': 'Финальное утверждение'},
                ]
            },
        ]
        for w in workflows:
            if not Workflow.query.filter_by(name=w['name']).first():
                db.session.add(Workflow(**w))
        db.session.commit()

    def __repr__(self):
        return f'<Workflow {self.name}>'
