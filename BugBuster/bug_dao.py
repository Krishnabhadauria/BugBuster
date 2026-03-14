"""
bug_dao.py – Data-Access Object layer for BugBuster.
All SQL queries live here; the rest of the app calls these functions.
"""

from db import get_connection


# ─── User Queries ───────────────────────────────────────────────

def get_user_by_email(email):
    """Fetch a single user row by email address."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM users WHERE email = %s", (email,))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return user


def get_user_by_id(user_id):
    """Fetch a single user row by user_id."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return user


def get_all_developers():
    """Return all users whose role is 'Developer'."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT user_id, name FROM users WHERE role = 'Developer'")
    devs = cur.fetchall()
    cur.close()
    conn.close()
    return devs


# ─── Bug Queries ────────────────────────────────────────────────

def get_all_bugs(status=None, severity=None, priority=None):
    """
    Return all bugs, optionally filtered by status, severity, and/or priority.
    Joins with users to get reporter and assignee names.
    """
    conn = get_connection()
    cur = conn.cursor(dictionary=True)

    query = """
        SELECT b.*,
               r.name AS reporter_name,
               a.name AS assignee_name
        FROM   bugs b
        JOIN   users r ON b.reported_by = r.user_id
        LEFT JOIN users a ON b.assigned_to = a.user_id
        WHERE  1=1
    """
    params = []

    if status:
        query += " AND b.status = %s"
        params.append(status)
    if severity:
        query += " AND b.severity = %s"
        params.append(severity)
    if priority:
        query += " AND b.priority = %s"
        params.append(priority)

    query += " ORDER BY b.created_at DESC"

    cur.execute(query, params)
    bugs = cur.fetchall()
    cur.close()
    conn.close()
    return bugs


def get_bug_by_id(bug_id):
    """Fetch a single bug with reporter & assignee names."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT b.*,
               r.name AS reporter_name,
               a.name AS assignee_name
        FROM   bugs b
        JOIN   users r ON b.reported_by = r.user_id
        LEFT JOIN users a ON b.assigned_to = a.user_id
        WHERE  b.bug_id = %s
    """, (bug_id,))
    bug = cur.fetchone()
    cur.close()
    conn.close()
    return bug


def add_bug(title, description, severity, priority, module, reported_by, assigned_to):
    """Insert a new bug and return the new bug_id."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO bugs (title, description, severity, priority, module,
                          reported_by, assigned_to)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (title, description, severity, priority, module,
          reported_by, assigned_to or None))
    conn.commit()
    bug_id = cur.lastrowid
    cur.close()
    conn.close()
    return bug_id


def update_bug(bug_id, title, description, severity, priority, module, assigned_to):
    """Update an existing bug's editable fields."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE bugs
        SET    title = %s, description = %s, severity = %s,
               priority = %s, module = %s, assigned_to = %s
        WHERE  bug_id = %s
    """, (title, description, severity, priority, module,
          assigned_to or None, bug_id))
    conn.commit()
    cur.close()
    conn.close()


def update_bug_status(bug_id, new_status):
    """Update only the status column of a bug."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE bugs SET status = %s WHERE bug_id = %s",
                (new_status, bug_id))
    conn.commit()
    cur.close()
    conn.close()


def delete_bug(bug_id):
    """Delete a bug and its related audit logs."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM audit_log WHERE bug_id = %s", (bug_id,))
    cur.execute("DELETE FROM bugs WHERE bug_id = %s", (bug_id,))
    conn.commit()
    cur.close()
    conn.close()


# ─── Dashboard / Stats ─────────────────────────────────────────

def get_bug_stats():
    """Return counts: total, new, open, fixed, closed."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT
            COUNT(*)                                    AS total,
            SUM(status = 'New')                         AS new_count,
            SUM(status = 'Open')                        AS open_count,
            SUM(status = 'Fixed')                       AS fixed_count,
            SUM(status = 'Closed')                      AS closed_count
        FROM bugs
    """)
    stats = cur.fetchone()
    cur.close()
    conn.close()
    return stats


def get_severity_counts():
    """Return bug counts grouped by severity."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT severity, COUNT(*) AS cnt
        FROM bugs GROUP BY severity
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return {r['severity']: r['cnt'] for r in rows}


def get_status_counts():
    """Return bug counts grouped by status."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT status, COUNT(*) AS cnt
        FROM bugs GROUP BY status
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return {r['status']: r['cnt'] for r in rows}


# ─── Audit Log ──────────────────────────────────────────────────

def add_audit_log(bug_id, old_status, new_status, changed_by):
    """Record a status change in the audit_log table."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO audit_log (bug_id, old_status, new_status, changed_by)
        VALUES (%s, %s, %s, %s)
    """, (bug_id, old_status, new_status, changed_by))
    conn.commit()
    cur.close()
    conn.close()


def get_audit_logs_for_bug(bug_id):
    """Return all audit_log entries for a given bug, newest first."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT al.*, u.name AS changed_by_name
        FROM   audit_log al
        JOIN   users u ON al.changed_by = u.user_id
        WHERE  al.bug_id = %s
        ORDER  BY al.changed_at DESC
    """, (bug_id,))
    logs = cur.fetchall()
    cur.close()
    conn.close()
    return logs
