import os
import re
import json
import tempfile
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder='static', static_url_path='')

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    """Serve the main single-page application."""
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """
    Accept a log file upload + config, run parsers and analyzers,
    return JSON with findings and raw SIP events for Mermaid rendering.
    """
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    rat = request.form.get('rat', 'ims')
    carrier = request.form.get('carrier', None)
    spec = request.form.get('spec', None)

    # Save uploaded file to a temp location
    suffix = os.path.splitext(file.filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        file.save(tmp.name)
        tmp_path = tmp.name

    try:
        from taloganalyzer.parsers import parse_log
        from taloganalyzer.analyzers import analyze_events

        events = parse_log(tmp_path)
        findings = analyze_events(events, carrier=carrier, rat=rat, spec=spec)

        # Filter SIP events for the sequence diagram
        sip_events = [e for e in events if e.get('type', '').startswith('SIP_')]

        return jsonify({
            'filename': file.filename,
            'total_events': len(events),
            'sip_events': sip_events,
            'findings': findings,
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        os.unlink(tmp_path)


@app.route('/api/analyze-nas', methods=['POST'])
def analyze_nas():
    """
    Accept a NAS/RRC log file upload, extract the signaling timeline,
    return JSON with the ordered NAS/RRC events.
    """
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    suffix = os.path.splitext(file.filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        file.save(tmp.name)
        tmp_path = tmp.name

    try:
        nas_events = []
        with open(tmp_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line_s = line.strip()
                m = re.match(
                    r'^(\d{4}\s+[A-Za-z]{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}\.\d{3})'
                    r'\s+\[.*?\]\s+\S+\s+(NR5G (?:NAS|RRC).*)',
                    line_s,
                )
                if m:
                    ts = m.group(1).strip()
                    msg = m.group(2).strip()

                    # Classify severity
                    level = 'INFO'
                    if 'reject' in msg.lower():
                        level = 'FAIL'
                    elif 'Release' in msg:
                        level = 'WARN'
                    elif 'accept' in msg.lower() or 'Complete' in msg:
                        level = 'OK'

                    nas_events.append({
                        'timestamp': ts,
                        'message': msg,
                        'level': level,
                    })

        return jsonify({
            'filename': file.filename,
            'total_events': len(nas_events),
            'events': nas_events,
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        os.unlink(tmp_path)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    print("Starting TALogAnalyzer Web GUI on http://localhost:5000")
    app.run(debug=True, port=5000)
