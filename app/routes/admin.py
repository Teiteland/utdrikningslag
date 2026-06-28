from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app.models import User
from app import db

admin = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


@admin.route('/admin')
@login_required
@admin_required
def dashboard():
    pending = User.query.filter_by(approved=False, is_admin=False).all()
    approved = User.query.filter_by(approved=True).all()
    return render_template('admin.html', pending_users=pending, approved_users=approved)


@admin.route('/admin/approve/<int:user_id>')
@login_required
@admin_required
def approve_user(user_id):
    user = User.query.get_or_404(user_id)
    user.approved = True
    db.session.commit()
    flash(f'Bruker "{user.username}" er godkjent.', 'success')
    return redirect(url_for('admin.dashboard'))


@admin.route('/admin/reject/<int:user_id>')
@login_required
@admin_required
def reject_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash(f'Bruker "{user.username}" er avvist og slettet.', 'info')
    return redirect(url_for('admin.dashboard'))
