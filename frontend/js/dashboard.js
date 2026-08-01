document.addEventListener('DOMContentLoaded', async () => {
    checkAuth();
    await loadDashboardData();
});

let skillsChartInstance = null;
let expChartInstance = null;

async function loadDashboardData() {
    try {
        const res = await fetch(`${API_BASE}/candidates`);
        if (!res.ok) throw new Error("Failed to load candidate metrics");

        const candidates = await res.json();

        // 1. Metric Counters
        const total = candidates.length;
        document.getElementById('totalCandidates').innerText = total;

        // Today's uploads (filter created_at for today)
        const todayStr = new Date().toISOString().split('T')[0];
        const todayCount = candidates.filter(c => c.created_at && c.created_at.startsWith(todayStr)).length;
        document.getElementById('todayUploads').innerText = todayCount || total;

        // Scores calculation
        const scores = candidates.map(c => c.score || 0);
        const topScore = scores.length ? Math.max(...scores) : 0;
        const avgScore = scores.length ? (scores.reduce((a, b) => a + b, 0) / scores.length).toFixed(1) : 0;

        document.getElementById('topScore').innerText = `${topScore}%`;
        document.getElementById('avgScore').innerText = `${avgScore}%`;

        // 2. Aggregate Skills Distribution
        const skillCounts = {};
        candidates.forEach(c => {
            (c.skills || []).forEach(sk => {
                const name = sk.skill_name;
                skillCounts[name] = (skillCounts[name] || 0) + 1;
            });
        });

        // Top 8 Skills
        const sortedSkills = Object.entries(skillCounts).sort((a, b) => b[1] - a[1]).slice(0, 8);
        const skillLabels = sortedSkills.map(s => s[0]);
        const skillData = sortedSkills.map(s => s[1]);

        renderSkillsChart(skillLabels, skillData);

        // 3. Experience Levels Distribution
        let expBands = { "0-1 Yrs": 0, "1-3 Yrs": 0, "3-5 Yrs": 0, "5+ Yrs": 0 };
        candidates.forEach(c => {
            const exp = c.experience_years || 0;
            if (exp < 1) expBands["0-1 Yrs"]++;
            else if (exp < 3) expBands["1-3 Yrs"]++;
            else if (exp < 5) expBands["3-5 Yrs"]++;
            else expBands["5+ Yrs"]++;
        });

        renderExperienceChart(Object.keys(expBands), Object.values(expBands));

        // 4. Render Top Candidates Table
        renderTopCandidatesTable(candidates.slice(0, 5));

    } catch (err) {
        showToast(err.message, 'error');
    }
}

function renderSkillsChart(labels, data) {
    const ctx = document.getElementById('skillsChart').getContext('2d');
    if (skillsChartInstance) skillsChartInstance.destroy();

    skillsChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels.length ? labels : ['Python', 'SQL', 'FastAPI', 'React', 'Docker'],
            datasets: [{
                label: 'Candidate Count',
                data: data.length ? data : [4, 3, 2, 2, 1],
                backgroundColor: 'rgba(99, 102, 241, 0.75)',
                borderColor: '#6366f1',
                borderWidth: 1,
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: { ticks: { color: '#94a3b8' }, grid: { display: false } },
                y: { ticks: { color: '#94a3b8', stepSize: 1 }, grid: { color: 'rgba(255,255,255,0.05)' } }
            }
        }
    });
}

function renderExperienceChart(labels, data) {
    const ctx = document.getElementById('expChart').getContext('2d');
    if (expChartInstance) expChartInstance.destroy();

    expChartInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: ['#06b6d4', '#6366f1', '#10b981', '#f59e0b'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'right', labels: { color: '#f8fafc', font: { family: 'Inter' } } }
            }
        }
    });
}

function renderTopCandidatesTable(topCandidates) {
    const tbody = document.getElementById('topCandidatesTbody');
    if (!topCandidates.length) {
        tbody.innerHTML = `<tr><td colspan="7" class="text-center text-muted py-4">No candidates evaluated yet. Upload resumes to see rankings!</td></tr>`;
        return;
    }

    tbody.innerHTML = topCandidates.map((c, idx) => {
        const topSkills = (c.skills || []).slice(0, 3).map(s => `<span class="skill-tag">${s.skill_name}</span>`).join('');
        return `
            <tr>
                <td><strong class="text-warning">#${c.rank || (idx + 1)}</strong></td>
                <td>
                    <a href="candidate_detail.html?id=${c.id}" class="text-white text-decoration-none fw-semibold">
                        ${c.name || 'Candidate'}
                    </a>
                    <div class="text-muted small">${c.email || ''}</div>
                </td>
                <td>${c.experience_years} Yrs</td>
                <td>${c.education || 'N/A'}</td>
                <td>${topSkills || '<span class="text-muted">General</span>'}</td>
                <td>${getScoreBadgeHtml(c.score)}</td>
                <td>${getStatusBadgeHtml(c.status)}</td>
            </tr>
        `;
    }).join('');
}
