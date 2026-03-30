"""
XPLORA 3D — Local Anthropic API Proxy
Run: pip install flask flask-cors requests
Then: python proxy.py
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

# ╔═══════════════════════════════════════════════╗
# ║  PASTE YOUR ANTHROPIC API KEY BELOW           ║
# ╚═══════════════════════════════════════════════╝
API_KEY = 'os.environ.get("ANTHROPIC_API_KEY")'

@app.route('/api/messages', methods=['POST', 'OPTIONS'])
def proxy():
    if request.method == 'OPTIONS':
        return '', 200

    try:
        body = request.json
        msg_count = len(body.get('messages', []))
        sys_len = len(body.get('system', ''))
        print(f"\n[REQ] Messages: {msg_count} | System prompt: {sys_len} chars")

        r = requests.post('https://api.anthropic.com/v1/messages',
            headers={
                'Content-Type': 'application/json',
                'x-api-key': API_KEY,
                'anthropic-version': '2023-06-01',
            },
            json={
                'model': body.get('model', 'claude-sonnet-4-20250514'),
                'max_tokens': body.get('max_tokens', 1024),
                'system': body.get('system', ''),
                'messages': body.get('messages', []),
            },
            timeout=90)

        data = r.json()

        if r.status_code != 200:
            err = data.get('error', {}).get('message', 'Unknown error')
            print(f"[ERR] {r.status_code}: {err}")
        else:
            text = ''.join(b.get('text', '') for b in data.get('content', []))
            print(f"[OK]  {text[:120]}...")

        return jsonify(data), r.status_code

    except Exception as e:
        print(f"[EXCEPTION] {e}")
        return jsonify({'error': {'message': str(e)}}), 500

if __name__ == '__main__':
    if API_KEY == os.environ.get("ANTHROPIC_API_KEY"):
        print("\n⚠  WARNING: Set your API key in proxy.py first!\n")
    print("✦ Xplora 3D Proxy running on http://localhost:3001")
    app.run(port=3001, debug=False)
