from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from config.database_sqlite import init_db
from app.auth import auth_bp
from app.resume import resume_bp
from app.questions import questions_bp
from app.live_interview import live_interview_bp
from app.performance import performance_bp
import os

def create_app():
    # Get absolute paths for templates and static files
    backend_dir = os.path.dirname(os.path.abspath(__file__))
    template_dir = os.path.join(os.path.dirname(backend_dir), 'frontend', 'templates')
    static_dir = os.path.join(os.path.dirname(backend_dir), 'frontend', 'static')
    
    app = Flask(__name__, 
                template_folder=template_dir,
                static_folder=static_dir)
    
    # Configuration
    app.config['SECRET_KEY'] = 'dev-secret-key'
    app.config['MYSQL_HOST'] = os.environ.get('MYSQL_HOST', 'localhost')
    app.config['MYSQL_USER'] = os.environ.get('MYSQL_USER', 'root')
    app.config['MYSQL_PASSWORD'] = os.environ.get('MYSQL_PASSWORD', 'interview_tool')
    app.config['MYSQL_DB'] = os.environ.get('MYSQL_DB', 'interview_db')
    app.config['UPLOAD_FOLDER'] = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'uploads'))
    app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size for video uploads
    
    # Enable CORS for frontend communication
    CORS(app)
    
    # Initialize database
    init_db()
    
    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(resume_bp, url_prefix='/api/resume')
    app.register_blueprint(questions_bp, url_prefix='/api/questions')
    app.register_blueprint(live_interview_bp, url_prefix='/api/live-interview')
    app.register_blueprint(performance_bp, url_prefix='/api/performance')
    
    # Route to serve frontend
    @app.route('/')
    def index():
        return render_template('login.html')
    
    @app.route('/signup')
    def signup_page():
        return render_template('signup.html')
    
    @app.route('/dashboard')
    def dashboard():
        return render_template('dashboard.html')

    @app.route('/favicon.ico')
    def favicon():
        return app.send_static_file('favicon.ico')

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5002)