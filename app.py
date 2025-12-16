from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
import json

BASE_DIR = os.path.dirname(__file__)

# Initialize Flask app
app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'app', 'templates'),
    static_folder=os.path.join(BASE_DIR, 'app', 'static'),
)

# Config with environment overrides for production deployments
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'SQLALCHEMY_DATABASE_URI', f"sqlite:///{os.path.join(BASE_DIR, 'flexo_jobs.db')}"
)
app.config['UPLOAD_FOLDER'] = os.environ.get('UPLOAD_FOLDER', os.path.join(BASE_DIR, 'uploads'))
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Create uploads folder if it doesn't exist (works locally and in containers)
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize database
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# ==================== DATABASE MODELS ====================

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'sales' or 'design'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)


class SalesJobRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    job_description = db.Column(db.String(255), nullable=False)
    size = db.Column(db.String(100), nullable=False)
    job_type = db.Column(db.String(20), nullable=False)  # 'new' or 'revision'
    sales_person_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    sales_person = db.relationship('User', backref='sales_requests')
    request_timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    attachment_filename = db.Column(db.String(255))
    attachment_path = db.Column(db.String(500))
    status = db.Column(db.String(20), default='pending')  # 'pending', 'in_progress', 'completed'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class DesignJobTracking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    artwork_number = db.Column(db.String(100), nullable=False)
    designer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    designer = db.relationship('User', backref='design_tasks')
    sales_request_id = db.Column(db.Integer, db.ForeignKey('sales_job_request.id'))
    sales_request = db.relationship('SalesJobRequest', backref='design_tasks')
    start_time = db.Column(db.DateTime)
    end_time = db.Column(db.DateTime)
    attachment_filename = db.Column(db.String(255))
    attachment_path = db.Column(db.String(500))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ==================== LOGIN MANAGER ====================

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ==================== ROUTES ====================

@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'sales':
            return redirect(url_for('sales_dashboard'))
        else:
            return redirect(url_for('design_dashboard'))
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.get_json()
        
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': 'Username already exists'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already exists'}), 400
        
        user = User(
            username=data['username'],
            email=data['email'],
            full_name=data['full_name'],
            role=data['role']
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({'message': 'User registered successfully'}), 201
    
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        user = User.query.filter_by(username=data['username']).first()
        
        if user and user.check_password(data['password']):
            login_user(user)
            return jsonify({
                'message': 'Logged in successfully',
                'role': user.role
            }), 200
        
        return jsonify({'error': 'Invalid username or password'}), 401
    
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


# ==================== SALES TEAM ROUTES ====================

@app.route('/sales/dashboard')
@login_required
def sales_dashboard():
    if current_user.role != 'sales':
        return redirect(url_for('index'))
    
    page = request.args.get('page', 1, type=int)
    requests = SalesJobRequest.query.filter_by(sales_person_id=current_user.id).paginate(page=page, per_page=10)
    
    return render_template('sales_dashboard.html', requests=requests)


@app.route('/sales/new-request', methods=['GET', 'POST'])
@login_required
def new_sales_request():
    if current_user.role != 'sales':
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        form_data = request.form
        file = request.files.get('attachment')
        
        attachment_filename = None
        attachment_path = None
        
        if file and file.filename:
            filename = secure_filename(file.filename)
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S_')
            filename = timestamp + filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            attachment_filename = file.filename
            attachment_path = filename
        
        job_request = SalesJobRequest(
            job_description=form_data['job_description'],
            size=form_data['size'],
            job_type=form_data['job_type'],
            sales_person_id=current_user.id,
            attachment_filename=attachment_filename,
            attachment_path=attachment_path,
            request_timestamp=datetime.utcnow()
        )
        
        db.session.add(job_request)
        db.session.commit()
        
        return jsonify({
            'message': 'Job request created successfully',
            'job_id': job_request.id
        }), 201
    
    return render_template('new_sales_request.html')


@app.route('/sales/requests', methods=['GET'])
@login_required
def get_sales_requests():
    if current_user.role != 'sales':
        return jsonify({'error': 'Unauthorized'}), 403
    
    requests = SalesJobRequest.query.filter_by(sales_person_id=current_user.id).all()
    
    return jsonify({
        'requests': [{
            'id': r.id,
            'job_description': r.job_description,
            'size': r.size,
            'job_type': r.job_type,
            'request_timestamp': r.request_timestamp.isoformat(),
            'status': r.status,
            'has_attachment': bool(r.attachment_filename)
        } for r in requests]
    })


# ==================== DESIGN TEAM ROUTES ====================

@app.route('/design/dashboard')
@login_required
def design_dashboard():
    if current_user.role != 'design':
        return redirect(url_for('index'))
    
    page = request.args.get('page', 1, type=int)
    tasks = DesignJobTracking.query.filter_by(designer_id=current_user.id).paginate(page=page, per_page=10)
    
    return render_template('design_dashboard.html', tasks=tasks)


@app.route('/design/new-task', methods=['GET', 'POST'])
@login_required
def new_design_task():
    if current_user.role != 'design':
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        form_data = request.form
        file = request.files.get('attachment')
        
        attachment_filename = None
        attachment_path = None
        
        if file and file.filename:
            filename = secure_filename(file.filename)
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S_')
            filename = timestamp + filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            attachment_filename = file.filename
            attachment_path = filename
        
        task = DesignJobTracking(
            artwork_number=form_data['artwork_number'],
            designer_id=current_user.id,
            attachment_filename=attachment_filename,
            attachment_path=attachment_path,
            notes=form_data.get('notes', '')
        )
        
        db.session.add(task)
        db.session.commit()
        
        return jsonify({
            'message': 'Design task created successfully',
            'task_id': task.id
        }), 201
    
    return render_template('new_design_task.html')


@app.route('/design/start-task/<int:task_id>', methods=['POST'])
@login_required
def start_design_task(task_id):
    if current_user.role != 'design':
        return jsonify({'error': 'Unauthorized'}), 403
    
    task = DesignJobTracking.query.get_or_404(task_id)
    
    if task.designer_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    task.start_time = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'message': 'Task started',
        'start_time': task.start_time.isoformat()
    }), 200


@app.route('/design/end-task/<int:task_id>', methods=['POST'])
@login_required
def end_design_task(task_id):
    if current_user.role != 'design':
        return jsonify({'error': 'Unauthorized'}), 403
    
    task = DesignJobTracking.query.get_or_404(task_id)
    
    if task.designer_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    task.end_time = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'message': 'Task ended',
        'end_time': task.end_time.isoformat()
    }), 200


@app.route('/design/tasks', methods=['GET'])
@login_required
def get_design_tasks():
    if current_user.role != 'design':
        return jsonify({'error': 'Unauthorized'}), 403
    
    tasks = DesignJobTracking.query.filter_by(designer_id=current_user.id).all()
    
    return jsonify({
        'tasks': [{
            'id': t.id,
            'artwork_number': t.artwork_number,
            'start_time': t.start_time.isoformat() if t.start_time else None,
            'end_time': t.end_time.isoformat() if t.end_time else None,
            'duration': str(t.end_time - t.start_time) if t.start_time and t.end_time else None,
            'has_attachment': bool(t.attachment_filename)
        } for t in tasks]
    })


@app.route('/download/<filename>')
@login_required
def download_file(filename):
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(filename))
        
        # Check if file exists
        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 404
        
        # Verify the file belongs to the current user
        if current_user.role == 'sales':
            job = SalesJobRequest.query.filter_by(
                sales_person_id=current_user.id,
                attachment_path=filename
            ).first()
        else:
            job = DesignJobTracking.query.filter_by(
                designer_id=current_user.id,
                attachment_path=filename
            ).first()
        
        if not job:
            return jsonify({'error': 'Unauthorized'}), 403
        
        from flask import send_file
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)
