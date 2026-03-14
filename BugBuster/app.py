"""
app.py – Flask application for BugBuster.
Routes, session management, Jinja2 templating.
"""

from functools import wraps
from flask import (Flask, render_template, request, redirect,
                   url_for, session, flash)
from werkzeug.security import check_password_hash
import bug_dao

app = Flask(__name__)
app.secret_key = "bugbuster-secret-key-change-in-production"


# ─── Decorators ─────────────────────────────────────────────────

def login_required(f):
    """Redirect to login if user is not authenticated."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


def tester_required(f):
    """Allow access only to Tester role."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'Tester':
            flash("Access denied. Testers only.", "danger")
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated


# ─── Auth Routes ────────────────────────────────────────────────

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        user = bug_dao.get_user_by_email(email)
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['user_id']
            session['user_name'] = user['name']
            session['role'] = user['role']
            flash(f"Welcome back, {user['name']}!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid email or password.", "danger")

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))


# ─── Dashboard ──────────────────────────────────────────────────

@app.route('/dashboard')
@login_required
def dashboard():
    stats = bug_dao.get_bug_stats()
    severity_counts = bug_dao.get_severity_counts()
    status_counts = bug_dao.get_status_counts()
    return render_template('dashboard.html',
                           stats=stats,
                           severity_counts=severity_counts,
                           status_counts=status_counts)


# ─── Bug List ───────────────────────────────────────────────────

@app.route('/bugs')
@login_required
def bug_list():
    status = request.args.get('status')
    severity = request.args.get('severity')
    priority = request.args.get('priority')
    bugs = bug_dao.get_all_bugs(status=status, severity=severity,
                                priority=priority)
    return render_template('bugs.html', bugs=bugs,
                           filter_status=status,
                           filter_severity=severity,
                           filter_priority=priority)


# ─── Add Bug ────────────────────────────────────────────────────

@app.route('/bugs/add', methods=['GET', 'POST'])
@login_required
@tester_required
def add_bug():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        severity = request.form.get('severity')
        priority = request.form.get('priority')
        module = request.form.get('module', '').strip()
        assigned_to = request.form.get('assigned_to')

        if not title:
            flash("Title is required.", "danger")
        else:
            bug_dao.add_bug(title, description, severity, priority,
                            module, session['user_id'],
                            int(assigned_to) if assigned_to else None)
            flash("Bug reported successfully!", "success")
            return redirect(url_for('bug_list'))

    developers = bug_dao.get_all_developers()
    return render_template('add_bug.html', developers=developers)


# ─── Edit Bug ───────────────────────────────────────────────────

@app.route('/bugs/edit/<int:bug_id>', methods=['GET', 'POST'])
@login_required
@tester_required
def edit_bug(bug_id):
    bug = bug_dao.get_bug_by_id(bug_id)
    if not bug:
        flash("Bug not found.", "danger")
        return redirect(url_for('bug_list'))

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        severity = request.form.get('severity')
        priority = request.form.get('priority')
        module = request.form.get('module', '').strip()
        assigned_to = request.form.get('assigned_to')

        if not title:
            flash("Title is required.", "danger")
        else:
            bug_dao.update_bug(bug_id, title, description, severity,
                               priority, module,
                               int(assigned_to) if assigned_to else None)
            flash("Bug updated successfully!", "success")
            return redirect(url_for('bug_detail', bug_id=bug_id))

    developers = bug_dao.get_all_developers()
    return render_template('edit_bug.html', bug=bug, developers=developers)


# ─── Bug Detail ─────────────────────────────────────────────────

@app.route('/bugs/<int:bug_id>')
@login_required
def bug_detail(bug_id):
    bug = bug_dao.get_bug_by_id(bug_id)
    if not bug:
        flash("Bug not found.", "danger")
        return redirect(url_for('bug_list'))

    audit_logs = bug_dao.get_audit_logs_for_bug(bug_id)
    return render_template('bug_detail.html', bug=bug, audit_logs=audit_logs)


# ─── Update Status (Developer) ─────────────────────────────────

@app.route('/bugs/<int:bug_id>/status', methods=['POST'])
@login_required
def update_status(bug_id):
    if session.get('role') != 'Developer':
        flash("Only Developers can update bug status.", "danger")
        return redirect(url_for('bug_detail', bug_id=bug_id))

    bug = bug_dao.get_bug_by_id(bug_id)
    if not bug:
        flash("Bug not found.", "danger")
        return redirect(url_for('bug_list'))

    new_status = request.form.get('status')
    old_status = bug['status']

    if new_status and new_status != old_status:
        bug_dao.update_bug_status(bug_id, new_status)
        bug_dao.add_audit_log(bug_id, old_status, new_status,
                              session['user_id'])
        flash(f"Status changed from {old_status} → {new_status}.", "success")

    return redirect(url_for('bug_detail', bug_id=bug_id))


# ─── Delete Bug ─────────────────────────────────────────────────

@app.route('/bugs/delete/<int:bug_id>', methods=['POST'])
@login_required
@tester_required
def delete_bug(bug_id):
    bug_dao.delete_bug(bug_id)
    flash("Bug deleted.", "info")
    return redirect(url_for('bug_list'))


# ─── Run ────────────────────────────────────────────────────────

if __name__ == '__main__':
    app.run(debug=True, port=5000)
