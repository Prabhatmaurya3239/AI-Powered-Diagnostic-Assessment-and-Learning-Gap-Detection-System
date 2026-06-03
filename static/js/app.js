/* ==========================================================================
   DIAGNOSTIC LEARNING PLATFORM - INTERACTIVE JS
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    initSidebar();
    initSkillGraph();
    initDragAndDropBuilder();
    initAssessmentFlow();
    initCharts();
});

/* ==========================================================================
   THEME MANAGER (Light/Dark Toggle)
   ========================================================================== */
function initTheme() {
    const themeToggle = document.getElementById('theme-toggle');
    if (!themeToggle) return;

    const currentTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', currentTheme);
    updateThemeIcon(currentTheme);

    themeToggle.addEventListener('click', () => {
        const theme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);
        updateThemeIcon(theme);
        
        // Re-init charts to update colors for gridlines if applicable
        initCharts();
    });
}

function updateThemeIcon(theme) {
    const icon = document.querySelector('#theme-toggle i');
    if (!icon) return;
    if (theme === 'dark') {
        icon.className = 'bi bi-sun-fill text-warning';
    } else {
        icon.className = 'bi bi-moon-stars-fill text-primary';
    }
}

/* ==========================================================================
   SIDEBAR TOGGLE
   ========================================================================== */
function initSidebar() {
    const toggleBtn = document.getElementById('sidebar-toggle');
    const sidebar = document.querySelector('.sidebar');
    
    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            sidebar.classList.toggle('show');
        });
        
        document.addEventListener('click', (e) => {
            if (sidebar.classList.contains('show') && !sidebar.contains(e.target) && e.target !== toggleBtn) {
                sidebar.classList.remove('show');
            }
        });
    }
}

/* ==========================================================================
   INTERACTIVE SKILL GRAPH (SVG Node Dragging)
   ========================================================================== */
function initSkillGraph() {
    const graphContainer = document.getElementById('skill-graph');
    const svgLayer = document.getElementById('skill-graph-connections');
    if (!graphContainer || !svgLayer) return;

    // Define initial relationships
    const connections = [
        { from: 'node-tables', to: 'node-mult' },
        { from: 'node-mult', to: 'node-frac' },
        { from: 'node-frac', to: 'node-alg' }
    ];

    const nodes = graphContainer.querySelectorAll('.skill-node');
    let draggedNode = null;
    let offset = { x: 0, y: 0 };

    // Update connection paths
    function updateConnections() {
        svgLayer.innerHTML = '';
        const containerRect = graphContainer.getBoundingClientRect();

        connections.forEach(conn => {
            const fromEl = document.getElementById(conn.from);
            const toEl = document.getElementById(conn.to);
            if (!fromEl || !toEl) return;

            // Get centers relative to container
            const fromLeft = fromEl.offsetLeft + fromEl.offsetWidth / 2;
            const fromTop = fromEl.offsetTop + fromEl.offsetHeight;
            const toLeft = toEl.offsetLeft + toEl.offsetWidth / 2;
            const toTop = toEl.offsetTop;

            // Create Bezier Curve for smooth connector paths
            const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
            const controlY = fromTop + (toTop - fromTop) / 2;
            const d = `M ${fromLeft} ${fromTop} C ${fromLeft} ${controlY}, ${toLeft} ${controlY}, ${toLeft} ${toTop}`;
            
            path.setAttribute('d', d);
            path.setAttribute('class', 'skill-connection');
            svgLayer.appendChild(path);
        });
    }

    nodes.forEach(node => {
        // Drag events
        node.addEventListener('mousedown', (e) => {
            // Stop if click is inside action buttons
            if (e.target.closest('.node-action-btn')) return;
            
            draggedNode = node;
            node.classList.add('selected');
            const rect = node.getBoundingClientRect();
            offset.x = e.clientX - rect.left;
            offset.y = e.clientY - rect.top;
            node.style.zIndex = 100;
        });

        // Modal triggers setup helper
        const editBtn = node.querySelector('.btn-edit-node');
        if (editBtn) {
            editBtn.addEventListener('click', () => {
                const nodeTitle = node.querySelector('.skill-node-title').innerText;
                const nodeLvl = node.querySelector('.badge').innerText;
                
                document.getElementById('edit-skill-id').value = node.id;
                document.getElementById('edit-skill-name').value = nodeTitle;
                document.getElementById('edit-skill-level').value = nodeLvl;
            });
        }
    });

    document.addEventListener('mousemove', (e) => {
        if (!draggedNode) return;
        
        const containerRect = graphContainer.getBoundingClientRect();
        
        // Calculate new position
        let newX = e.clientX - containerRect.left - offset.x;
        let newY = e.clientY - containerRect.top - offset.y;

        // Boundary checks
        newX = Math.max(10, Math.min(newX, containerRect.width - draggedNode.offsetWidth - 10));
        newY = Math.max(10, Math.min(newY, containerRect.height - draggedNode.offsetHeight - 10));

        draggedNode.style.left = `${newX}px`;
        draggedNode.style.top = `${newY}px`;
        
        updateConnections();
    });

    document.addEventListener('mouseup', () => {
        if (draggedNode) {
            draggedNode.classList.remove('selected');
            draggedNode.style.zIndex = 10;
            draggedNode = null;
        }
    });

    // Initial render
    updateConnections();
    window.addEventListener('resize', updateConnections);

    // Node updates simulation
    const saveEditBtn = document.getElementById('save-edit-skill');
    if (saveEditBtn) {
        saveEditBtn.addEventListener('click', () => {
            const nodeId = document.getElementById('edit-skill-id').value;
            const newName = document.getElementById('edit-skill-name').value;
            const newLvl = document.getElementById('edit-skill-level').value;

            const targetNode = document.getElementById(nodeId);
            if (targetNode) {
                targetNode.querySelector('.skill-node-title').innerText = newName;
                const badge = targetNode.querySelector('.badge');
                badge.innerText = newLvl;
                
                // Color levels differently
                badge.className = 'badge rounded-pill ' + 
                    (newLvl === 'Basic' ? 'bg-success-subtle text-success' : 
                    newLvl === 'Intermediate' ? 'bg-primary-subtle text-primary' : 'bg-danger-subtle text-danger');
            }

            // Close Modal
            const editModal = bootstrap.Modal.getInstance(document.getElementById('editSkillModal'));
            if (editModal) editModal.hide();
            updateConnections();
        });
    }

    const addSkillBtn = document.getElementById('save-add-skill');
    if (addSkillBtn) {
        addSkillBtn.addEventListener('click', () => {
            const name = document.getElementById('add-skill-name').value;
            const level = document.getElementById('add-skill-level').value;
            const prereq = document.getElementById('add-skill-prereq').value;
            
            if (!name) return;
            
            // Create dummy node
            const id = 'node-' + Math.random().toString(36).substr(2, 9);
            const newNode = document.createElement('div');
            newNode.id = id;
            newNode.className = 'skill-node';
            newNode.style.left = '200px';
            newNode.style.top = '380px';
            
            const badgeClass = level === 'Basic' ? 'bg-success-subtle text-success' : 
                               level === 'Intermediate' ? 'bg-primary-subtle text-primary' : 'bg-danger-subtle text-danger';

            newNode.innerHTML = `
                <div class="d-flex justify-content-between align-items-center mb-1">
                    <span class="skill-node-header text-muted">Math</span>
                    <span class="badge rounded-pill ${badgeClass}">${level}</span>
                </div>
                <div class="skill-node-title">${name}</div>
                <div class="d-flex justify-content-end mt-2 pt-2 border-top">
                    <button class="btn btn-sm btn-link p-0 me-2 btn-edit-node node-action-btn" data-bs-toggle="modal" data-bs-target="#editSkillModal">
                        <i class="bi bi-pencil"></i>
                    </button>
                    <button class="btn btn-sm btn-link p-0 text-danger node-action-btn" onclick="document.getElementById('${id}').remove();">
                        <i class="bi bi-trash"></i>
                    </button>
                </div>
            `;
            
            graphContainer.appendChild(newNode);
            
            // Add connectivity if prerequisite selected
            if (prereq && document.getElementById(prereq)) {
                connections.push({ from: prereq, to: id });
            }

            // Bind dragging
            newNode.addEventListener('mousedown', (e) => {
                if (e.target.closest('.node-action-btn')) return;
                draggedNode = newNode;
                newNode.classList.add('selected');
                const rect = newNode.getBoundingClientRect();
                offset.x = e.clientX - rect.left;
                offset.y = e.clientY - rect.top;
                newNode.style.zIndex = 100;
            });
            
            // Bind edit values
            newNode.querySelector('.btn-edit-node').addEventListener('click', () => {
                document.getElementById('edit-skill-id').value = id;
                document.getElementById('edit-skill-name').value = name;
                document.getElementById('edit-skill-level').value = level;
            });

            // Reset and close
            document.getElementById('add-skill-name').value = '';
            const addModal = bootstrap.Modal.getInstance(document.getElementById('addSkillModal'));
            if (addModal) addModal.hide();
            
            updateConnections();
        });
    }
}

/* ==========================================================================
   DRAG-AND-DROP QUESTION BUILDER
   ========================================================================== */
function initDragAndDropBuilder() {
    const listContainer = document.getElementById('assessment-builder-list');
    const toolbox = document.getElementById('question-type-toolbox');
    if (!listContainer || !toolbox) return;

    let dragItemType = null;

    // Item templates
    const templates = {
        'MCQ': {
            title: 'Multiple Choice Question',
            html: `
                <div class="d-flex justify-content-between align-items-start mb-2">
                    <span class="badge bg-primary">Multiple Choice (MCQ)</span>
                    <button class="btn btn-sm btn-outline-danger border-0 p-0 remove-builder-item"><i class="bi bi-trash-fill"></i></button>
                </div>
                <div class="mb-3">
                    <label class="form-label font-bold small">Question Text</label>
                    <input type="text" class="form-control" placeholder="What is the product of 7 and 8?">
                </div>
                <div class="row g-2 mb-3">
                    <div class="col-6"><input type="text" class="form-control form-control-sm border-success" placeholder="Option A (Correct)"></div>
                    <div class="col-6"><input type="text" class="form-control form-control-sm" placeholder="Option B"></div>
                    <div class="col-6"><input type="text" class="form-control form-control-sm" placeholder="Option C"></div>
                    <div class="col-6"><input type="text" class="form-control form-control-sm" placeholder="Option D"></div>
                </div>
                <div class="d-flex justify-content-between align-items-center">
                    <select class="form-select form-select-sm w-50"><option>Link to Skill: Multiplication</option><option>Link to Skill: Fractions</option></select>
                    <input type="number" class="form-control form-control-sm w-25 text-end" value="10" placeholder="Points">
                </div>
            `
        },
        'Numerical': {
            title: 'Numerical Input Question',
            html: `
                <div class="d-flex justify-content-between align-items-start mb-2">
                    <span class="badge bg-success">Numerical Answer</span>
                    <button class="btn btn-sm btn-outline-danger border-0 p-0 remove-builder-item"><i class="bi bi-trash-fill"></i></button>
                </div>
                <div class="mb-3">
                    <label class="form-label font-bold small">Question Text</label>
                    <input type="text" class="form-control" placeholder="Calculate: 125 divided by 5.">
                </div>
                <div class="mb-3">
                    <label class="form-label font-bold small">Correct Numeric Answer</label>
                    <input type="number" class="form-control form-control-sm" placeholder="e.g. 25">
                </div>
                <div class="d-flex justify-content-between align-items-center">
                    <select class="form-select form-select-sm w-50"><option>Link to Skill: Division</option><option>Link to Skill: Tables</option></select>
                    <input type="number" class="form-control form-control-sm w-25 text-end" value="15" placeholder="Points">
                </div>
            `
        },
        'ShortAnswer': {
            title: 'Short Answer / Explain Question',
            html: `
                <div class="d-flex justify-content-between align-items-start mb-2">
                    <span class="badge bg-info text-white">Short Answer</span>
                    <button class="btn btn-sm btn-outline-danger border-0 p-0 remove-builder-item"><i class="bi bi-trash-fill"></i></button>
                </div>
                <div class="mb-3">
                    <label class="form-label font-bold small">Question Topic / Prompt</label>
                    <input type="text" class="form-control" placeholder="Describe the physical meaning of fraction multiplication using a rectangle model.">
                </div>
                <div class="d-flex justify-content-between align-items-center">
                    <select class="form-select form-select-sm w-50"><option>Link to Skill: Fractions</option><option>Link to Skill: Algebra</option></select>
                    <input type="number" class="form-control form-control-sm w-25 text-end" value="20" placeholder="Points">
                </div>
            `
        }
    };

    // Toolbox elements dragging
    toolbox.querySelectorAll('.btn-toolbox-item').forEach(btn => {
        btn.addEventListener('dragstart', () => {
            dragItemType = btn.getAttribute('data-type');
            btn.classList.add('dragging');
        });
        btn.addEventListener('dragend', () => {
            btn.classList.remove('dragging');
        });
    });

    listContainer.addEventListener('dragover', (e) => {
        e.preventDefault();
        listContainer.classList.add('bg-light');
    });

    listContainer.addEventListener('dragleave', () => {
        listContainer.classList.remove('bg-light');
    });

    listContainer.addEventListener('drop', (e) => {
        e.preventDefault();
        listContainer.classList.remove('bg-light');
        
        if (!dragItemType || !templates[dragItemType]) return;

        // Append new item to builder
        const newItem = document.createElement('div');
        newItem.className = 'builder-item';
        newItem.innerHTML = templates[dragItemType].html;
        
        // Setup remove action
        newItem.querySelector('.remove-builder-item').addEventListener('click', () => {
            newItem.remove();
        });

        // Hide helper placeholder text
        const placeholder = listContainer.querySelector('.builder-placeholder');
        if (placeholder) placeholder.style.display = 'none';

        listContainer.appendChild(newItem);
        dragItemType = null;
    });
}

/* ==========================================================================
   FULL SCREEN ASSESSMENT ENGINE
   ========================================================================== */
function initAssessmentFlow() {
    const assessmentEl = document.querySelector('.fullscreen-assessment');
    if (!assessmentEl) return;

    let currentQ = 0;
    const questions = assessmentEl.querySelectorAll('.assessment-question-block');
    const totalQ = questions.length;
    const progressFill = document.getElementById('assessment-progress-fill');
    const progressText = document.getElementById('assessment-progress-text');
    const btnPrev = document.getElementById('btn-prev-q');
    const btnNext = document.getElementById('btn-next-q');
    const btnSubmit = document.getElementById('btn-submit-assessment');
    
    // Autosave pulse indicator
    const autosaveEl = document.getElementById('autosave-status');

    function updateQuestionView() {
        questions.forEach((q, idx) => {
            q.style.display = idx === currentQ ? 'block' : 'none';
        });

        // Update progress bar
        const percent = ((currentQ + 1) / totalQ) * 100;
        if (progressFill) progressFill.style.width = `${percent}%`;
        if (progressText) progressText.innerText = `Question ${currentQ + 1} of ${totalQ}`;

        // Next/Prev buttons control
        if (btnPrev) btnPrev.disabled = currentQ === 0;
        
        if (btnNext && btnSubmit) {
            if (currentQ === totalQ - 1) {
                btnNext.style.display = 'none';
                btnSubmit.style.display = 'inline-block';
            } else {
                btnNext.style.display = 'inline-block';
                btnSubmit.style.display = 'none';
            }
        }
    }

    if (btnPrev) {
        btnPrev.addEventListener('click', () => {
            if (currentQ > 0) {
                currentQ--;
                updateQuestionView();
            }
        });
    }

    if (btnNext) {
        btnNext.addEventListener('click', () => {
            if (currentQ < totalQ - 1) {
                currentQ++;
                updateQuestionView();
            }
        });
    }

    // MCQ dynamic option selections
    assessmentEl.querySelectorAll('.mcq-option').forEach(option => {
        option.addEventListener('click', () => {
            const siblings = option.parentElement.querySelectorAll('.mcq-option');
            siblings.forEach(sib => sib.classList.remove('selected'));
            option.classList.add('selected');
            triggerAutosave();
        });
    });

    // Numerical & Short Answer input change binds
    assessmentEl.querySelectorAll('input, textarea').forEach(input => {
        input.addEventListener('input', debounce(triggerAutosave, 1000));
    });

    function triggerAutosave() {
        if (!autosaveEl) return;
        autosaveEl.innerHTML = '<span class="spinner-border spinner-border-sm me-1 text-primary"></span> Saving draft...';
        setTimeout(() => {
            autosaveEl.innerHTML = '<i class="bi bi-cloud-check-fill text-success me-1"></i> Progress Saved';
        }, 800);
    }

    // Simple countdown timer
    const timerText = document.getElementById('timer-countdown');
    if (timerText) {
        let minutes = 39;
        let seconds = 59;
        const interval = setInterval(() => {
            if (seconds === 0) {
                if (minutes === 0) {
                    clearInterval(interval);
                    alert("Time is up! Submitting your answers automatically.");
                    window.location.href = '../results/1/';
                    return;
                }
                minutes--;
                seconds = 59;
            } else {
                seconds--;
            }
            const minStr = minutes < 10 ? '0' + minutes : minutes;
            const secStr = seconds < 10 ? '0' + seconds : seconds;
            timerText.innerText = `${minStr}:${secStr}`;
        }, 1000);
    }

    // Initialize
    updateQuestionView();
}

/* ==========================================================================
   CHARTS LOADER (Chart.js widgets)
   ========================================================================== */
function initCharts() {
    // Shared chart colors matching theme variables
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    const gridColor = isDark ? 'rgba(255, 255, 255, 0.08)' : 'rgba(0, 0, 0, 0.05)';
    const textColor = isDark ? '#94a3b8' : '#475569';

    // 1. Skill Mastery Chart (Radar or Bar)
    const masteryCanvas = document.getElementById('chart-skill-mastery');
    if (masteryCanvas) {
        new Chart(masteryCanvas, {
            type: 'radar',
            data: {
                labels: ['Tables', 'Multiplication', 'Division', 'Fractions', 'Decimals', 'Basic Algebra'],
                datasets: [{
                    label: 'Class Average Mastery (%)',
                    data: [88, 79, 74, 52, 60, 48],
                    backgroundColor: 'rgba(99, 102, 241, 0.2)',
                    borderColor: 'rgb(99, 102, 241)',
                    borderWidth: 2,
                    pointBackgroundColor: 'rgb(99, 102, 241)'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    r: {
                        angleLines: { color: gridColor },
                        grid: { color: gridColor },
                        pointLabels: { color: textColor, font: { family: 'Outfit', size: 12 } },
                        ticks: { backdropColor: 'transparent', color: textColor },
                        suggestedMin: 0,
                        suggestedMax: 100
                    }
                },
                plugins: {
                    legend: { labels: { color: textColor, font: { family: 'Plus Jakarta Sans' } } }
                }
            }
        });
    }

    // 2. Learning Gap Chart (Doughnut)
    const gapCanvas = document.getElementById('chart-learning-gaps');
    if (gapCanvas) {
        new Chart(gapCanvas, {
            type: 'doughnut',
            data: {
                labels: ['Divisors & GCD', 'Fraction Division', 'Equation Inversion', 'Basic Tables', 'Ratios'],
                datasets: [{
                    data: [35, 28, 20, 10, 7],
                    backgroundColor: [
                        '#ef4444', // Rose (High Danger)
                        '#f59e0b', // Amber (Warning)
                        '#6366f1', // Indigo (Info/Brand)
                        '#06b6d4', // Cyan
                        '#10b981'  // Success Emerald
                    ],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: { color: textColor, font: { family: 'Plus Jakarta Sans', size: 11 } }
                    }
                }
            }
        });
    }

    // 3. Student Progress Chart (Line)
    const progressCanvas = document.getElementById('chart-student-progress');
    if (progressCanvas) {
        new Chart(progressCanvas, {
            type: 'line',
            data: {
                labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5', 'Week 6'],
                datasets: [
                    {
                        label: 'Average Score',
                        data: [62, 64, 68, 71, 75, 78],
                        borderColor: '#6366f1',
                        backgroundColor: 'rgba(99, 102, 241, 0.1)',
                        fill: true,
                        tension: 0.4
                    },
                    {
                        label: 'Gaps Solved Rate (%)',
                        data: [25, 40, 48, 55, 70, 82],
                        borderColor: '#10b981',
                        backgroundColor: 'rgba(16, 185, 129, 0.1)',
                        fill: true,
                        tension: 0.4
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: { grid: { color: gridColor }, ticks: { color: textColor } },
                    x: { grid: { color: 'transparent' }, ticks: { color: textColor } }
                },
                plugins: {
                    legend: { labels: { color: textColor } }
                }
            }
        });
    }

    // 4. Performance Trends Chart (Teacher Analytics)
    const trendCanvas = document.getElementById('chart-performance-trends');
    if (trendCanvas) {
        new Chart(trendCanvas, {
            type: 'line',
            data: {
                labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                datasets: [{
                    label: 'Mastery Average Score (%)',
                    data: [58, 62, 65, 70, 72, 79],
                    borderColor: '#8b5cf6',
                    backgroundColor: 'rgba(139, 92, 246, 0.15)',
                    fill: true,
                    tension: 0.35,
                    borderWidth: 3
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: { grid: { color: gridColor }, ticks: { color: textColor } },
                    x: { grid: { color: 'transparent' }, ticks: { color: textColor } }
                },
                plugins: {
                    legend: { display: false }
                }
            }
        });
    }
}

/* ==========================================================================
   UTILITY HELPERS
   ========================================================================== */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}
