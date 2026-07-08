from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models.request import Request
from app.models.approval import Approval
from app.services.request_service import RequestService

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def index():
    my_requests = RequestService.get_user_requests(current_user)
    pending_approvals = RequestService.get_pending_approvals(current_user)

    stats = {
        'total': len(my_requests),
        'draft': sum(1 for r in my_requests if r.status == 'draft'),
        'pending': sum(1 for r in my_requests if r.status == 'pending'),
        'approved': sum(1 for r in my_requests if r.status == 'approved'),
        'rejected': sum(1 for r in my_requests if r.status == 'rejected'),
        'rework': sum(1 for r in my_requests if r.status == 'rework'),
        'pending_approvals': len(pending_approvals),
    }

    recent = sorted(my_requests, key=lambda r: r.updated_at or r.created_at, reverse=True)[:10]

    return render_template('dashboard/index.html', requests=recent, stats=stats,
                           pending_approvals=pending_approvals)


@dashboard_bp.route('/approvals')
@login_required
def approvals():
    pending = RequestService.get_pending_approvals(current_user)
    return render_template('dashboard/approvals.html', requests=pending)
