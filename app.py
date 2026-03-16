# app.py
import os
import sqlite3
from flask import Flask, g, render_template, request, redirect, url_for, jsonify

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, 'data', 'energy.db')

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
        db = g._database = sqlite3.connect(DATABASE, detect_types=sqlite3.PARSE_DECLTYPES)
        db.row_factory = sqlite3.Row
    return db

def init_db():
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            status INTEGER DEFAULT 0
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            energy REAL,
            FOREIGN KEY(device_id) REFERENCES devices(id)
        )
    ''')
    # insert sample devices if none exist
    c.execute('SELECT COUNT(*) FROM devices')
    if c.fetchone()[0] == 0:
        c.executemany('INSERT INTO devices (name, status) VALUES (?, ?)', [
            ('Living Room Sensor', 1),
            ('Kitchen Sensor', 1),
            ('AC Sensor', 0),
        ])
    conn.commit()
    conn.close()

app = Flask(__name__)

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db:
        db.close()

@app.route('/')
def index():
    db = get_db()
    devices = db.execute('SELECT * FROM devices').fetchall()
    return render_template('index.html', devices=devices)

@app.route('/add_device', methods=['POST'])
def add_device():
    name = request.form.get('name')
    if name:
        db = get_db()
        db.execute('INSERT INTO devices (name, status) VALUES (?, ?)', (name, 0))
        db.commit()
    return redirect(url_for('index'))

@app.route('/toggle_device', methods=['POST'])
def toggle_device():
    device_id = request.form.get('device_id')
    db = get_db()
    row = db.execute('SELECT status FROM devices WHERE id=?', (device_id,)).fetchone()
    if row:
        new_status = 0 if row['status'] else 1
        db.execute('UPDATE devices SET status=? WHERE id=?', (new_status, device_id))
        db.commit()
    return redirect(url_for('index'))

@app.route('/add_reading', methods=['POST'])
def add_reading():
    # accepts form or JSON
    if request.is_json:
        data = request.get_json()
        device_id = data.get('device_id')
        energy = data.get('energy')
    else:
        device_id = request.form.get('device_id')
        energy = request.form.get('energy')
    db = get_db()
    db.execute('INSERT INTO readings (device_id, energy) VALUES (?, ?)', (device_id, energy))
    db.commit()
    return jsonify({'status': 'ok'})

@app.route('/api/devices')
def api_devices():
    db = get_db()
    rows = db.execute('SELECT * FROM devices').fetchall()
    devices = [dict(r) for r in rows]
    return jsonify(devices)

@app.route('/api/readings')
def api_readings():
    device_id = request.args.get('device_id')
    limit = int(request.args.get('limit', 50))
    db = get_db()
    if device_id:
        rows = db.execute('''
            SELECT timestamp, energy FROM readings
            WHERE device_id=?
            ORDER BY timestamp DESC LIMIT ?
        ''', (device_id, limit)).fetchall()
    else:
        rows = db.execute('''
            SELECT timestamp, energy FROM readings
            ORDER BY timestamp DESC LIMIT ?
        ''', (limit,)).fetchall()
    # return in chronological order
    rows = list(reversed([dict(r) for r in rows]))
    return jsonify(rows)

@app.route('/dashboard')
def dashboard():
    db = get_db()
    devices = db.execute('SELECT * FROM devices').fetchall()
    return render_template('dashboard.html', devices=devices)

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'initdb':
        init_db()
        print("Database initialized at", DATABASE)
    else:
        app.run(debug=True)
