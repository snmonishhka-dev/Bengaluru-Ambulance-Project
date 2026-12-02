import os, sqlite3, math, time
from functools import wraps
from flask import Flask, render_template, request, session, redirect, url_for, jsonify, abort

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'classroom-demo-only-change-me')
DB = os.path.join(os.path.dirname(__file__), 'ambulance.db')
# Small classroom dataset: approximate coordinates, not a live hospital directory.
HOSPITALS = [
    # Whitefield, Kundalahalli, Marathahalli and nearby areas
    ("Manipal Hospital, Whitefield - 560066", 12.988097, 77.728646),
    ("Vydehi Hospital, Whitefield - 560066", 12.975700, 77.729100),
    ("Sri Sathya Sai Institute of Higher Medical Sciences, Whitefield", 12.980846, 77.730299),
    ("Manipal Hospital, Varthur Road - 560066", 12.958214, 77.745392),
    ("Brookefield Hospital, Kundalahalli - 560037", 12.971500, 77.715300),
    ("Narayana Multispeciality Hospital, Whitefield", 12.994799, 77.701702),
    ("Svastha Hospital, Whitefield - 560066", 12.966142, 77.749261),
    ("Dr. R. Munisingh Hospital, Whitefield", 12.976935, 77.751242),
    ("Amrik Hospital, Kadugodi", 12.983010, 77.748263),
    ("Siddhanth Hospital, Thubarahalli", 12.956270, 77.730584),
    ("Whitefield Orthopaedic Hospital, Whitefield", 12.965865, 77.749372),
    ("Pushpa Nursing Home, Whitefield", 12.968884, 77.749504),
    ("Apollo Cradle Hospital, Brookefield - 560037", 12.969800, 77.715100),
    ("Jeevika Hospital, Marathahalli - 560037", 12.977200, 77.696500),
    ("Sakra World Hospital, Devarabeesanahalli", 12.932700, 77.685500),
    ("Varthur Government Hospital, Varthur", 12.937775, 77.746538),
    ("Hope Hospital, KR Puram", 13.007300, 77.696800),
    ("Deepa Hospital, KR Puram", 13.012400, 77.695900),
    ("Sri Ram Hospital, KR Puram", 13.011700, 77.693800),
    ("MediHope Super Speciality Hospital, Kaggadasapura", 12.973878, 77.675167),
    ("Chinmaya Mission Hospital, Indiranagar", 12.978500, 77.638800),
    ("Manipal Hospital, Old Airport Road", 12.959800, 77.648300),
    ("Command Hospital, Agram", 12.963209, 77.628580),

    # Sarjapur, Bellandur and HSR Layout
    ("Manipal Hospital, Sarjapur Road", 12.919970, 77.665256),
    ("Doctor Levine Memorial Hospital, Sarjapur Road", 12.918786, 77.670627),
    ("Narayana Multispeciality Hospital, HSR Layout", 12.908343, 77.643567),
    ("Suwarnamukhi Hospital, Kasavanahalli", 12.913670, 77.679426),

    # Central Bengaluru
    ("Victoria Hospital, Fort Road", 12.963389, 77.573819),
    ("Bowring and Lady Curzon Hospital, Shivajinagar", 12.982313, 77.604573),
    ("Mallya Hospital, Vittal Mallya Road", 12.968183, 77.594985),
    ("St. Martha's Hospital, Nrupathunga Road", 12.970788, 77.586195),
    ("St. Philomena's Hospital, Vivek Nagar", 12.965323, 77.611051),
    ("HOSMAT Hospital, Magrath Road", 12.968840, 77.613730),
    ("CSI Hospital, Shivajinagar", 12.990883, 77.601251),
    ("Mallige Hospital, Crescent Road", 12.985268, 77.580268),
    ("Annaswamy Mudaliar General Hospital, Frazer Town", 13.000279, 77.615356),
    ("HCG Cancer Hospital, Double Road", 12.964593, 77.589608),

    # South Bengaluru
    ("St. John's Medical College Hospital, Koramangala", 12.929650, 77.618698),
    ("Apollo Hospital, Bannerghatta Road", 12.895700, 77.598300),
    ("Fortis Hospital, Bannerghatta Road", 12.894510, 77.598732),
    ("Sagar Hospital, Jayanagar", 12.928015, 77.599463),
    ("Jayadeva Institute of Cardiovascular Sciences, Jayanagar", 12.917900, 77.599205),
    ("Jayanagar General Hospital, Jayanagar", 12.926518, 77.592942),
    ("Indira Gandhi Institute of Child Health, Bengaluru", 12.937318, 77.592016),
    ("Sanjay Gandhi Institute of Trauma and Orthopaedics, Jayanagar", 12.937038, 77.593019),
    ("Maharaja Agrasen Hospital, Padmanabhanagar", 12.916910, 77.554919),
    ("Rajiv Gandhi Institute of Chest Diseases, Bengaluru", 12.938299, 77.591095),

    # North Bengaluru
    ("Bangalore Baptist Hospital, Hebbal", 13.035246, 77.589892),
    ("Aster CMI Hospital, Hebbal", 13.054100, 77.591400),
    ("MS Ramaiah Memorial Hospital, Mathikere", 13.028545, 77.569479),
    ("Manipal Hospital, Hebbal", 13.047800, 77.599600),
    ("Manipal Hospital, Yeshwanthpur", 13.013900, 77.557500),
    ("NRR Hospital, Hesaraghatta Main Road", 13.072549, 77.503492),

    # West Bengaluru
    ("KC General Hospital, Malleshwaram", 12.996145, 77.569369),
    ("BGS Gleneagles Global Hospital, Kengeri", 12.902854, 77.497792),
    ("Spandana Hospital, Nayandahalli", 12.942043, 77.526325),
    ("Diacon Hospital, Rajajinagar", 13.003812, 77.549839),

    # Electronic City and Bommasandra
    ("Narayana Institute of Cardiac Sciences, Bommasandra", 12.875072, 77.714532),
    ("Mazumdar Shaw Medical Centre, Bommasandra", 12.806129, 77.694626),
    ("Sparsh Hospital, Bommasandra", 12.821500, 77.682400),
]
ACCOUNTS = {'patient': ('patient123', 'patient'), 'hospital': ('hospital123', 'hospital')}

def get_db_connection():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db_connection() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS ambulance_requests (
          id INTEGER PRIMARY KEY AUTOINCREMENT, patient_name TEXT NOT NULL,
          contact TEXT NOT NULL, ambulance_type TEXT NOT NULL, destination TEXT NOT NULL,
          pickup_lat REAL, pickup_lng REAL, hospital_lat REAL, hospital_lng REAL,
          status TEXT DEFAULT 'Pending', driver TEXT, vehicle TEXT, latitude REAL, longitude REAL,
          mode TEXT, dispatched REAL, updated REAL)''')

# Haversine distance calculation adapted from the original SwiftAid project.
def haversine(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(math.radians, (lat1, lon1, lat2, lon2))
    a = math.sin((lat2-lat1)/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2
    return 6371 * 2 * math.asin(math.sqrt(min(1, a)))

def role_required(role):
    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if not session.get(role):
                abort(403)
            return fn(*args, **kwargs)
        return wrapped
    return decorator

def coords(data):
    try:
        lat, lng = float(data['lat']), float(data['lng'])
        if not (-90 <= lat <= 90 and -180 <= lng <= 180): raise ValueError()
        return lat, lng
    except (ValueError, KeyError, TypeError): abort(400, 'Invalid coordinates')

@app.route('/', methods=['GET','POST'])
def index():
    error = None
    if request.method == 'POST':
        account = ACCOUNTS.get(request.form.get('username'))
        if account and account[0] == request.form.get('password'):
            session[account[1]] = True
            return redirect(url_for('dashboard', role=account[1]))
        error = 'Incorrect username or password.'
    return render_template('login.html', error=error)

@app.post('/<role>/logout')
def logout(role):
    if role not in ACCOUNTS: abort(404)
    session.pop(role, None)
    return redirect(url_for('index'))

@app.get('/<role>/dashboard')
def dashboard(role):
    if role not in ACCOUNTS: abort(404)
    if not session.get(role): return redirect(url_for('index'))
    with get_db_connection() as db:
        rows = db.execute('SELECT * FROM ambulance_requests ORDER BY id DESC').fetchall()
    return render_template('dashboard.html', role=role, rows=rows)

@app.get('/new_requests')
@role_required('hospital')
def new_requests():
    after = request.args.get('after', 0, type=int)
    with get_db_connection() as db:
        rows = db.execute('SELECT id, ambulance_type FROM ambulance_requests WHERE id > ? ORDER BY id', (after,)).fetchall()
    response = jsonify([dict(row) for row in rows])
    response.headers['Cache-Control'] = 'no-store'
    return response

@app.get('/find_nearest_hospitals')
@role_required('patient')
def find_nearest_hospitals():
    lat, lng = coords(request.args)
    radius = request.args.get('radius', 10, type=float)
    if request.args.get('ambulance_type') != 'Emergency' and radius not in (5,10,20,30): abort(400)
    results = [dict(name=n, lat=a, lng=b, distance=haversine(lat,lng,a,b)) for n,a,b in HOSPITALS]
    results.sort(key=lambda h: h['distance'])
    if request.args.get('ambulance_type') == 'Emergency':
        results = results[:1]
    else:
        results = [h for h in results if h['distance'] <= radius]
    for h in results:
        h['distance'] = round(h['distance'], 2)
    return jsonify(results)

@app.post('/book_ambulance')
@role_required('patient')
def book_ambulance():
    lat,lng = coords(request.form)
    hospital = next((h for h in HOSPITALS if h[0]==request.form.get('destination')),None)
    kind = request.form.get('ambulance_type')
    if kind == 'Emergency':
        hospital = min(HOSPITALS, key=lambda h: haversine(lat, lng, h[1], h[2]))
    name, contact = request.form.get('patient_name','').strip(), request.form.get('contact','').strip()
    if not hospital or kind not in ('Basic','Emergency') or not name or not contact: abort(400)
    with get_db_connection() as db:
        db.execute('INSERT INTO ambulance_requests (patient_name,contact,ambulance_type,destination,pickup_lat,pickup_lng,hospital_lat,hospital_lng) VALUES (?,?,?,?,?,?,?,?)', (name,contact,kind,hospital[0],lat,lng,hospital[1],hospital[2]))
    return redirect(url_for('dashboard', role='patient'))

@app.post('/dispatch/<int:req_id>')
@role_required('hospital')
def dispatch(req_id):
    driver, vehicle = request.form.get('driver','').strip(), request.form.get('vehicle','').strip()
    mode = request.form.get('mode')
    if not driver or not vehicle or mode not in ('demo','gps'): abort(400)
    with get_db_connection() as db:
        db.execute("UPDATE ambulance_requests SET status='Dispatched',driver=?,vehicle=?,mode=?,dispatched=?,updated=?,latitude=CASE WHEN ?='demo' THEN hospital_lat END,longitude=CASE WHEN ?='demo' THEN hospital_lng END WHERE id=? AND status='Pending'", (driver,vehicle,mode,time.time(),time.time(),mode,mode,req_id))
    return redirect(url_for('dashboard', role='hospital'))

@app.post('/update_location/<int:req_id>')
@role_required('hospital')
def update_location(req_id):
    lat,lng = coords(request.get_json() or {})
    with get_db_connection() as db:
        cur=db.execute("UPDATE ambulance_requests SET latitude=?,longitude=?,updated=? WHERE id=? AND status='Dispatched' AND mode='gps'", (lat,lng,time.time(),req_id))
        if not cur.rowcount: abort(409)
    return jsonify(ok=True)

@app.post('/complete/<int:req_id>')
@role_required('hospital')
def complete(req_id):
    with get_db_connection() as db:
        db.execute("UPDATE ambulance_requests SET status='Completed' WHERE id=? AND status='Dispatched'", (req_id,))
    return redirect(url_for('dashboard', role='hospital'))

@app.get('/<role>/get_latest_location/<int:req_id>')
def get_latest_location(role, req_id):
    if role not in ACCOUNTS or not session.get(role): abort(403)
    with get_db_connection() as db:
        row=db.execute('SELECT * FROM ambulance_requests WHERE id=?',(req_id,)).fetchone()
    if not row: abort(404)
    data=dict(row)
    if data['mode']=='demo':
        fraction = min(1, max(0, ((time.time() if data['status']=='Dispatched' else data['dispatched'])-data['dispatched'])/120))
        if data['status']=='Completed': fraction=1
        for axis, start, end in [('latitude','hospital_lat','pickup_lat'),('longitude','hospital_lng','pickup_lng')]:
            data[axis]=data[start]+fraction*(data[end]-data[start])
    return jsonify(data)

@app.get('/<role>/tracking/<int:req_id>')
def tracking(role, req_id):
    if role not in ACCOUNTS: abort(404)
    if not session.get(role): return redirect(url_for('index'))
    with get_db_connection() as db:
        row=db.execute('SELECT id FROM ambulance_requests WHERE id=?',(req_id,)).fetchone()
    if not row: abort(404)
    return render_template('tracking.html', req_id=req_id, role=role)

init_db()
if __name__ == '__main__':
    app.run(port=5000)
