# TALogAnalyzer

A CLI tool for analyzing wireless protocol test logs against 3GPP standards to support the Technical Acceptance (TA) process for US carriers (AT&T, T-Mobile, etc.).

## Background

During the carrier TA process, OEMs must submit test reports proving their devices (phones, tablets, CPE) meet 3GPP wireless protocol standards. This tool automates the process of parsing UE logs, comparing them against 3GPP requirements, identifying failures, diagnosing root causes, and generating structured reports — reducing manual review time significantly.

## Target Users

- Wireless protocol engineers at OEMs
- TA test engineers supporting AT&T / T-Mobile certification
- QA teams reviewing 3GPP compliance test results

## Core Features

### 1. Log Ingestion
- Upload and parse UE logs from common formats (QXDM `.dlf`, `.hdf`, plain text logcat, `.pcap`, etc.)
- Support for multiple logs per test session
- Auto-detect log type and UE chipset format

### 2. 3GPP Standards Comparison
- Map log events to corresponding 3GPP specifications (e.g., TS 36.331, TS 38.331, TS 24.301, TS 36.521, etc.)
- Flag any events or parameters that deviate from the standard
- Cite the exact 3GPP clause/section relevant to each finding

### 3. Failure Detection & Root Cause Analysis
Automatically detect and diagnose common failure scenarios including:
- **Call drops** — identify RLF (Radio Link Failure), T310/T311 timer expiry, RRC re-establishment failures
- **No data connection** — detect PDN connectivity failures, EPS bearer setup issues, IP address allocation failures
- **SMS/MMS failures** — flag CP/RP layer errors, SMSC unreachable events
- **Attach/Registration failures** — identify NAS rejection causes, TAU/RAU failures
- **Handover failures** — detect HO preparation/execution failures, ping-pong handovers
- **VoLTE/IMS failures** — SIP signaling errors, PCSCF discovery failures, QCI 1 bearer issues

### 4. Log Highlighting
- Mark the specific log lines or message sequences that caused or contributed to each issue
- Color-coded output: critical failures (red), warnings (yellow), informational (blue)
- Timeline view showing event sequence leading up to a failure

### 5. Report Generation
- Generate a structured compliance report in PDF or DOCX format
- Each finding includes: timestamp, log excerpt, issue description, 3GPP citation, pass/fail verdict
- Summary table of all test cases with overall pass/fail status
- Suitable for direct submission as part of TA test evidence

## Suggested Additional Features

### 6. 3GPP Spec Reference Database
- Maintain a local database of key 3GPP requirements (TS/TR numbers, clauses, parameter ranges)
- Supports LTE (Rel-10 through Rel-15) and 5G NR (Rel-15/16/17)
- Carrier-specific requirement overlays (AT&T PTCRB, T-Mobile Device Certification)

### 7. Carrier Profile Support
- Pre-loaded profiles for AT&T and T-Mobile with their specific TA checklist requirements
- Flags carrier-specific deviations beyond base 3GPP (e.g., carrier-specific timer values, band requirements)

### 8. Batch Processing
- Analyze multiple log files across multiple test cases in one run
- Aggregate results into a single master compliance report

### 9. Delta Comparison
- Compare logs between two firmware versions to identify regressions
- Useful for tracking whether a fix in a new build resolves a previously flagged issue

### 10. Interactive Mode
- Step through flagged events one by one with explanations
- Allow engineers to annotate findings before report generation

## Usage

```bash
# Analyze a single log file
python main.py --log path/to/ue_log.dlf --carrier att --rat lte

# Analyze against a specific 3GPP spec
python main.py --log path/to/ue_log.dlf --spec TS_36.331 --carrier tmobile

# Batch mode: analyze all logs in a folder
python main.py --batch path/to/logs/ --carrier att --output reports/

# Generate a compliance report
python main.py --log path/to/ue_log.dlf --carrier att --report pdf --output ta_report.pdf

# Compare two firmware versions
python main.py --compare log_v1.dlf log_v2.dlf --carrier tmobile
```

## Arguments

| Argument | Description |
|---|---|
| `--log` | Path to UE log file |
| `--batch` | Path to folder containing multiple log files |
| `--carrier` | Target carrier profile: `att`, `tmobile` |
| `--rat` | Radio access technology: `lte`, `nr`, `nsa` |
| `--spec` | Specific 3GPP spec to validate against (e.g., `TS_36.331`) |
| `--report` | Output report format: `pdf`, `docx`, `html`, `json` |
| `--output` | Output file or folder path |
| `--compare` | Two log files to diff against each other |
| `--verbose` | Show full log parsing details |

## Output Example

```
[FAIL] RRC Connection Re-establishment Failure
  Timestamp : 2024-03-01 10:42:31.882
  Log Line  : T310 timer expired, no suitable cell found
  Root Cause: UE initiated RLF recovery but T311 expired before re-establishing
  3GPP Ref  : TS 36.331 Section 5.3.11.3 - Actions following radio link failure
  Carrier   : AT&T TA Checklist Item 4.2.1

[WARN] Handover Ping-Pong Detected
  Timestamp : 2024-03-01 10:43:05.114
  Log Lines : HO to Cell B → HO back to Cell A within 2.1s
  Root Cause: A3 event offset may be misconfigured or RSRP threshold too aggressive
  3GPP Ref  : TS 36.331 Section 5.5.4.4 - Event A3
```

## Project Structure

```
taloganalyzer/
├── main.py               # CLI entry point
├── parsers/              # Log format parsers (QXDM, pcap, text)
├── analyzers/            # Protocol analysis logic per RAT (LTE, NR)
├── specs/                # 3GPP requirement definitions and rules
├── carriers/             # AT&T and T-Mobile TA profile configs
├── reporters/            # PDF, DOCX, HTML report generators
├── db/                   # Local spec reference database
└── tests/                # Unit tests with sample log snippets
```

## Requirements

- Python 3.9+
- See `requirements.txt` for dependencies

## Roadmap

- [ ] QXDM `.dlf` and `.hdf` binary log parser
- [ ] Logcat plain `.txt` log parser
- [ ] LTE RRC/NAS failure detection
- [ ] 5G NR (SA and NSA) support
- [ ] AT&T and T-Mobile carrier profiles
- [ ] PDF/DOCX report generation
- [ ] 3GPP spec reference database (LTE Rel-12, NR Rel-15/16)
- [ ] Web UI for non-CLI users
