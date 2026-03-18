# TALogAnalyzer

A web-based tool for analyzing wireless protocol test logs against 3GPP standards to support the Technical Acceptance (TA) process for US carriers (AT&T, T-Mobile, etc.).

## Background

During the carrier TA process, OEMs must submit test reports proving their devices (phones, tablets, CPE) meet 3GPP wireless protocol standards. This tool automates the process of parsing UE logs, comparing them against 3GPP requirements, identifying failures, diagnosing root causes, and generating structured reports — reducing manual review time significantly.

## Target Users

- Wireless protocol engineers at OEMs
- TA test engineers supporting AT&T / T-Mobile certification
- QA teams reviewing 3GPP compliance test results

## Getting Started

### Prerequisites
- Python 3.9+
- Install dependencies: `pip install -r requirements.txt`

### Launch the Web GUI

```bash
cd taloganalyzer
python -m taloganalyzer.app
```

Open **http://localhost:5000** in your browser.

### Usage

1. **Drag & drop** a QCAT-exported `.txt` log (or `.hdf`, `.dlf`) onto the upload zone
2. **Select analysis mode:**
   - **IMS / SIP Flow** — extracts SIP messages, renders Mermaid sequence diagram, validates against TS 24.229
   - **NAS / RRC Signaling** — extracts 5G NAS/RRC events, filters broadcast noise, shows color-coded signaling timeline
   - **LTE RRC** — runs LTE protocol analysis
3. **Select carrier** (AT&T, T-Mobile, or auto-detect)
4. Click **Analyze** — results appear inline with severity-coded findings and interactive diagrams

### CLI (Legacy)

The original CLI is still available:

```bash
# Analyze a single log file
python -m taloganalyzer.main --log path/to/log.txt --rat ims --report html --output report.html

# Batch mode
python -m taloganalyzer.main --batch path/to/logs/ --carrier att --output reports/

# Compare two firmware versions
python -m taloganalyzer.main --compare log_v1.dlf log_v2.dlf --carrier tmobile
```

## Core Features

### 1. Log Ingestion
- Parse UE logs from QXDM `.hdf`/`.dlf`, QCAT-exported `.txt`, plain text, `.pcap`
- Support for multiple logs per test session
- Auto-detect log type and UE chipset format

### 2. SIP / IMS Call Flow Analysis
- Extract SIP messages (REGISTER, INVITE, SUBSCRIBE, NOTIFY, etc.) from QCAT text exports
- Validate call flows against 3GPP TS 24.229 IMS procedures
- Render interactive Mermaid.js sequence diagrams in-browser
- Detect abnormal flows (missing responses, unexpected rejects)

### 3. NAS / RRC Signaling Analysis
- Extract 5G NAS (Registration, Authentication, PDU Session) and RRC (Setup, Reconfiguration, Release) events
- Color-coded severity: ✅ accepts, ⚠️ releases, ❌ rejects
- Filter out broadcast noise (MIB/SIB) to show only signaling
- Timeline view for root-cause diagnosis of call failures

### 4. 3GPP Standards Comparison
- Map log events to corresponding 3GPP specifications (TS 36.331, TS 38.331, TS 24.301, TS 24.501, etc.)
- Flag events or parameters that deviate from the standard
- Cite the exact 3GPP clause/section relevant to each finding

### 5. Failure Detection & Root Cause Analysis
- **Call drops** — RLF, T310/T311 timer expiry, RRC re-establishment failures
- **No data connection** — PDN connectivity failures, EPS bearer setup issues
- **Attach/Registration failures** — NAS rejection causes, TAU/RAU failures
- **VoLTE/VoNR failures** — SIP signaling errors, PCSCF discovery failures, QCI 1 bearer issues
- **Handover failures** — HO preparation/execution failures, ping-pong handovers

### 6. Report Generation
- Generate compliance reports in PDF, DOCX, HTML, or JSON
- Each finding includes: timestamp, log excerpt, issue description, 3GPP citation, pass/fail verdict
- Suitable for direct submission as part of TA test evidence

## Project Structure

```
taloganalyzer/
├── app.py                # Flask web server (GUI entry point)
├── main.py               # CLI entry point (legacy)
├── static/
│   ├── index.html        # Web GUI frontend
│   ├── style.css         # Premium dark-mode theme
│   └── app.js            # Frontend logic (drag-drop, Mermaid, fetch)
├── parsers/              # Log format parsers (QXDM, QCAT text, pcap)
├── analyzers/            # Protocol analysis logic per RAT (LTE, NR, IMS/SIP)
├── specs/                # 3GPP requirement definitions and rules
├── carriers/             # AT&T and T-Mobile TA profile configs
├── reporters/            # PDF, DOCX, HTML report generators
├── db/                   # Local spec reference database
└── tests/                # Unit tests
```

## Roadmap

- [x] QXDM `.hdf` binary log parser (hybrid construct + regex)
- [x] QCAT `.txt` text log parser
- [x] SIP/IMS call flow extraction & visualization
- [x] NAS/RRC signaling timeline extraction
- [x] 5G NR call failure root cause analysis
- [x] Flask web GUI with drag-and-drop upload
- [ ] LTE RRC/NAS failure detection rules
- [ ] AT&T and T-Mobile carrier profile configs
- [ ] PDF/DOCX report generation
- [ ] 3GPP spec reference database (LTE Rel-12, NR Rel-15/16)
- [ ] Batch log processing in GUI
