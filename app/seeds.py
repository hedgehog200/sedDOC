from app import db
from app.models.role import Role
from app.models.department import Department
from app.models.workflow import Workflow
from app.models.request_type import RequestType
from app.models.user import User


def run_seeds():
    Role.seed()
    Department.seed()
    Workflow.seed()
    RequestType.seed()

    if not User.query.filter_by(email='admin@oras.local').first():
        admin_role = Role.query.filter_by(name='admin').first()
        admin = User(
            email='admin@oras.local',
            full_name='Administrator',
            role_id=admin_role.id if admin_role else None,
            is_active=True,
        )
        admin.set_password('admin123')
        db.session.add(admin)

    if not User.query.filter_by(email='manager@oras.local').first():
        manager_role = Role.query.filter_by(name='manager').first()
        manager = User(
            email='manager@oras.local',
            full_name='Manager User',
            role_id=manager_role.id if manager_role else None,
            is_active=True,
        )
        manager.set_password('manager123')
        db.session.add(manager)

    if not User.query.filter_by(email='employee@oras.local').first():
        employee_role = Role.query.filter_by(name='employee').first()
        employee = User(
            email='employee@oras.local',
            full_name='Employee User',
            role_id=employee_role.id if employee_role else None,
            is_active=True,
        )
        employee.set_password('employee123')
        db.session.add(employee)

    db.session.commit()
    print('Seed data created successfully!')
    print('  Admin:    admin@oras.local / admin123')
    print('  Manager:  manager@oras.local / manager123')
    print('  Employee: employee@oras.local / employee123')
