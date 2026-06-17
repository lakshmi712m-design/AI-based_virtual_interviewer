from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from config.database_sqlite import execute_query
import re

auth_bp = Blueprint('auth', __name__)

def validate_email(email):
    """Validate email format"""
    pattern = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validate password strength"""
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    if not re.search(r'[A-Za-z]', password):
        return False, "Password must contain at least one letter"
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    return True, "Valid password"

@auth_bp.route('/signup', methods=['POST'])
def signup():
    """User registration endpoint"""
    try:
        print(f"Signup attempt with data: {request.get_json()}")
        data = request.get_json()

        # Validate required fields
        required_fields = ['username', 'email', 'password']
        for field in required_fields:
            if not data.get(field):
                print(f"Missing field: {field}")
                return jsonify({'error': f'{field} is required'}), 400

        username = data['username'].strip()
        email = data['email'].strip().lower()
        password = data['password']

        print(f"Processing signup for: {username}, {email}")

        # Validate email format
        if not validate_email(email):
            print(f"Invalid email format: {email}")
            return jsonify({'error': 'Invalid email format'}), 400

        # Validate password strength
        is_valid, message = validate_password(password)
        if not is_valid:
            print(f"Password validation failed: {message}")
            return jsonify({'error': message}), 400

        # Check if user already exists
        existing_user = execute_query(
            "SELECT id FROM users WHERE email = ? OR username = ?",
            (email, username),
            fetch=True
        )

        print(f"Existing user check result: {existing_user}")

        if existing_user:
            print(f"User already exists")
            return jsonify({'error': 'User with this email or username already exists'}), 409

        # Hash password
        password_hash = generate_password_hash(password)
        print(f"Password hashed successfully")

        # Create user
        result = execute_query(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (username, email, password_hash)
        )

        print(f"User creation result: {result}")

        return jsonify({
            'message': 'User created successfully',
            'user': {'username': username, 'email': email}
        }), 201

    except Exception as e:
        print(f"Signup error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Registration failed', 'details': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password are required'}), 400
        
        email = data['email'].strip().lower()
        password = data['password']
        
        # Find user
        user = execute_query(
            "SELECT id, username, email, password FROM users WHERE email = ?",
            (email,),
            fetch=True
        )
        
        if not user or len(user) == 0:
            return jsonify({'error': 'Invalid email or password'}), 401
        
        user = user[0]
        
        # Check password
        if not check_password_hash(user['password'], password):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Create session
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['email'] = user['email']

        print(f"Login successful for user {user['username']} (ID: {user['id']})")
        print(f"Session after login: {session}")

        return jsonify({
            'message': 'Login successful',
            'user': {
                'id': user['id'],
                'username': user['username'],
                'email': user['email']
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Login failed', 'details': str(e)}), 500

@auth_bp.route('/check', methods=['GET'])
def check_auth():
    """Check authentication status"""
    try:
        print(f"Auth check - Session: {session}")
        if 'user_id' in session:
            return jsonify({
                'authenticated': True,
                'user_id': session['user_id'],
                'username': session.get('username'),
                'email': session.get('email')
            }), 200
        else:
            return jsonify({'authenticated': False}), 200
    except Exception as e:
        print(f"Auth check error: {e}")
        return jsonify({'authenticated': False, 'error': str(e)}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """User logout endpoint"""
    try:
        session.clear()
        return jsonify({'message': 'Logout successful'}), 200
    except Exception as e:
        return jsonify({'error': 'Logout failed', 'details': str(e)}), 500

@auth_bp.route('/profile', methods=['GET'])
def get_profile():
    """Get user profile"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401

        user_id = session['user_id']

        user = execute_query(
            """SELECT id, username, email, first_name, last_name, phone, date_of_birth,
               bio, current_position, experience_level, preferred_interview_duration,
               profile_picture, created_at FROM users WHERE id = ?""",
            (user_id,),
            fetch=True
        )

        if not user:
            return jsonify({'error': 'User not found'}), 404

        return jsonify({'user': user[0]}), 200

    except Exception as e:
        return jsonify({'error': 'Failed to get profile', 'details': str(e)}), 500

@auth_bp.route('/change-password', methods=['POST'])
def change_password():
    """Change user password"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        data = request.get_json()
        
        if not data.get('current_password') or not data.get('new_password'):
            return jsonify({'error': 'Current password and new password are required'}), 400
        
        current_password = data['current_password']
        new_password = data['new_password']
        
        # Validate new password
        is_valid, message = validate_password(new_password)
        if not is_valid:
            return jsonify({'error': message}), 400
        
        # Get current user
        user = execute_query(
            "SELECT password FROM users WHERE id = ?",
            (session['user_id'],),
            fetch=True
        )
        
        if not user or not check_password_hash(user[0]['password'], current_password):
            return jsonify({'error': 'Current password is incorrect'}), 401
        
        # Update password
        new_password_hash = generate_password_hash(new_password)
        execute_query(
            "UPDATE users SET password = ? WHERE id = ?",
            (new_password_hash, session['user_id'])
        )
        
        return jsonify({'message': 'Password changed successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to change password', 'details': str(e)}), 500

@auth_bp.route('/profile', methods=['PUT'])
def update_profile():
    """Update user profile"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        data = request.get_json()
        
        # Allowed fields to update
        allowed_fields = [
            'first_name', 'last_name', 'phone', 'date_of_birth', 
            'bio', 'current_position', 'experience_level', 'preferred_interview_duration'
        ]
        
        update_fields = []
        update_values = []
        
        for field in allowed_fields:
            if field in data:
                if field == 'experience_level':
                    valid_levels = ['entry', 'junior', 'mid', 'senior', 'lead', 'executive']
                    if data[field] not in valid_levels:
                        return jsonify({'error': 'Invalid experience level'}), 400
                
                update_fields.append(f"{field} = ?")
                update_values.append(data[field])
        
        if not update_fields:
            return jsonify({'error': 'No valid fields to update'}), 400
        
        # Add user_id to the end of values for WHERE clause
        update_values.append(session['user_id'])
        
        # Build and execute update query
        query = f"UPDATE users SET {', '.join(update_fields)} WHERE id = ?"
        execute_query(query, update_values)
        
        return jsonify({'message': 'Profile updated successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to update profile', 'details': str(e)}), 500

@auth_bp.route('/dashboard-stats', methods=['GET'])
def get_dashboard_stats():
    """Get dashboard statistics for the user"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        # Get resume count
        resume_count = execute_query(
            "SELECT COUNT(*) as count FROM user_resumes WHERE user_id = ?",
            (session['user_id'],),
            fetch=True
        )
        
        # Get role matches count from latest resume
        role_matches = execute_query(
            """SELECT suggested_roles FROM user_resumes 
               WHERE user_id = ? 
               ORDER BY uploaded_at DESC 
               LIMIT 1""",
            (session['user_id'],),
            fetch=True
        )
        
        resume_count = resume_count[0]['count'] if resume_count else 0
        roles_matched = 0
        
        if role_matches and role_matches[0]['suggested_roles']:
            import json
            try:
                suggested_roles = json.loads(role_matches[0]['suggested_roles'])
                roles_matched = len(suggested_roles) if isinstance(suggested_roles, list) else 0
            except (json.JSONDecodeError, TypeError):
                roles_matched = 0
        
        return jsonify({
            'stats': {
                'resumes_uploaded': resume_count,
                'roles_matched': roles_matched,
                'questions_answered': 0,  # Will be implemented when interview system is ready
                'interview_score': '0%'   # Will be implemented when interview system is ready
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get dashboard stats', 'details': str(e)}), 500

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """Send password reset instructions"""
    try:
        data = request.get_json()
        email = data.get('email', '').strip().lower()
        
        if not email:
            return jsonify({'error': 'Email is required'}), 400
        
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Check if user exists
        user = execute_query(
            "SELECT id, username, email FROM users WHERE email = ?",
            (email,),
            fetch=True
        )
        
        if not user:
            # For security, return success even if user doesn't exist
            return jsonify({
                'message': 'If an account with that email exists, password reset instructions have been sent.'
            }), 200
        
        # In a real application, you would:
        # 1. Generate a secure reset token
        # 2. Store it in the database with expiry
        # 3. Send email with reset link
        
        # For demo purposes, just return success message
        return jsonify({
            'message': 'If an account with that email exists, password reset instructions have been sent.',
            'demo_note': 'This is a demo version. In production, an email would be sent.'
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to process password reset request', 'details': str(e)}), 500

@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """Reset password with token (demo version)"""
    try:
        data = request.get_json()
        email = data.get('email', '').strip().lower()
        new_password = data.get('new_password', '')
        
        if not email or not new_password:
            return jsonify({'error': 'Email and new password are required'}), 400
        
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Validate new password
        is_valid, message = validate_password(new_password)
        if not is_valid:
            return jsonify({'error': message}), 400
        
        # Check if user exists
        user = execute_query(
            "SELECT id FROM users WHERE email = ?",
            (email,),
            fetch=True
        )
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Hash new password and update
        password_hash = generate_password_hash(new_password)
        execute_query(
            "UPDATE users SET password = ? WHERE email = ?",
            (password_hash, email)
        )
        
        return jsonify({
            'message': 'Password has been successfully reset. You can now login with your new password.'
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to reset password', 'details': str(e)}), 500