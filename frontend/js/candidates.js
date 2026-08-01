let activeCandidateModalId = null;

document.addEventListener('DOMContentLoaded', async () => {
    checkAuth();
    await fetchLeaderboard();

    // Event listeners for live filtering
    document.getElementById('searchInput').addEventListener('input', debounce(fetchLeaderboard, 300));
    document.getElementById('skillInput').addEventListener('input', debounce(fetchLeaderboard, 300));
    document.getElementById('expFilterSelect').addEventListener('change', fetchLeaderboard);
    document.getElementById('statusFilterSelect').addEventListener('change', fetchLeaderboard);

    document.getElementById('btnResetFilters').addEventListener('click', () => {
        document.getElementById('searchInput').value = '';
        document.getElementById('skillInput').value = '';
        document.getElementById('expFilterSelect').value = '';
        document.getElementById('statusFilterSelect').value = 'All';
        fetchLeaderboard();
    });
});

function debounce(func, wait) {
    let timeout;
    return function (...args) {
        clearTimeout(timeout);
        timeout = setTimeout(() => func.apply(this, args), wait);
    };
}

async function fetchLeaderboard() {
    const search = document.getElementById('searchInput').value;
    const skill = document.getElementById('skillInput').value;
    const minExp = document.getElementById('expFilterSelect').value;
    const status = document.getElementById('statusFilterSelect').value;

    let queryParams = new URLSearchParams();
    if (search) queryParams.append('search', search);
    if (skill) queryParams.append('skill', skill);
    if (minExp) queryParams.append('min_exp', minExp);
    if (status) queryParams.append('status', status);

    try {
        const res = await fetch(`${API_BASE}/candidates?${queryParams.toString()}`);
        if (!res.ok) throw new Error("Failed to load candidate leaderboard");

        const candidates = await res.json();
        renderLeaderboard(candidates);
    } catch (err) {
        showToast(err.message, 'error');
    }
}

function renderLeaderboard(candidates) {
    const tbody = document.getElementById('candidateLeaderboardTbody');
    if (!candidates.length) {
        tbody.innerHTML = `<tr><td colspan="7" class="text-center text-muted py-4">No candidates matched the selected criteria.</td></tr>`;
        return;
    }

    tbody.innerHTML = candidates.map((c, idx) => {
        const skillsBadges = (c.skills || []).slice(0, 5).map(s => `<span class="skill-tag">${s.skill_name}</span>`).join('');
        return `
            <tr>
                <td><strong class="text-warning fs-5">#${c.rank || (idx + 1)}</strong></td>
                <td>
                    <div class="fw-bold text-white fs-6">
                        <a href="javascript:void(0)" onclick="openCandidateModal(${c.id})" class="text-white text-decoration-none hover-underline">
                            ${c.name || 'Candidate'}
                        </a>
                    </div>
                    <div class="text-muted small"><i class="fa-solid fa-envelope me-1"></i> ${c.email || 'N/A'} | <i class="fa-solid fa-phone me-1"></i> ${c.phone || 'N/A'}</div>
                    <div class="text-muted small"><i class="fa-solid fa-graduation-cap me-1"></i> ${c.education || 'Bachelor Degree'}</div>
                </td>
                <td><strong>${c.experience_years} Yrs</strong></td>
                <td><div style="max-width: 250px;">${skillsBadges || '<span class="text-muted">General</span>'}</div></td>
                <td>${getScoreBadgeHtml(c.score)}</td>
                <td>
                    <select onchange="updateCandidateStatus(${c.id}, this.value)" class="form-select form-select-sm form-select-custom">
                        <option value="Pending" ${c.status === 'Pending' ? 'selected' : ''}>Pending</option>
                        <option value="Shortlisted" ${c.status === 'Shortlisted' ? 'selected' : ''}>Shortlisted</option>
                        <option value="Interview" ${c.status === 'Interview' ? 'selected' : ''}>Interview</option>
                        <option value="Rejected" ${c.status === 'Rejected' ? 'selected' : ''}>Rejected</option>
                    </select>
                </td>
                <td>
                    <a href="${API_BASE}/reports/${c.id}" target="_blank" class="btn btn-outline-custom btn-sm text-info" title="Download PDF Evaluation Report">
                        <i class="fa-solid fa-file-pdf fs-5"></i>
                    </a>
                </td>
            </tr>
        `;
    }).join('');
}

async function updateCandidateStatus(candId, newStatus) {
    try {
        const res = await fetch(`${API_BASE}/candidates/${candId}/status?status=${newStatus}`, {
            method: 'PATCH'
        });
        if (!res.ok) throw new Error("Failed to update status");

        showToast(`Candidate status updated to ${newStatus}`, "success");
        await fetchLeaderboard();
    } catch (err) {
        showToast(err.message, "error");
    }
}

async function openCandidateModal(candId) {
    activeCandidateModalId = candId;
    const modal = new bootstrap.Modal(document.getElementById('candidateModal'));
    modal.show();

    const body = document.getElementById('modalCandBody');
    const nameHeader = document.getElementById('modalCandName');
    const pdfBtn = document.getElementById('modalDownloadPdf');

    pdfBtn.href = `${API_BASE}/reports/${candId}`;

    try {
        const res = await fetch(`${API_BASE}/candidates/${candId}`);
        if (!res.ok) throw new Error("Failed to fetch candidate details");

        const data = await res.json();
        nameHeader.innerText = data.name || 'Candidate Details';

        const scr = data.screening || {};
        const skillsHtml = (data.skills || []).map(s => `<span class="skill-tag fs-6">${s}</span>`).join(' ');

        body.innerHTML = `
            <div class="row g-3">
                <div class="col-12 col-md-6">
                    <h6 class="text-muted small fw-semibold">CONTACT & PROFILE</h6>
                    <p class="mb-1"><i class="fa-solid fa-envelope text-primary me-2"></i> ${data.email || 'N/A'}</p>
                    <p class="mb-1"><i class="fa-solid fa-phone text-info me-2"></i> ${data.phone || 'N/A'}</p>
                    <p class="mb-1"><i class="fa-solid fa-graduation-cap text-warning me-2"></i> ${data.education || 'N/A'}</p>
                    <p class="mb-1"><i class="fa-solid fa-user-clock text-success me-2"></i> ${data.experience_years} Years Experience</p>
                </div>
                <div class="col-12 col-md-6">
                    <h6 class="text-muted small fw-semibold">AI RANKING OVERVIEW</h6>
                    <div class="d-flex align-items-center gap-3 mb-2">
                        <span class="fs-4 fw-bold text-warning">Global Rank #${data.rank}</span>
                        ${getScoreBadgeHtml(data.score)}
                    </div>
                    <p class="mb-1 text-muted small">Status: ${getStatusBadgeHtml(data.status)}</p>
                </div>
            </div>

            <hr class="border-secondary my-3">

            <div class="mb-3">
                <h6 class="text-muted small fw-semibold mb-2">AI MATCHING RECOMMENDATION</h6>
                <div class="p-3 bg-primary bg-opacity-10 border border-primary border-opacity-25 rounded-3 text-info small">
                    <i class="fa-solid fa-robot me-2"></i> ${scr.recommendation || 'Evaluated for job position fit.'}
                </div>
            </div>

            <div class="mb-3">
                <h6 class="text-muted small fw-semibold mb-2">EXTRACTED TECHNICAL SKILLS</h6>
                <div>${skillsHtml || 'General Skills'}</div>
            </div>

            <div class="mb-3">
                <h6 class="text-muted small fw-semibold mb-2">DETAILED SCORE BREAKDOWN</h6>
                <div class="row g-2 text-center small">
                    <div class="col-4"><div class="p-2 bg-dark rounded">Skills: <strong>${scr.skills_score || 0}/40</strong></div></div>
                    <div class="col-4"><div class="p-2 bg-dark rounded">Experience: <strong>${scr.experience_score || 0}/25</strong></div></div>
                    <div class="col-4"><div class="p-2 bg-dark rounded">Education: <strong>${scr.education_score || 0}/15</strong></div></div>
                </div>
            </div>
        `;
    } catch (err) {
        body.innerHTML = `<div class="text-danger p-3">${err.message}</div>`;
    }
}

async function updateStatusFromModal(newStatus) {
    if (activeCandidateModalId) {
        await updateCandidateStatus(activeCandidateModalId, newStatus);
        const modalEl = document.getElementById('candidateModal');
        const modal = bootstrap.Modal.getInstance(modalEl);
        if (modal) modal.hide();
    }
}
