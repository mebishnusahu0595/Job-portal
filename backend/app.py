"""
Hurry Bloom - Python Backend
Flask API for Job Portal with Arbeitnow API Integration
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import jwt
import datetime
import os
import sqlite3
import requests
from functools import wraps

app = Flask(__name__)
CORS(app)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB

# Arbeitnow API Configuration
ARBEITNOW_API_URL = 'https://www.arbeitnow.com/api/job-board-api'

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Database initialization
def init_db():
    conn = sqlite3.connect('jobconnect.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            password TEXT NOT NULL,
            resume_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Jobs table
    c.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            location TEXT NOT NULL,
            salary INTEGER,
            job_type TEXT,
            experience TEXT,
            category TEXT,
            description TEXT,
            requirements TEXT,
            posted_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Applications table
    c.execute('''
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            job_id INTEGER,
            status TEXT DEFAULT 'pending',
            applied_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (job_id) REFERENCES jobs(id)
        )
    ''')
    
    # Saved jobs table
    c.execute('''
        CREATE TABLE IF NOT EXISTS saved_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            job_id INTEGER,
            saved_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (job_id) REFERENCES jobs(id)
        )
    ''')
    
    # Expert sessions table
    c.execute('''
        CREATE TABLE IF NOT EXISTS expert_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            expert_name TEXT,
            session_date TEXT,
            session_time TEXT,
            session_type TEXT,
            message TEXT,
            status TEXT DEFAULT 'scheduled',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Search history table for suggestions
    c.execute('''
        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            keyword TEXT,
            location TEXT,
            search_count INTEGER DEFAULT 1,
            last_searched TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Popular locations for suggestions
    c.execute('''
        CREATE TABLE IF NOT EXISTS popular_locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT UNIQUE NOT NULL
        )
    ''')
    
    # Popular keywords for suggestions
    c.execute('''
        CREATE TABLE IF NOT EXISTS popular_keywords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            keyword TEXT UNIQUE NOT NULL
        )
    ''')
    
    # Insert default popular locations
    c.execute('SELECT COUNT(*) FROM popular_locations')
    if c.fetchone()[0] == 0:
        default_locations = [
            ('Berlin',), ('Munich',), ('Hamburg',), ('Frankfurt',), ('Cologne',),
            ('Düsseldorf',), ('Stuttgart',), ('Leipzig',), ('Dresden',), ('Nuremberg',),
            ('Remote',), ('Germany',), ('Europe',), ('Worldwide',),
            ('Bangalore',), ('Mumbai',), ('Delhi',), ('Hyderabad',), ('Chennai',),
            ('Pune',), ('Noida',), ('Gurgaon',), ('Kolkata',), ('Ahmedabad',)
        ]
        c.executemany('INSERT INTO popular_locations (location) VALUES (?)', default_locations)
    
    # Insert default popular keywords
    c.execute('SELECT COUNT(*) FROM popular_keywords')
    if c.fetchone()[0] == 0:
        default_keywords = [
            ('Software Engineer',), ('Frontend Developer',), ('Backend Developer',),
            ('Full Stack Developer',), ('Data Scientist',), ('Data Analyst',),
            ('Product Manager',), ('UI/UX Designer',), ('DevOps Engineer',),
            ('Machine Learning',), ('Python Developer',), ('Java Developer',),
            ('React Developer',), ('Node.js Developer',), ('Cloud Engineer',),
            ('Marketing Manager',), ('Sales Executive',), ('HR Manager',),
            ('Content Writer',), ('Graphic Designer',), ('Project Manager',),
            ('Business Analyst',), ('QA Engineer',), ('Mobile Developer',),
            ('Cybersecurity',), ('Blockchain Developer',), ('AI Engineer',)
        ]
        c.executemany('INSERT INTO popular_keywords (keyword) VALUES (?)', default_keywords)
    
    # Insert sample jobs
    c.execute('SELECT COUNT(*) FROM jobs')
    if c.fetchone()[0] == 0:
        sample_jobs = [
            ('Senior Software Engineer', 'Google India', 'Bangalore', 2500000, 'Full-time', 'senior', 'it', 'Looking for experienced software engineers to join our team.', 'Python, Java, 5+ years experience'),
            ('Product Manager', 'Amazon', 'Hyderabad', 1800000, 'Full-time', 'mid', 'it', 'Lead product development for e-commerce platform.', 'Product management, 3+ years experience'),
            ('Data Analyst', 'Flipkart', 'Mumbai', 1200000, 'Full-time', 'fresher', 'it', 'Entry level data analyst position.', 'SQL, Python, Excel'),
            ('UI/UX Designer', 'Razorpay', 'Bangalore', 1500000, 'Remote', 'mid', 'design', 'Design user experiences for fintech products.', 'Figma, Adobe XD, 2+ years'),
            ('DevOps Engineer', 'Swiggy', 'Bangalore', 2000000, 'Full-time', 'senior', 'it', 'Manage cloud infrastructure and CI/CD pipelines.', 'AWS, Docker, Kubernetes'),
            ('Marketing Executive', 'Zomato', 'Delhi', 800000, 'Full-time', 'fresher', 'marketing', 'Digital marketing for food delivery platform.', 'Social media, content creation'),
            ('Frontend Developer', 'Paytm', 'Noida', 1400000, 'Full-time', 'mid', 'it', 'Build responsive web applications.', 'React, JavaScript, CSS'),
            ('Backend Developer', 'PhonePe', 'Pune', 1600000, 'Full-time', 'mid', 'it', 'Develop scalable backend services.', 'Java, Spring Boot, MySQL'),
            ('HR Manager', 'Infosys', 'Chennai', 1100000, 'Full-time', 'senior', 'hr', 'Lead HR operations and recruitment.', 'HR management, 5+ years'),
            ('Sales Executive', 'HDFC Bank', 'Mumbai', 600000, 'Full-time', 'fresher', 'sales', 'Sell banking products and services.', 'Communication, sales skills'),
            ('Content Writer', 'Times of India', 'Delhi', 500000, 'Remote', 'fresher', 'marketing', 'Create engaging content for digital platforms.', 'Writing, SEO, creativity'),
            ('Financial Analyst', 'Deloitte', 'Bangalore', 1300000, 'Full-time', 'mid', 'finance', 'Analyze financial data and create reports.', 'Excel, financial modeling')
        ]
        c.executemany('INSERT INTO jobs (title, company, location, salary, job_type, experience, category, description, requirements) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)', sample_jobs)
    
    conn.commit()
    conn.close()

# Initialize database
init_db()

# Token decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        try:
            token = token.replace('Bearer ', '')
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            kwargs['current_user_id'] = data['user_id']
        except:
            return jsonify({'message': 'Token is invalid'}), 401
        return f(*args, **kwargs)
    return decorated

# Helper function
def get_db():
    conn = sqlite3.connect('jobconnect.db')
    conn.row_factory = sqlite3.Row
    return conn

# ========================================
# Root Route
# ========================================

@app.route('/', methods=['GET'])
def index():
    return jsonify({
        'message': 'Hurry Bloom Backend API',
        'version': '1.0.0',
        'status': 'running',
        'endpoints': {
            'auth': {
                'register': 'POST /api/auth/register',
                'login': 'POST /api/auth/login'
            },
            'jobs': {
                'get_all': 'GET /api/jobs',
                'arbeitnow': 'GET /api/arbeitnow/jobs',
                'apply': 'POST /api/jobs/:id/apply'
            },
            'suggestions': {
                'keywords': 'GET /api/suggestions/keywords',
                'locations': 'GET /api/suggestions/locations'
            },
            'resume': {
                'upload': 'POST /api/resume/upload'
            },
            'experts': {
                'book': 'POST /api/experts/book'
            }
        }
    }), 200

# ========================================
# Auth Routes
# ========================================

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    
    if not all(key in data for key in ['name', 'email', 'password']):
        return jsonify({'message': 'Missing required fields'}), 400
    
    conn = get_db()
    c = conn.cursor()
    
    # Check if email exists
    c.execute('SELECT id FROM users WHERE email = ?', (data['email'],))
    if c.fetchone():
        conn.close()
        return jsonify({'message': 'Email already registered'}), 400
    
    # Create user
    hashed_password = generate_password_hash(data['password'])
    c.execute(
        'INSERT INTO users (name, email, phone, password) VALUES (?, ?, ?, ?)',
        (data['name'], data['email'], data.get('phone', ''), hashed_password)
    )
    user_id = c.lastrowid
    conn.commit()
    
    # Generate token
    token = jwt.encode({
        'user_id': user_id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    conn.close()
    return jsonify({
        'message': 'User registered successfully',
        'token': token,
        'user': {'id': user_id, 'name': data['name'], 'email': data['email']}
    }), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    
    if not all(key in data for key in ['email', 'password']):
        return jsonify({'message': 'Missing email or password'}), 400
    
    conn = get_db()
    c = conn.cursor()
    
    c.execute('SELECT * FROM users WHERE email = ?', (data['email'],))
    user = c.fetchone()
    conn.close()
    
    if not user or not check_password_hash(user['password'], data['password']):
        return jsonify({'message': 'Invalid email or password'}), 401
    
    token = jwt.encode({
        'user_id': user['id'],
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    return jsonify({
        'message': 'Login successful',
        'token': token,
        'user': {'id': user['id'], 'name': user['name'], 'email': user['email']}
    })

@app.route('/api/auth/profile', methods=['GET'])
@token_required
def get_profile(current_user_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT id, name, email, phone, resume_path, created_at FROM users WHERE id = ?', (current_user_id,))
    user = c.fetchone()
    conn.close()
    
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    return jsonify(dict(user))

@app.route('/api/auth/profile', methods=['PUT'])
@token_required
def update_profile(current_user_id):
    data = request.json
    conn = get_db()
    c = conn.cursor()
    
    updates = []
    values = []
    
    if 'name' in data:
        updates.append('name = ?')
        values.append(data['name'])
    if 'phone' in data:
        updates.append('phone = ?')
        values.append(data['phone'])
    
    if updates:
        values.append(current_user_id)
        c.execute(f'UPDATE users SET {", ".join(updates)} WHERE id = ?', values)
        conn.commit()
    
    conn.close()
    return jsonify({'message': 'Profile updated successfully'})

# ========================================
# Jobs Routes
# ========================================

@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    conn = get_db()
    c = conn.cursor()
    
    query = 'SELECT * FROM jobs WHERE 1=1'
    params = []
    
    # Filters
    if request.args.get('keyword'):
        keyword = f"%{request.args.get('keyword')}%"
        query += ' AND (title LIKE ? OR company LIKE ? OR description LIKE ?)'
        params.extend([keyword, keyword, keyword])
    
    if request.args.get('location'):
        query += ' AND location LIKE ?'
        params.append(f"%{request.args.get('location')}%")
    
    if request.args.get('category'):
        query += ' AND category = ?'
        params.append(request.args.get('category'))
    
    if request.args.get('experience'):
        query += ' AND experience = ?'
        params.append(request.args.get('experience'))
    
    if request.args.get('type'):
        query += ' AND job_type = ?'
        params.append(request.args.get('type'))
    
    # Salary filter
    salary = request.args.get('salary')
    if salary:
        if salary == '15+':
            query += ' AND salary >= 1500000'
        elif '-' in salary:
            min_sal, max_sal = map(lambda x: int(x) * 100000, salary.split('-'))
            query += ' AND salary >= ? AND salary <= ?'
            params.extend([min_sal, max_sal])
    
    query += ' ORDER BY posted_date DESC'
    
    c.execute(query, params)
    jobs = [dict(row) for row in c.fetchall()]
    conn.close()
    
    return jsonify(jobs)

@app.route('/api/jobs/<int:job_id>', methods=['GET'])
def get_job(job_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT * FROM jobs WHERE id = ?', (job_id,))
    job = c.fetchone()
    conn.close()
    
    if not job:
        return jsonify({'message': 'Job not found'}), 404
    
    return jsonify(dict(job))

@app.route('/api/jobs/<int:job_id>/apply', methods=['POST'])
@token_required
def apply_job(job_id, current_user_id):
    conn = get_db()
    c = conn.cursor()
    
    # Check if already applied
    c.execute('SELECT id FROM applications WHERE user_id = ? AND job_id = ?', (current_user_id, job_id))
    if c.fetchone():
        conn.close()
        return jsonify({'message': 'Already applied to this job'}), 400
    
    c.execute('INSERT INTO applications (user_id, job_id) VALUES (?, ?)', (current_user_id, job_id))
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Application submitted successfully'}), 201

@app.route('/api/jobs/applications', methods=['GET'])
@token_required
def get_applications(current_user_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('''
        SELECT a.*, j.title, j.company, j.location
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        WHERE a.user_id = ?
        ORDER BY a.applied_date DESC
    ''', (current_user_id,))
    applications = [dict(row) for row in c.fetchall()]
    conn.close()
    
    return jsonify(applications)

@app.route('/api/jobs/<int:job_id>/save', methods=['POST'])
@token_required
def save_job(job_id, current_user_id):
    conn = get_db()
    c = conn.cursor()
    
    c.execute('SELECT id FROM saved_jobs WHERE user_id = ? AND job_id = ?', (current_user_id, job_id))
    if c.fetchone():
        conn.close()
        return jsonify({'message': 'Job already saved'}), 400
    
    c.execute('INSERT INTO saved_jobs (user_id, job_id) VALUES (?, ?)', (current_user_id, job_id))
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Job saved successfully'}), 201

@app.route('/api/jobs/saved', methods=['GET'])
@token_required
def get_saved_jobs(current_user_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('''
        SELECT j.* FROM saved_jobs s
        JOIN jobs j ON s.job_id = j.id
        WHERE s.user_id = ?
        ORDER BY s.saved_date DESC
    ''', (current_user_id,))
    jobs = [dict(row) for row in c.fetchall()]
    conn.close()
    
    return jsonify(jobs)

# ========================================
# Resume Routes
# ========================================

@app.route('/api/resume/upload', methods=['POST'])
@token_required
def upload_resume(current_user_id):
    if 'file' not in request.files:
        return jsonify({'message': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'message': 'No file selected'}), 400
    
    allowed_extensions = {'pdf', 'doc', 'docx'}
    if '.' not in file.filename or file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
        return jsonify({'message': 'Invalid file type'}), 400
    
    filename = secure_filename(f"{current_user_id}_{file.filename}")
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    conn = get_db()
    c = conn.cursor()
    c.execute('UPDATE users SET resume_path = ? WHERE id = ?', (filepath, current_user_id))
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Resume uploaded successfully', 'path': filepath})

@app.route('/api/resume', methods=['GET'])
@token_required
def get_resume(current_user_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT resume_path FROM users WHERE id = ?', (current_user_id,))
    user = c.fetchone()
    conn.close()
    
    if not user or not user['resume_path']:
        return jsonify({'message': 'No resume found'}), 404
    
    return jsonify({'path': user['resume_path']})

@app.route('/api/resume', methods=['DELETE'])
@token_required
def delete_resume(current_user_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT resume_path FROM users WHERE id = ?', (current_user_id,))
    user = c.fetchone()
    
    if user and user['resume_path'] and os.path.exists(user['resume_path']):
        os.remove(user['resume_path'])
    
    c.execute('UPDATE users SET resume_path = NULL WHERE id = ?', (current_user_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Resume deleted successfully'})

# ========================================
# Expert Sessions Routes
# ========================================

@app.route('/api/experts/book', methods=['POST'])
@token_required
def book_session(current_user_id):
    data = request.json
    
    required = ['expert_name', 'session_date', 'session_time', 'session_type']
    if not all(key in data for key in required):
        return jsonify({'message': 'Missing required fields'}), 400
    
    conn = get_db()
    c = conn.cursor()
    c.execute('''
        INSERT INTO expert_sessions (user_id, expert_name, session_date, session_time, session_type, message)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (current_user_id, data['expert_name'], data['session_date'], data['session_time'], 
          data['session_type'], data.get('message', '')))
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Session booked successfully'}), 201

@app.route('/api/experts/sessions', methods=['GET'])
@token_required
def get_sessions(current_user_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT * FROM expert_sessions WHERE user_id = ? ORDER BY created_at DESC', (current_user_id,))
    sessions = [dict(row) for row in c.fetchall()]
    conn.close()
    
    return jsonify(sessions)

# ========================================
# Helpdesk Routes
# ========================================

@app.route('/api/helpdesk/contact', methods=['POST'])
def contact_support():
    data = request.json
    
    if not all(key in data for key in ['name', 'email', 'subject', 'message']):
        return jsonify({'message': 'Missing required fields'}), 400
    
    # In production, you would save this to database and/or send email
    # For now, just return success
    return jsonify({'message': 'Message received. We will get back to you shortly.'}), 201

# ========================================
# Health Check
# ========================================

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'message': 'Hurry Bloom API is running'})

# ========================================
# Arbeitnow Job Board API Integration
# ========================================

@app.route('/api/arbeitnow/jobs', methods=['GET'])
def get_arbeitnow_jobs():
    """Fetch real jobs from Arbeitnow Job Board API"""
    try:
        # Build query parameters
        params = {}
        
        # Optional filters
        if request.args.get('page'):
            params['page'] = request.args.get('page')
        
        # Make request to Arbeitnow API
        response = requests.get(ARBEITNOW_API_URL, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        jobs = data.get('data', [])
        
        # Apply local filters if provided
        keyword = request.args.get('keyword', '').lower()
        location = request.args.get('location', '').lower()
        
        if keyword or location:
            filtered_jobs = []
            for job in jobs:
                title_match = keyword in job.get('title', '').lower() if keyword else True
                company_match = keyword in job.get('company_name', '').lower() if keyword else True
                location_match = location in job.get('location', '').lower() if location else True
                
                if (title_match or company_match) and location_match:
                    filtered_jobs.append(job)
            jobs = filtered_jobs
        
        # Track search for suggestions
        if keyword or location:
            save_search_history(keyword, location)
        
        return jsonify({
            'jobs': jobs,
            'meta': data.get('meta', {}),
            'links': data.get('links', {}),
            'source': 'arbeitnow'
        })
    except requests.exceptions.RequestException as e:
        return jsonify({
            'error': 'Failed to fetch jobs from Arbeitnow API',
            'message': str(e),
            'jobs': []
        }), 500

@app.route('/api/arbeitnow/job/<string:slug>', methods=['GET'])
def get_arbeitnow_job_detail(slug):
    """Get job details - Note: Arbeitnow provides details in the list API"""
    try:
        response = requests.get(ARBEITNOW_API_URL, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        jobs = data.get('data', [])
        
        # Find job by slug
        job = next((j for j in jobs if j.get('slug') == slug), None)
        
        if not job:
            return jsonify({'message': 'Job not found'}), 404
        
        return jsonify(job)
    except requests.exceptions.RequestException as e:
        return jsonify({'error': str(e)}), 500

def save_search_history(keyword, location):
    """Save search to history for suggestions"""
    try:
        conn = get_db()
        c = conn.cursor()
        
        # Check if this search already exists
        c.execute('''
            SELECT id, search_count FROM search_history 
            WHERE keyword = ? AND location = ?
        ''', (keyword, location))
        existing = c.fetchone()
        
        if existing:
            # Update count and timestamp
            c.execute('''
                UPDATE search_history 
                SET search_count = search_count + 1, last_searched = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (existing['id'],))
        else:
            # Insert new search
            c.execute('''
                INSERT INTO search_history (keyword, location) VALUES (?, ?)
            ''', (keyword, location))
        
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error saving search history: {e}")

# ========================================
# Search Suggestions API
# ========================================

@app.route('/api/suggestions/keywords', methods=['GET'])
def get_keyword_suggestions():
    """Get keyword suggestions based on query"""
    query = request.args.get('q', '').lower()
    
    conn = get_db()
    c = conn.cursor()
    
    suggestions = []
    
    # Get from popular keywords
    if query:
        c.execute('''
            SELECT keyword FROM popular_keywords 
            WHERE LOWER(keyword) LIKE ? 
            LIMIT 10
        ''', (f'%{query}%',))
    else:
        c.execute('SELECT keyword FROM popular_keywords LIMIT 15')
    
    suggestions.extend([row['keyword'] for row in c.fetchall()])
    
    # Get from search history
    if query:
        c.execute('''
            SELECT DISTINCT keyword FROM search_history 
            WHERE keyword != '' AND LOWER(keyword) LIKE ?
            ORDER BY search_count DESC 
            LIMIT 5
        ''', (f'%{query}%',))
    else:
        c.execute('''
            SELECT DISTINCT keyword FROM search_history 
            WHERE keyword != ''
            ORDER BY search_count DESC 
            LIMIT 5
        ''')
    
    suggestions.extend([row['keyword'] for row in c.fetchall()])
    
    conn.close()
    
    # Remove duplicates and return
    unique_suggestions = list(dict.fromkeys(suggestions))
    return jsonify(unique_suggestions[:15])

@app.route('/api/suggestions/locations', methods=['GET'])
def get_location_suggestions():
    """Get location suggestions based on query"""
    query = request.args.get('q', '').lower()
    
    conn = get_db()
    c = conn.cursor()
    
    suggestions = []
    
    # Get from popular locations
    if query:
        c.execute('''
            SELECT location FROM popular_locations 
            WHERE LOWER(location) LIKE ? 
            LIMIT 10
        ''', (f'%{query}%',))
    else:
        c.execute('SELECT location FROM popular_locations LIMIT 15')
    
    suggestions.extend([row['location'] for row in c.fetchall()])
    
    # Get from search history
    if query:
        c.execute('''
            SELECT DISTINCT location FROM search_history 
            WHERE location != '' AND LOWER(location) LIKE ?
            ORDER BY search_count DESC 
            LIMIT 5
        ''', (f'%{query}%',))
    else:
        c.execute('''
            SELECT DISTINCT location FROM search_history 
            WHERE location != ''
            ORDER BY search_count DESC 
            LIMIT 5
        ''')
    
    suggestions.extend([row['location'] for row in c.fetchall()])
    
    conn.close()
    
    # Remove duplicates and return
    unique_suggestions = list(dict.fromkeys(suggestions))
    return jsonify(unique_suggestions[:15])

@app.route('/api/suggestions/add', methods=['POST'])
def add_suggestion():
    """Add a custom keyword or location to suggestions"""
    data = request.json
    
    conn = get_db()
    c = conn.cursor()
    
    try:
        if data.get('type') == 'keyword' and data.get('value'):
            c.execute('INSERT OR IGNORE INTO popular_keywords (keyword) VALUES (?)', (data['value'],))
        elif data.get('type') == 'location' and data.get('value'):
            c.execute('INSERT OR IGNORE INTO popular_locations (location) VALUES (?)', (data['value'],))
        
        conn.commit()
        conn.close()
        return jsonify({'message': 'Suggestion added successfully'})
    except Exception as e:
        conn.close()
        return jsonify({'error': str(e)}), 500

# ========================================
# Run Application
# ========================================

if __name__ == '__main__':
    print("="*50)
    print("Hurry Bloom Backend Server")
    print("="*50)
    print("Starting server at http://localhost:5000")
    print("API Documentation:")
    print("  - POST /api/auth/register - Register new user")
    print("  - POST /api/auth/login - Login user")
    print("  - GET  /api/jobs - Get all jobs (with filters)")
    print("  - GET  /api/arbeitnow/jobs - Get real jobs from Arbeitnow API")
    print("  - GET  /api/suggestions/keywords - Get keyword suggestions")
    print("  - GET  /api/suggestions/locations - Get location suggestions")
    print("  - POST /api/jobs/:id/apply - Apply for job")
    print("  - POST /api/resume/upload - Upload resume")
    print("  - POST /api/experts/book - Book expert session")
    print("="*50)
    app.run(debug=True, port=5000)

