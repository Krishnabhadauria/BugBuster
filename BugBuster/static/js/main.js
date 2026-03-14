/* ──────────────────────────────────────────────────────────────
   BugBuster – main.js
   Client-side enhancements
   ────────────────────────────────────────────────────────────── */

document.addEventListener('DOMContentLoaded', () => {

    // ─── Confirm before deleting a bug ─────────────────────────
    document.querySelectorAll('.delete-form').forEach(form => {
        form.addEventListener('submit', e => {
            if (!confirm('Are you sure you want to delete this bug? This action cannot be undone.')) {
                e.preventDefault();
            }
        });
    });

    // ─── Auto-dismiss flash alerts after 5 seconds ─────────────
    document.querySelectorAll('.alert-dismissible').forEach(alert => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            bsAlert.close();
        }, 5000);
    });

    // ─── Highlight active nav link ─────────────────────────────
    const currentPath = window.location.pathname;
    document.querySelectorAll('.navbar-nav .nav-link').forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });

});
