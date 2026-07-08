from app import db
from app.models.user import User
from app.models.role import Role
from app.models.department import Department


class AuthService:

    @staticmethod
    def register(email, password, full_name, department_id=None):
        if User.query.filter_by(email=email).first():
            return None, 'Email already registered'

        employee_role = Role.query.filter_by(name='employee').first()
        if not employee_role:
            return None, 'Default role not found'

        user = User(
            email=email,
            full_name=full_name,
            department_id=department_id,
            role_id=employee_role.id,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user, None

    @staticmethod
    def login(email, password):
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            return None, 'Invalid email or password'
        if not user.is_active:
            return None, 'Account is disabled'
        return user, None

    @staticmethod
    def change_password(user, old_password, new_password):
        if not user.check_password(old_password):
            return False, 'Current password is incorrect'
        user.set_password(new_password)
        db.session.commit()
        return True, 'Password changed successfully'

    @staticmethod
    def get_users_by_role(role_name):
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            return []
        return User.query.filter_by(role_id=role.id, is_active=True).all()
