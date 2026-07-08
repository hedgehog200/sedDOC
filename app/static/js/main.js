document.addEventListener('DOMContentLoaded', function() {
    var alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    document.querySelectorAll('[data-toggle-url]').forEach(function(cb) {
        cb.addEventListener('change', function() {
            fetch(this.dataset.toggleUrl, { method: 'POST' })
                .then(function(r) {
                    if (r.ok) window.location.reload();
                });
        });
    });
});
