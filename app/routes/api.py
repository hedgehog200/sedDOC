from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, create_access_token, create_refresh_token, get_jwt_identity
from app import db
from app.models.user import User
from app.models.request import Request
from app.models.request_type import RequestType
from app.models.approval import Approval
from app.models.audit_log import AuditLog
from app.services.auth_service import AuthService
from app.services.request_service import RequestService

api_bp = Blueprint('api', __name__)


@api_bp.route('/auth/register', methods=['POST'])
def api_register():
    data = request.get_json() or {}
    user, error = AuthService.register(
        data.get('email'), data.get('password'),
        data.get('full_name'), data.get('department_id')
    )
    if error:
        return jsonify({'error': error}), 400
    return jsonify({'message': 'User created', 'user': {'id': user.id, 'email': user.email}}), 201


@api_bp.route('/auth/login', methods=['POST'])
def api_login():
    data = request.get_json() or {}
    user, error = AuthService.login(data.get('email'), data.get('password'))
    if error:
        return jsonify({'error': error}), 401
    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))
    return jsonify({
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': {'id': user.id, 'email': user.email, 'full_name': user.full_name},
    })


@api_bp.route('/auth/refresh', methods=['POST'])
@jwt_required(refresh=True)
def api_refresh():
    identity = get_jwt_identity()
    access_token = create_access_token(identity=identity)
    return jsonify({'access_token': access_token})


@api_bp.route('/users/me', methods=['GET'])
@jwt_required()
def api_me():
    identity = get_jwt_identity()
    user = db.session.get(User, int(identity))
    if not user:
        return jsonify({'error': 'User not found'}), 404
    return jsonify({
        'id': user.id, 'email': user.email, 'full_name': user.full_name,
        'department': user.department_name, 'role': user.role_name,
    })


@api_bp.route('/requests', methods=['GET'])
@jwt_required()
def api_get_requests():
    identity = get_jwt_identity()
    user = db.session.get(User, int(identity))
    status = request.args.get('status')
    type_id = request.args.get('type_id')
    search = request.args.get('search')
    requests_list = RequestService.get_user_requests(user, status, type_id, search)
    return jsonify({
        'requests': [{
            'id': r.id, 'title': r.title, 'status': r.status,
            'status_label': r.status_label, 'type': r.type_name,
            'created_at': r.created_at.isoformat() if r.created_at else None,
        } for r in requests_list]
    })


@api_bp.route('/requests', methods=['POST'])
@jwt_required()
def api_create_request():
    identity = get_jwt_identity()
    user = db.session.get(User, int(identity))
    data = request.get_json() or {}
    req, error = RequestService.create(
        user, data.get('type_id'), data.get('title'),
        data.get('description', ''), data.get('data', {}),
        data.get('workflow_id')
    )
    if error:
        return jsonify({'error': error}), 400
    return jsonify({'message': 'Request created', 'id': req.id}), 201


@api_bp.route('/requests/<int:request_id>', methods=['GET'])
@jwt_required()
def api_get_request(request_id):
    req = RequestService.get_by_id(request_id)
    if not req:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({
        'id': req.id, 'title': req.title, 'description': req.description,
        'status': req.status, 'status_label': req.status_label,
        'type': req.type_name, 'author': req.author_name,
        'data': req.data, 'created_at': req.created_at.isoformat() if req.created_at else None,
        'approvals': [{
            'step': a.step_number, 'approver': a.approver.full_name if a.approver else '',
            'status': a.status, 'comment': a.comment,
            'decided_at': a.decided_at.isoformat() if a.decided_at else None,
        } for a in req.approvals],
        'attachments': [{
            'id': a.id, 'filename': a.original_filename, 'size': a.file_size,
        } for a in req.attachments],
    })


@api_bp.route('/requests/<int:request_id>', methods=['PUT'])
@jwt_required()
def api_update_request(request_id):
    identity = get_jwt_identity()
    user = db.session.get(User, int(identity))
    req = RequestService.get_by_id(request_id)
    if not req or not req.can_edit(user):
        return jsonify({'error': 'Cannot edit'}), 403
    data = request.get_json() or {}
    req.title = data.get('title', req.title)
    req.description = data.get('description', req.description)
    if data.get('data'):
        req.data = data['data']

    db.session.commit()
    return jsonify({'message': 'Updated'})


@api_bp.route('/requests/<int:request_id>/submit', methods=['POST'])
@jwt_required()
def api_submit(request_id):
    identity = get_jwt_identity()
    user = db.session.get(User, int(identity))
    req, error = RequestService.submit(user, request_id)
    if error:
        return jsonify({'error': error}), 400
    return jsonify({'message': 'Submitted', 'status': req.status})


@api_bp.route('/requests/<int:request_id>/approve', methods=['POST'])
@jwt_required()
def api_approve(request_id):
    identity = get_jwt_identity()
    user = db.session.get(User, int(identity))
    data = request.get_json() or {}
    req, error = RequestService.approve(user, request_id, data.get('comment', ''))
    if error:
        return jsonify({'error': error}), 400
    return jsonify({'message': 'Approved', 'status': req.status})


@api_bp.route('/requests/<int:request_id>/reject', methods=['POST'])
@jwt_required()
def api_reject(request_id):
    identity = get_jwt_identity()
    user = db.session.get(User, int(identity))
    data = request.get_json() or {}
    req, error = RequestService.reject(user, request_id, data.get('comment', ''))
    if error:
        return jsonify({'error': error}), 400
    return jsonify({'message': 'Rejected', 'status': req.status})


@api_bp.route('/requests/<int:request_id>/return', methods=['POST'])
@jwt_required()
def api_return(request_id):
    identity = get_jwt_identity()
    user = db.session.get(User, int(identity))
    data = request.get_json() or {}
    req, error = RequestService.return_to_rework(user, request_id, data.get('comment', ''))
    if error:
        return jsonify({'error': error}), 400
    return jsonify({'message': 'Returned to rework', 'status': req.status})


@api_bp.route('/requests/<int:request_id>/history', methods=['GET'])
@jwt_required()
def api_history(request_id):
    logs = AuditLog.query.filter_by(request_id=request_id).order_by(AuditLog.created_at.desc()).all()
    return jsonify({
        'history': [{
            'action': l.action, 'user': l.user.full_name if l.user else '',
            'old_value': l.old_value, 'new_value': l.new_value,
            'created_at': l.created_at.isoformat() if l.created_at else None,
        } for l in logs]
    })


from app import db
