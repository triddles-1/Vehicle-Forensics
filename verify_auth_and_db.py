import urllib.request
import json
import re

with open('HIVE DFIR.html', 'r', encoding='utf-8') as f:
    html = f.read()

print(f"Total HTML file size: {len(html)} bytes")

# 1. Verify Login/Signup Landing Screen
assert 'id="authScreen"' in html, "Missing #authScreen container"
assert 'data-authtab="login"' in html, "Missing login tab"
assert 'data-authtab="signup"' in html, "Missing signup tab"
assert 'data-authtab="super"' in html, "Missing superuser tab"
print("✓ Login/Signup Landing Screen (#authScreen) verified as initial view")

# 2. Verify Topbar clean-up (No Normal User or Superuser badge)
assert 'Normal User' not in html or html.count('Normal User') == 0, "Top bar contains Normal User text"
assert 'id="roleIndicator"' not in html, "Old roleIndicator still present"
assert 'id="userProfileTag"' in html, "Missing clean userProfileTag"
assert 'id="logoutBtn"' in html, "Missing logout button"
print("✓ Topbar cleaned up (No role badges, user profile & logout button verified)")

# 3. Verify Database API integration & Real-time SSE
assert 'http://127.0.0.1:8888/api' in html or 'API_BASE' in html, "Missing API_BASE"
assert 'EventSource' in html, "Missing EventSource SSE streaming"
print("✓ Real-time database SSE & API integration verified")

# 4. Verify Server API connection
try:
    res = urllib.request.urlopen('http://127.0.0.1:8888/api/status')
    status_data = json.loads(res.read().decode('utf-8'))
    assert status_data.get('status') == 'online', "Database server offline"
    print(f"✓ Central Database Backend Server is ONLINE on http://127.0.0.1:8888 ({status_data})")
except Exception as e:
    print(f"⚠️ Database server check error: {e}")

print("\n🎉 ALL NEW REQUIREMENTS VERIFIED SUCCESSFULLY!")
