from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from app.services.auth_service import AuthService
from app.models.department import Department

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user, error = AuthService.login(email, password)
        if error:
            flash(error, 'danger')
        else:
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard.index'))

    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')
        full_name = request.form.get('full_name')
        department_id = request.form.get('department_id')

        if password != confirm:
            flash('Passwords do not match', 'danger')
        else:
            department_id = int(department_id) if department_id else None
            user, error = AuthService.register(email, password, full_name, department_id)
            if error:
                flash(error, 'danger')
            else:
                flash('Registration successful. Please log in.', 'success')
                return redirect(url_for('auth.login'))

    departments = Department.query.all()
    return render_template('auth/register.html', departments=departments)


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        from app.services.auth_service import AuthService
        old_pw = request.form.get('old_password')
        new_pw = request.form.get('new_password')
        success, msg = AuthService.change_password(current_user, old_pw, new_pw)
        flash(msg, 'success' if success else 'danger')
        return redirect(url_for('auth.profile'))

    return render_template('auth/profile.html')
