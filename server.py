import os
import json
import sqlite3
import hashlib
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading
from urllib.parse import parse_qs, urlparse

PORT = 8888
DB_FILE = os.path.join(os.path.dirname(__file__), 'ctf_database.db')

sse_clients = []
sse_lock = threading.Lock()

def get_db():
    conn = sqlite3.connect(DB_FILE, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS competitions (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                max_users INTEGER DEFAULT 60,
                created TEXT,
                active INTEGER DEFAULT 1
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS teams (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                comp_id TEXT,
                created TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'normal',
                team_id TEXT,
                comp_id TEXT,
                created TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS solves (
                team_id TEXT NOT NULL,
                challenge_id TEXT NOT NULL,
                points INTEGER DEFAULT 0,
                at TEXT,
                PRIMARY KEY (team_id, challenge_id)
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hints (
                team_id TEXT NOT NULL,
                challenge_id TEXT NOT NULL,
                count INTEGER DEFAULT 0,
                PRIMARY KEY (team_id, challenge_id)
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS imports (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                score INTEGER DEFAULT 0,
                solved INTEGER DEFAULT 0,
                created TEXT
            )
        ''')

        cursor.execute("SELECT COUNT(*) FROM competitions")
        if cursor.fetchone()[0] == 0:
            cursor.execute(
                "INSERT INTO competitions (id, name, max_users, created, active) VALUES (?, ?, ?, ?, ?)",
                ('comp-main', 'HIVE Digital Forensics CTF 2026', 60, time.strftime('%Y-%m-%dT%H:%M:%SZ'), 1)
            )

        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'superuser'")
        if cursor.fetchone()[0] == 0:
            pass_hash = hashlib.sha256('admin123'.encode('utf-8')).hexdigest()
            cursor.execute(
                "INSERT INTO users (id, username, password_hash, role, team_id, comp_id, created) VALUES (?, ?, ?, ?, ?, ?, ?)",
                ('usr-superuser', 'admin', pass_hash, 'superuser', 'team-admin', 'comp-main', time.strftime('%Y-%m-%dT%H:%M:%SZ'))
            )

        cursor.execute("SELECT COUNT(*) FROM teams")
        if cursor.fetchone()[0] == 0:
            cursor.execute(
                "INSERT INTO teams (id, name, comp_id, created) VALUES (?, ?, ?, ?)",
                ('team-alpha', 'HIVE Alpha', 'comp-main', time.strftime('%Y-%m-%dT%H:%M:%SZ'))
            )
        conn.commit()

def notify_sse_clients():
    with sse_lock:
        to_remove = []
        msg = f"data: {json.dumps({'type': 'SCORE_UPDATE', 'timestamp': time.time()})}\n\n".encode('utf-8')
        for wfile in sse_clients:
            try:
                wfile.write(msg)
                wfile.flush()
            except Exception:
                to_remove.append(wfile)
        for client in to_remove:
            if client in sse_clients:
                sse_clients.remove(client)

class CTFRequestHandler(BaseHTTPRequestHandler):
    def _send_cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')

    def do_OPTIONS(self):
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == '/api/stream':
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self._send_cors_headers()
            self.end_headers()

            with sse_lock:
                sse_clients.append(self.wfile)
            try:
                while True:
                    time.sleep(15)
                    self.wfile.write(b": keepalive\n\n")
                    self.wfile.flush()
            except Exception:
                pass
            return

        self._send_cors_headers()

        if path == '/api/status':
            with get_db() as conn:
                c = conn.cursor()
                c.execute("SELECT COUNT(*) FROM users WHERE role != 'superuser'")
                user_count = c.fetchone()[0]
                c.execute("SELECT * FROM competitions WHERE active = 1 LIMIT 1")
                comp = dict(c.fetchone() or {})
            self._send_json(200, {
                'status': 'online',
                'active_competition': comp,
                'participant_count': user_count,
                'max_users': 60
            })

        elif path == '/api/scores':
            scores = self._calculate_scores()
            self._send_json(200, {'scores': scores})

        elif path == '/api/competitions':
            with get_db() as conn:
                c = conn.cursor()
                c.execute("SELECT * FROM competitions ORDER BY created DESC")
                comps = [dict(row) for row in c.fetchall()]
            self._send_json(200, {'competitions': comps})

        elif path == '/api/teams':
            with get_db() as conn:
                c = conn.cursor()
                c.execute("SELECT * FROM teams ORDER BY name ASC")
                teams = [dict(row) for row in c.fetchall()]
            self._send_json(200, {'teams': teams})

        else:
            self._send_json(404, {'error': 'Not found'})

    def do_POST(self):
        self._send_cors_headers()
        parsed = urlparse(self.path)
        path = parsed.path

        content_len = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_len).decode('utf-8') if content_len > 0 else '{}'
        
        try:
            payload = json.loads(post_data)
        except Exception:
            payload = {}

        if path == '/api/auth/signup':
            username = payload.get('username', '').strip()
            password = payload.get('password', '').strip()
            team_name = payload.get('team_name', '').strip()

            if not username or not password:
                return self._send_json(400, {'error': 'Username and password are required.'})

            with get_db() as conn:
                c = conn.cursor()
                c.execute("SELECT COUNT(*) FROM users WHERE role != 'superuser'")
                total_users = c.fetchone()[0]
                if total_users >= 60:
                    return self._send_json(400, {'error': 'Competition limit reached. Maximum 60 participants allowed.'})

                c.execute("SELECT id FROM users WHERE username = ?", (username,))
                if c.fetchone():
                    return self._send_json(400, {'error': 'Username already exists. Please login.'})

                c.execute("SELECT id FROM teams WHERE name = ?", (team_name or 'HIVE Alpha',))
                row = c.fetchone()
                if row:
                    team_id = row['id']
                else:
                    team_id = f"team-{int(time.time()*1000)}"
                    c.execute("INSERT INTO teams (id, name, comp_id, created) VALUES (?, ?, ?, ?)",
                              (team_id, team_name or 'HIVE Alpha', 'comp-main', time.strftime('%Y-%m-%dT%H:%M:%SZ')))

                user_id = f"usr-{int(time.time()*1000)}"
                pass_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
                c.execute(
                    "INSERT INTO users (id, username, password_hash, role, team_id, comp_id, created) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (user_id, username, pass_hash, 'normal', team_id, 'comp-main', time.strftime('%Y-%m-%dT%H:%M:%SZ'))
                )
                conn.commit()

            notify_sse_clients()
            self._send_json(200, {
                'message': 'Signup successful',
                'user': {'id': user_id, 'username': username, 'role': 'normal', 'team_id': team_id, 'team_name': team_name or 'HIVE Alpha'}
            })

        elif path == '/api/auth/login':
            username = payload.get('username', '').strip()
            password = payload.get('password', '').strip()

            if not username or not password:
                return self._send_json(400, {'error': 'Username and password are required.'})

            pass_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()

            with get_db() as conn:
                c = conn.cursor()
                c.execute("SELECT * FROM users WHERE username = ? AND password_hash = ?", (username, pass_hash))
                row = c.fetchone()

                if not row:
                    return self._send_json(401, {'error': 'Invalid username or password.'})

                user_data = dict(row)
                del user_data['password_hash']
                
                c.execute("SELECT name FROM teams WHERE id = ?", (user_data.get('team_id'),))
                trow = c.fetchone()
                user_data['team_name'] = trow['name'] if trow else 'HIVE Alpha'

                self._send_json(200, {'message': 'Login successful', 'user': user_data})

        elif path == '/api/solve':
            team_id = payload.get('team_id')
            challenge_id = payload.get('challenge_id')
            points = int(payload.get('points', 0))

            if not team_id or not challenge_id:
                return self._send_json(400, {'error': 'Missing team_id or challenge_id'})

            with get_db() as conn:
                c = conn.cursor()
                c.execute(
                    "INSERT OR REPLACE INTO solves (team_id, challenge_id, points, at) VALUES (?, ?, ?, ?)",
                    (team_id, challenge_id, points, time.strftime('%Y-%m-%dT%H:%M:%SZ'))
                )
                conn.commit()

            notify_sse_clients()
            self._send_json(200, {'message': 'Solve recorded'})

        elif path == '/api/hint':
            team_id = payload.get('team_id')
            challenge_id = payload.get('challenge_id')
            count = int(payload.get('count', 1))

            if not team_id or not challenge_id:
                return self._send_json(400, {'error': 'Missing team_id or challenge_id'})

            with get_db() as conn:
                c = conn.cursor()
                c.execute(
                    "INSERT OR REPLACE INTO hints (team_id, challenge_id, count) VALUES (?, ?, ?)",
                    (team_id, challenge_id, count)
                )
                conn.commit()

            notify_sse_clients()
            self._send_json(200, {'message': 'Hint recorded'})

        elif path == '/api/import':
            role = payload.get('role', 'normal')
            if role != 'superuser':
                return self._send_json(403, {'error': '🔒 Score progress upload restricted to Superusers only.'})

            team_data = payload.get('team', {})
            t_id = team_data.get('id', f"imp-{int(time.time()*1000)}")
            t_name = team_data.get('name', 'Imported Team')

            with get_db() as conn:
                c = conn.cursor()
                c.execute("INSERT OR REPLACE INTO teams (id, name, comp_id, created) VALUES (?, ?, ?, ?)",
                          (t_id, t_name, 'comp-main', time.strftime('%Y-%m-%dT%H:%M:%SZ')))
                
                solves = team_data.get('solved', {})
                for ch_id, sol_val in solves.items():
                    c.execute("INSERT OR REPLACE INTO solves (team_id, challenge_id, points, at) VALUES (?, ?, ?, ?)",
                              (t_id, ch_id, 100, sol_val.get('at', time.strftime('%Y-%m-%dT%H:%M:%SZ'))))
                conn.commit()

            notify_sse_clients()
            self._send_json(200, {'message': 'Import successful'})

        elif path == '/api/competitions/create':
            role = payload.get('role')
            if role != 'superuser':
                return self._send_json(403, {'error': 'Only Superusers can create competitions.'})

            name = payload.get('name', '').strip()
            if not name:
                return self._send_json(400, {'error': 'Competition name required.'})

            comp_id = f"comp-{int(time.time()*1000)}"
            with get_db() as conn:
                c = conn.cursor()
                c.execute("INSERT INTO competitions (id, name, max_users, created, active) VALUES (?, ?, ?, ?, ?)",
                          (comp_id, name, 60, time.strftime('%Y-%m-%dT%H:%M:%SZ'), 1))
                conn.commit()

            notify_sse_clients()
            self._send_json(200, {'message': 'Competition created', 'comp_id': comp_id})

        else:
            self._send_json(404, {'error': 'Not found'})

    def _calculate_scores(self):
        with get_db() as conn:
            c = conn.cursor()
            c.execute("SELECT id, name FROM teams")
            teams = [dict(row) for row in c.fetchall()]

            c.execute("SELECT team_id, challenge_id, points FROM solves")
            solves = c.fetchall()

            c.execute("SELECT team_id, challenge_id, count FROM hints")
            hints = c.fetchall()

            team_solves = {}
            for s in solves:
                tid = s['team_id']
                if tid not in team_solves: team_solves[tid] = {}
                team_solves[tid][s['challenge_id']] = s['points']

            team_hints = {}
            for h in hints:
                tid = h['team_id']
                if tid not in team_hints: team_hints[tid] = {}
                team_hints[tid][h['challenge_id']] = h['count']

            results = []
            for t in teams:
                tid = t['id']
                t_solves = team_solves.get(tid, {})
                t_hints = team_hints.get(tid, {})

                tot_score = 0
                for ch_id, pts in t_solves.items():
                    h_count = t_hints.get(ch_id, 0)
                    tot_score += max(0, pts - (h_count * 25))

                results.append({
                    'id': tid,
                    'name': t['name'],
                    'score': tot_score,
                    'solved': len(t_solves),
                    'source': 'Database Server'
                })

            results.sort(key=lambda x: (-x['score'], -x['solved'], x['name']))
            return results

    def _send_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self._send_cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

def run_server():
    init_db()
    server = HTTPServer(('127.0.0.1', PORT), CTFRequestHandler)
    print(f"[OK] CTF Database Backend Server running on http://127.0.0.1:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass

if __name__ == '__main__':
    run_server()
