from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
from app.models.request import Request
from app.models.request_type import RequestType
from app.services.request_service import RequestService

requests_bp = Blueprint('requests', __name__, url_prefix='/requests')


@requests_bp.route('/new', methods=['GET', 'POST'])
@login_required
def new():
    if request.method == 'POST':
        type_id = request.form.get('type_id')
        title = request.form.get('title')
        description = request.form.get('description', '')

        req_type = RequestType.query.get_or_404(int(type_id))
        data = {}
        if req_type.schema and req_type.schema.get('fields'):
            for field in req_type.schema['fields']:
                val = request.form.get(field['name'])
                if field.get('required') and not val:
                    flash(f'Поле {field["label"]} обязательно', 'danger')
                    return redirect(url_for('requests.new'))
                data[field['name']] = val

        workflow_id = req_type.workflow_id
        req, error = RequestService.create(
            current_user, int(type_id), title, description, data, workflow_id
        )
        if error:
            flash(error, 'danger')
        else:
            flash('Заявка создана', 'success')
            return redirect(url_for('requests.view', id=req.id))

    types = RequestType.query.filter_by(is_active=True).all()
    return render_template('requests/new.html', types=types)


@requests_bp.route('/<int:id>')
@login_required
def view(id):
    req = RequestService.get_by_id(id)
    if not req:
        flash('Заявка не найдена', 'danger')
        return redirect(url_for('dashboard.index'))
    return render_template('requests/view.html', request=req)


@requests_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    req = RequestService.get_by_id(id)
    if not req or not req.can_edit(current_user):
        flash('Cannot edit this request', 'danger')
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        req.title = request.form.get('title', req.title)
        req.description = request.form.get('description', req.description)

        req_type = req.request_type
        if req_type.schema and req_type.schema.get('fields'):
            data = {}
            for field in req_type.schema['fields']:
                data[field['name']] = request.form.get(field['name'])
            req.data = data

        from app import db
        db.session.commit()
        flash('Заявка обновлена', 'success')
        return redirect(url_for('requests.view', id=req.id))

    return render_template('requests/edit.html', request=req)


@requests_bp.route('/<int:id>/submit', methods=['POST'])
@login_required
def submit(id):
    req, error = RequestService.submit(current_user, id)
    if error:
        flash(error, 'danger')
    else:
        flash('Заявка отправлена на согласование', 'success')
    return redirect(url_for('requests.view', id=id))


@requests_bp.route('/<int:id>/approve', methods=['POST'])
@login_required
def approve(id):
    comment = request.form.get('comment', '')
    req, error = RequestService.approve(current_user, id, comment)
    if error:
        flash(error, 'danger')
    else:
        flash('Заявка одобрена', 'success')
    return redirect(url_for('requests.view', id=id))


@requests_bp.route('/<int:id>/reject', methods=['POST'])
@login_required
def reject(id):
    comment = request.form.get('comment', '')
    req, error = RequestService.reject(current_user, id, comment)
    if error:
        flash(error, 'danger')
    else:
        flash('Заявка отклонена', 'success')
    return redirect(url_for('requests.view', id=id))


@requests_bp.route('/<int:id>/return', methods=['POST'])
@login_required
def return_to_rework(id):
    comment = request.form.get('comment', '')
    req, error = RequestService.return_to_rework(current_user, id, comment)
    if error:
        flash(error, 'danger')
    else:
        flash('Заявка возвращена на доработку', 'success')
    return redirect(url_for('requests.view', id=id))


@requests_bp.route('/<int:id>/attach', methods=['POST'])
@login_required
def attach(id):
    if 'file' not in request.files:
        flash('No file selected', 'danger')
        return redirect(url_for('requests.view', id=id))

    file = request.files['file']
    if file.filename == '':
        flash('No file selected', 'danger')
        return redirect(url_for('requests.view', id=id))

    if file.content_length and file.content_length > current_app.config['MAX_CONTENT_LENGTH']:
        flash('File too large', 'danger')
        return redirect(url_for('requests.view', id=id))

    ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
    if ext not in current_app.config['ALLOWED_EXTENSIONS']:
        flash('File type not allowed', 'danger')
        return redirect(url_for('requests.view', id=id))

    attachment, error = RequestService.add_attachment(current_user, id, file)
    if error:
        flash(error, 'danger')
    else:
        flash('Файл загружен', 'success')
    return redirect(url_for('requests.view', id=id))


@requests_bp.route('/<int:id>/history')
@login_required
def history(id):
    req = RequestService.get_by_id(id)
    if not req:
        flash('Request not found', 'danger')
        return redirect(url_for('dashboard.index'))
    from app.models.audit_log import AuditLog
    logs = AuditLog.query.filter_by(request_id=id).order_by(AuditLog.created_at.desc()).all()
    return render_template('requests/history.html', request=req, logs=logs)
