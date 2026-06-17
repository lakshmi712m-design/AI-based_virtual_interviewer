from flask import Blueprint, request, jsonify, session
from config.database_sqlite import execute_query
import json
import random

questions_bp = Blueprint('questions', __name__)

@questions_bp.route('/roles', methods=['GET'])
def get_roles():
    """Get all available roles"""
    try:
        roles = execute_query(
            "SELECT id, role_name, description FROM roles ORDER BY role_name",
            fetch=True
        )
        
        return jsonify({'roles': roles}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get roles', 'details': str(e)}), 500

@questions_bp.route('/by-role', methods=['POST'])
def get_questions_by_role():
    """Get questions for a specific role and difficulty"""
    try:
        # Temporarily remove authentication requirement for testing
        # if 'user_id' not in session:
        #     return jsonify({'error': 'Not authenticated'}), 401
        
        data = request.get_json()
        
        if not data.get('role_id') or not data.get('difficulty'):
            return jsonify({'error': 'Role ID and difficulty are required'}), 400
        
        role_id = data['role_id']
        difficulty = data['difficulty']
        limit = data.get('limit', 10)  # Default to 10 questions
        
        # Validate difficulty
        if difficulty not in ['easy', 'intermediate', 'advanced']:
            return jsonify({'error': 'Invalid difficulty level'}), 400
        
        # Get questions
        questions = execute_query(
            """SELECT id, question, answer FROM questions
               WHERE role_id = ? AND difficulty = ?
               ORDER BY RANDOM()
               LIMIT ?""",
            (role_id, difficulty, limit),
            fetch=True
        )
        
        if not questions:
            return jsonify({'error': 'No questions found for this role and difficulty'}), 404
        
        # Get role information
        role = execute_query(
            "SELECT role_name, description FROM roles WHERE id = ?",
            (role_id,),
            fetch=True
        )
        
        # Create interview session (temporarily disabled for testing)
        # question_ids = [q['id'] for q in questions]
        # execute_query(
        #     """INSERT INTO interview_sessions
        #        (user_id, role_id, difficulty, questions_asked)
        #        VALUES (?, ?, ?, ?)""",
        #     (session['user_id'], role_id, difficulty, json.dumps(question_ids))
        # )
        
        return jsonify({
            'role': role[0] if role else None,
            'difficulty': difficulty,
            'questions': questions,
            'total_questions': len(questions)
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get questions', 'details': str(e)}), 500

@questions_bp.route('/add', methods=['POST'])
def add_question():
    """Add a new question (Admin function)"""
    try:
        data = request.get_json()
        
        required_fields = ['role_id', 'difficulty', 'question', 'answer']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        role_id = data['role_id']
        difficulty = data['difficulty']
        question = data['question']
        answer = data['answer']
        
        # Validate difficulty
        if difficulty not in ['easy', 'intermediate', 'advanced']:
            return jsonify({'error': 'Invalid difficulty level'}), 400
        
        # Verify role exists
        role = execute_query(
            "SELECT id FROM roles WHERE id = ?",
            (role_id,),
            fetch=True
        )
        
        if not role:
            return jsonify({'error': 'Role not found'}), 404
        
        # Add question
        execute_query(
            """INSERT INTO questions (role_id, difficulty, question, answer) 
               VALUES (?, ?, ?, ?)""",
            (role_id, difficulty, question, answer)
        )
        
        return jsonify({'message': 'Question added successfully'}), 201
        
    except Exception as e:
        return jsonify({'error': 'Failed to add question', 'details': str(e)}), 500

@questions_bp.route('/roles/add', methods=['POST'])
def add_role():
    """Add a new role (Admin function)"""
    try:
        data = request.get_json()
        
        if not data.get('role_name'):
            return jsonify({'error': 'Role name is required'}), 400
        
        role_name = data['role_name']
        description = data.get('description', '')
        
        # Check if role already exists
        existing_role = execute_query(
            "SELECT id FROM roles WHERE role_name = ?",
            (role_name,),
            fetch=True
        )
        
        if existing_role:
            return jsonify({'error': 'Role already exists'}), 409
        
        # Add role
        execute_query(
            "INSERT INTO roles (role_name, description) VALUES (?, ?)",
            (role_name, description)
        )
        
        return jsonify({'message': 'Role added successfully'}), 201
        
    except Exception as e:
        return jsonify({'error': 'Failed to add role', 'details': str(e)}), 500

@questions_bp.route('/session/complete', methods=['POST'])
def complete_session():
    """Mark interview session as completed"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        data = request.get_json()
        session_id = data.get('session_id')
        
        if not session_id:
            return jsonify({'error': 'Session ID is required'}), 400
        
        # Update session
        execute_query(
            """UPDATE interview_sessions 
               SET completed_at = CURRENT_TIMESTAMP 
               WHERE id = ? AND user_id = ?""",
            (session_id, session['user_id'])
        )
        
        return jsonify({'message': 'Session completed successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to complete session', 'details': str(e)}), 500

@questions_bp.route('/sessions', methods=['GET'])
def get_user_sessions():
    """Get user's interview session history"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        sessions = execute_query(
            """SELECT s.id, s.difficulty, s.started_at, s.completed_at, 
                      r.role_name, r.description,
                      JSON_LENGTH(s.questions_asked) as question_count
               FROM interview_sessions s
               JOIN roles r ON s.role_id = r.id
               WHERE s.user_id = ?
               ORDER BY s.started_at DESC""",
            (session['user_id'],),
            fetch=True
        )
        
        return jsonify({'sessions': sessions}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get sessions', 'details': str(e)}), 500