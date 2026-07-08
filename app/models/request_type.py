from app import db


class RequestType(db.Model):
    __tablename__ = 'request_types'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, default='')
    schema = db.Column(db.JSON, default=dict)
    workflow_id = db.Column(db.Integer, db.ForeignKey('workflows.id'), nullable=True)
    is_active = db.Column(db.Boolean, default=True)

    workflow = db.relationship('Workflow', backref='request_types')
    requests = db.relationship('Request', backref='request_type', lazy='dynamic')

    @staticmethod
    def seed():
        types = [
            {
                'name': 'Отпуск',
                'description': 'Заявка на ежегодный оплачиваемый отпуск',
                'schema': {
                    'fields': [
                        {'name': 'start_date', 'label': 'Дата начала', 'type': 'date', 'required': True},
                        {'name': 'end_date', 'label': 'Дата окончания', 'type': 'date', 'required': True},
                        {'name': 'reason', 'label': 'Причина', 'type': 'textarea', 'required': False},
                    ]
                },
                'workflow_id': 1,
            },
            {
                'name': 'Командировка',
                'description': 'Заявка на служебную командировку',
                'schema': {
                    'fields': [
                        {'name': 'destination', 'label': 'Место назначения', 'type': 'text', 'required': True},
                        {'name': 'start_date', 'label': 'Дата начала', 'type': 'date', 'required': True},
                        {'name': 'end_date', 'label': 'Дата окончания', 'type': 'date', 'required': True},
                        {'name': 'purpose', 'label': 'Цель поездки', 'type': 'textarea', 'required': True},
                        {'name': 'budget', 'label': 'Бюджет', 'type': 'number', 'required': False},
                    ]
                },
                'workflow_id': 1,
            },
            {
                'name': 'Закупка',
                'description': 'Заявка на закупку оборудования/материалов',
                'schema': {
                    'fields': [
                        {'name': 'item_name', 'label': 'Наименование', 'type': 'text', 'required': True},
                        {'name': 'quantity', 'label': 'Количество', 'type': 'number', 'required': True},
                        {'name': 'estimated_cost', 'label': 'Примерная стоимость', 'type': 'number', 'required': True},
                        {'name': 'justification', 'label': 'Обоснование', 'type': 'textarea', 'required': True},
                    ]
                },
                'workflow_id': 2,
            },
        ]
        for t in types:
            if not RequestType.query.filter_by(name=t['name']).first():
                db.session.add(RequestType(**t))
        db.session.commit()

    def __repr__(self):
        return f'<RequestType {self.name}>'
