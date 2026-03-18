// ============================================================
// TALogAnalyzer — Frontend Logic
// ============================================================

document.addEventListener('DOMContentLoaded', () => {
    // Initialize Mermaid with dark theme
    mermaid.initialize({
        startOnLoad: false,
        theme: 'dark',
        themeVariables: {
            primaryColor: '#1f6feb',
            primaryTextColor: '#e6edf3',
            primaryBorderColor: '#388bfd',
            lineColor: '#8b949e',
            secondaryColor: '#161b22',
            tertiaryColor: '#0d1117',
        },
    });

    // DOM Elements
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const browseBtn = document.getElementById('browse-btn');
    const fileInfo = document.getElementById('file-info');
    const fileNameDisplay = document.getElementById('file-name-display');
    const clearFileBtn = document.getElementById('clear-file');
    const analyzeBtn = document.getElementById('analyze-btn');
    const ratSelect = document.getElementById('rat-select');
    const carrierSelect = document.getElementById('carrier-select');
    const resultsSection = document.getElementById('results-section');
    const findingsList = document.getElementById('findings-list');
    const diagramPanel = document.getElementById('diagram-panel');
    const diagramContainer = document.getElementById('diagram-container');
    const nasTimeline = document.getElementById('nas-timeline');
    const timelineContainer = document.getElementById('timeline-container');
    const eventCountBadge = document.getElementById('event-count-badge');

    let selectedFile = null;

    // ---- File Handling ----
    browseBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        fileInput.click();
    });

    dropZone.addEventListener('click', () => fileInput.click());

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length) {
            setFile(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', () => {
        if (fileInput.files.length) {
            setFile(fileInput.files[0]);
        }
    });

    clearFileBtn.addEventListener('click', () => {
        selectedFile = null;
        fileInput.value = '';
        fileInfo.style.display = 'none';
        dropZone.style.display = 'block';
        analyzeBtn.disabled = true;
    });

    function setFile(file) {
        selectedFile = file;
        fileNameDisplay.textContent = `📄 ${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
        fileInfo.style.display = 'flex';
        dropZone.style.display = 'none';
        analyzeBtn.disabled = false;
    }

    // ---- Analyze ----
    analyzeBtn.addEventListener('click', async () => {
        if (!selectedFile) return;

        const mode = ratSelect.value;
        const btnText = analyzeBtn.querySelector('.btn-text');
        const btnSpinner = analyzeBtn.querySelector('.btn-spinner');

        // Show loading
        btnText.textContent = 'Analyzing...';
        btnSpinner.style.display = 'inline-block';
        analyzeBtn.disabled = true;

        const formData = new FormData();
        formData.append('file', selectedFile);
        formData.append('carrier', carrierSelect.value);

        try {
            if (mode === 'nas') {
                // NAS / RRC analysis
                formData.append('rat', 'nas');
                const res = await fetch('/api/analyze-nas', { method: 'POST', body: formData });
                const data = await res.json();
                if (data.error) throw new Error(data.error);
                renderNasResults(data);
            } else {
                // SIP / LTE analysis
                formData.append('rat', mode);
                const res = await fetch('/api/analyze', { method: 'POST', body: formData });
                const data = await res.json();
                if (data.error) throw new Error(data.error);
                renderSipResults(data);
            }
        } catch (err) {
            findingsList.innerHTML = `<div class="finding-item level-FAIL">
                <span class="finding-level FAIL">ERROR</span>
                <div class="finding-body">
                    <div class="finding-title">Analysis Failed</div>
                    <div class="finding-desc">${err.message}</div>
                </div>
            </div>`;
            resultsSection.style.display = 'block';
            diagramPanel.style.display = 'none';
            nasTimeline.style.display = 'none';
        } finally {
            btnText.textContent = 'Analyze';
            btnSpinner.style.display = 'none';
            analyzeBtn.disabled = false;
        }
    });

    // ---- Render SIP Results ----
    function renderSipResults(data) {
        resultsSection.style.display = 'block';
        nasTimeline.style.display = 'none';
        eventCountBadge.textContent = `${data.total_events} events parsed`;

        // Findings
        findingsList.innerHTML = data.findings.map(f => `
            <div class="finding-item level-${f.level}">
                <span class="finding-level ${f.level}">${f.level}</span>
                <div class="finding-body">
                    <div class="finding-title">${f.title}</div>
                    <div class="finding-desc">${f.description}</div>
                    <div class="finding-ref">Ref: ${f.ref}</div>
                </div>
            </div>
        `).join('');

        // Mermaid Diagram
        if (data.sip_events && data.sip_events.length > 0) {
            let mermaidCode = 'sequenceDiagram\n';
            mermaidCode += '  participant UE\n';
            mermaidCode += '  participant NW as Network\n';

            data.sip_events.forEach(e => {
                const dir = e.direction === 'UE_TO_NW' ? 'UE->>NW:' : 'NW->>UE:';
                const label = e.type.replace('SIP_', '');
                // Extract time portion only
                const ts = e.timestamp ? e.timestamp.slice(-12).trim() : '';
                mermaidCode += `  ${dir} ${label} (${ts})\n`;
            });

            diagramContainer.innerHTML = `<pre class="mermaid">${mermaidCode}</pre>`;
            diagramPanel.style.display = 'block';
            mermaid.run({ nodes: diagramContainer.querySelectorAll('.mermaid') });
        } else {
            diagramPanel.style.display = 'none';
        }
    }

    // ---- Render NAS Results ----
    function renderNasResults(data) {
        resultsSection.style.display = 'block';
        diagramPanel.style.display = 'none';
        eventCountBadge.textContent = `${data.total_events} NAS/RRC events`;

        // Summary findings
        const rejects = data.events.filter(e => e.level === 'FAIL').length;
        const releases = data.events.filter(e => e.level === 'WARN').length;
        const accepts = data.events.filter(e => e.level === 'OK').length;

        findingsList.innerHTML = `
            <div class="finding-item level-INFO">
                <span class="finding-level INFO">SUMMARY</span>
                <div class="finding-body">
                    <div class="finding-title">NAS/RRC Signaling Summary</div>
                    <div class="finding-desc">
                        ${data.total_events} total events &bull;
                        <span style="color:var(--success)">${accepts} accepted/completed</span> &bull;
                        <span style="color:var(--warning)">${releases} RRC releases</span> &bull;
                        <span style="color:var(--danger)">${rejects} rejects/failures</span>
                    </div>
                </div>
            </div>
        `;

        // Timeline
        // Filter out broadcast noise (MIB/SIB) to show only signaling
        const signaling = data.events.filter(e =>
            !e.message.includes('BCCH_BCH') &&
            !e.message.includes('BCCH_DL_SCH') &&
            !e.message.includes('SystemInformation')
        );

        timelineContainer.innerHTML = signaling.map(e => `
            <div class="timeline-item level-${e.level}">
                <span class="timeline-ts">${e.timestamp.slice(-12).trim()}</span>
                <span class="timeline-msg">${e.message}</span>
            </div>
        `).join('');

        nasTimeline.style.display = 'block';
    }
});
