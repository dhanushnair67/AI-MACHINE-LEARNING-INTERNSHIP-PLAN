// API Configuration
const API_BASE = window.location.origin.includes('localhost') || window.location.origin.includes('127.0.0.1')
    ? 'http://127.0.0.1:8000/api'
    : `${window.location.origin}/api`;

// Helper: Toast Notifications
function showToast(message, type = 'info') {
    let container = document.getElementById('toastContainer');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toastContainer';
        container.style.position = 'fixed';
        container.style.top = '20px';
        container.style.right = '20px';
        container.style.zIndex = '9999';
        document.body.appendChild(container);
    }

    const bgMap = {
        success: '#10b981',
        error: '#ef4444',
        warning: '#f59e0b',
        info: '#6366f1'
    };

    const toast = document.createElement('div');
    toast.style.background = bgMap[type] || bgMap.info;
    toast.style.color = '#ffffff';
    toast.style.padding = '12px 20px';
    toast.style.borderRadius = '10px';
    toast.style.marginBottom = '10px';
    toast.style.fontWeight = '600';
    toast.style.boxShadow = '0 10px 25px rgba(0,0,0,0.3)';
    toast.style.transition = 'all 0.3s ease';
    toast.innerText = message;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// Helper: Check Auth
function checkAuth() {
    const token = localStorage.getItem('token');
    if (!token && !window.location.pathname.includes('index.html')) {
        window.location.href = 'index.html';
    }
}

function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('username');
    window.location.href = 'index.html';
}

// Global score badge formatter
function getScoreBadgeHtml(score) {
    let scoreClass = 'score-low';
    if (score >= 80) scoreClass = 'score-high';
    else if (score >= 60) scoreClass = 'score-mid';
    
    return `<span class="score-badge ${scoreClass}">${score}%</span>`;
}

// Global status badge formatter
function getStatusBadgeHtml(status) {
    const st = (status || 'Pending').toLowerCase();
    return `<span class="status-pill status-${st}">${status}</span>`;
}
