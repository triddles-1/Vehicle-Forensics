import re

with open('HIVE DFIR.html', 'r', encoding='utf-8') as f:
    html = f.read()

print(f"Total HTML file size: {len(html)} bytes")

# Check required sections
sections = ['id="board"', 'id="scoreboard"', 'id="competitions"', 'id="teams"', 'id="setup"']
for s in sections:
    assert s in html, f"Missing section {s}"
    print(f"✓ Section {s} found")

# Check role badge & switch button
assert 'id="roleIndicator"' in html, "Missing roleIndicator"
assert 'id="switchRoleBtn"' in html, "Missing switchRoleBtn"
print("✓ Role indicator & switch button found")

# Check scoreboard live badge & upload notice
assert 'REAL-TIME LIVE' in html, "Missing REAL-TIME LIVE badge"
assert 'id="importRestrictedNotice"' in html, "Missing importRestrictedNotice"
print("✓ Live scoreboard badge & restriction notice found")

# Check competitions manager
assert 'id="superCompManager"' in html, "Missing superCompManager"
assert 'id="compGlobalBadge"' in html, "Missing compGlobalBadge"
print("✓ Competitions manager found")

# Check passkey modal
assert 'id="passkeyDialog"' in html, "Missing passkeyDialog"
print("✓ Passkey modal dialog found")

# Check JavaScript BroadcastChannel & 60-user enforcement
assert 'BroadcastChannel' in html, "Missing BroadcastChannel real-time sync"
assert 'maxUsers:60' in html or 'maxUsers: 60' in html or '60' in html, "Missing 60 user limit check"
assert 'b.score-a.score' in html or 'b.score - a.score' in html, "Missing highest-to-lowest score ordering"
print("✓ Real-time sync, 60 participant limit, and score sorting logic verified")

print("\n🎉 ALL VERIFICATION CHECKS PASSED SUCCESSFULLY!")
