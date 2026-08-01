let selectedFiles = [];

document.addEventListener('DOMContentLoaded', async () => {
    checkAuth();
    await loadJobsDropdown();
    setupDropZone();
});

async function loadJobsDropdown() {
    try {
        const res = await fetch(`${API_BASE}/jobs`);
        if (!res.ok) throw new Error("Failed to load target jobs");
        const jobs = await res.json();

        const select = document.getElementById('targetJobSelect');
        if (!jobs.length) {
            select.innerHTML = `<option value="">No jobs available. Please post a job description first!</option>`;
            return;
        }

        // Pre-select job_id from URL query if present
        const urlParams = new URLSearchParams(window.location.search);
        const preselectedJobId = urlParams.get('job_id');

        select.innerHTML = jobs.map(j => `
            <option value="${j.id}" ${preselectedJobId == j.id ? 'selected' : ''}>
                ${j.title} (${j.location || 'Remote'})
            </option>
        `).join('');
    } catch (err) {
        showToast(err.message, 'error');
    }
}

function setupDropZone() {
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.add('dragover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.remove('dragover'), false);
    });

    dropZone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
    });

    fileInput.addEventListener('change', (e) => {
        handleFiles(e.target.files);
    });
}

function handleFiles(files) {
    for (let i = 0; i < files.length; i++) {
        selectedFiles.push(files[i]);
    }
    updateFileList();
}

function updateFileList() {
    const container = document.getElementById('fileListContainer');
    const fileItems = document.getElementById('fileItems');
    const countSpan = document.getElementById('selectedCount');
    const btnUpload = document.getElementById('btnUpload');

    if (!selectedFiles.length) {
        container.classList.add('d-none');
        btnUpload.disabled = true;
        return;
    }

    container.classList.remove('d-none');
    btnUpload.disabled = false;
    countSpan.innerText = selectedFiles.length;

    fileItems.innerHTML = selectedFiles.map((file, idx) => `
        <div class="d-flex justify-content-between align-items-center p-2 bg-dark rounded border border-secondary border-opacity-25 text-white small">
            <div>
                <i class="fa-solid fa-file-pdf text-danger me-2"></i>
                <span class="fw-semibold">${file.name}</span>
                <span class="text-muted ms-2">(${(file.size / 1024).toFixed(1)} KB)</span>
            </div>
            <button type="button" class="btn text-danger btn-sm p-0 border-0" onclick="removeFile(${idx})">
                <i class="fa-solid fa-xmark"></i>
            </button>
        </div>
    `).join('');
}

function removeFile(idx) {
    selectedFiles.splice(idx, 1);
    updateFileList();
}

document.getElementById('btnUpload').addEventListener('click', async () => {
    const jobId = document.getElementById('targetJobSelect').value;
    if (!jobId) {
        showToast("Please select a target Job Description first!", "warning");
        return;
    }

    if (!selectedFiles.length) {
        showToast("Please select at least one resume file!", "warning");
        return;
    }

    const btnUpload = document.getElementById('btnUpload');
    const statusDiv = document.getElementById('uploadStatus');

    btnUpload.disabled = true;
    btnUpload.innerHTML = `<span class="spinner-border spinner-border-sm me-2"></span> Parsing Resumes & Computing AI Vectors...`;
    statusDiv.innerHTML = `<span class="text-info">Step 1/2: Extracting text, candidate details, skills & experience...</span>`;

    const formData = new FormData();
    selectedFiles.forEach(f => formData.append('files', f));

    try {
        // Step 1: Upload & Parse
        const resUpload = await fetch(`${API_BASE}/upload`, {
            method: 'POST',
            body: formData
        });

        if (!resUpload.ok) throw new Error("Resume upload & parsing failed");
        const dataUpload = await resUpload.json();

        statusDiv.innerHTML = `<span class="text-info">Step 2/2: Computing SentenceTransformers embeddings & candidate ranking...</span>`;

        // Step 2: Run AI Screening against selected job
        const resScreen = await fetch(`${API_BASE}/screen/${jobId}`, {
            method: 'POST'
        });

        if (!resScreen.ok) throw new Error("AI Candidate Screening execution failed");
        const dataScreen = await resScreen.json();

        showToast(`Screening complete! Processed ${dataUpload.candidates.length} resumes.`, "success");

        statusDiv.innerHTML = `<span class="text-success fw-bold"><i class="fa-solid fa-check me-1"></i> Screening & Ranking Complete!</span>`;
        btnUpload.innerHTML = `<i class="fa-solid fa-bolt me-2"></i> Start AI Parsing & Candidate Screening`;
        btnUpload.disabled = false;

        // Display results preview
        const resultsCard = document.getElementById('resultsCard');
        const resultsBody = document.getElementById('resultsBody');
        resultsCard.classList.remove('d-none');

        resultsBody.innerHTML = `
            <p class="text-muted small">Target Job: <strong class="text-white">${dataScreen.job_title}</strong></p>
            <div class="list-group">
                ${dataUpload.candidates.map(c => `
                    <div class="list-group-item bg-dark border-secondary text-white d-flex justify-content-between align-items-center">
                        <div>
                            <div class="fw-bold">${c.name}</div>
                            <div class="text-muted small">Experience: ${c.experience_years} Yrs | Skills: ${c.skills.slice(0, 4).join(', ')}</div>
                        </div>
                        <span class="badge bg-success">Parsed & Screened</span>
                    </div>
                `).join('')}
            </div>
        `;

        selectedFiles = [];
        updateFileList();

    } catch (err) {
        showToast(err.message, "error");
        btnUpload.disabled = false;
        btnUpload.innerHTML = `<i class="fa-solid fa-bolt me-2"></i> Start AI Parsing & Candidate Screening`;
        statusDiv.innerHTML = `<span class="text-danger">Error processing resumes.</span>`;
    }
});
