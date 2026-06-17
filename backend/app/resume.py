from flask import Blueprint, request, jsonify, session
from werkzeug.utils import secure_filename
import os
import json
import time
from utils.pdf_parser import extract_text_from_pdf, extract_skills_from_text
from utils.role_matcher import suggest_roles
from config.database_sqlite import execute_query

resume_bp = Blueprint('resume', __name__)

ALLOWED_EXTENSIONS = {'pdf'}
UPLOAD_FOLDER = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'uploads'))

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@resume_bp.route('/upload', methods=['POST'])
def upload_resume():
    """Upload and process resume"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        if 'resume' not in request.files:
            return jsonify({'error': 'No resume file provided'}), 400
        
        file = request.files['resume']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Only PDF files are allowed'}), 400
        
        # Create upload directory if it doesn't exist
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        
        # Secure filename
        filename = secure_filename(file.filename)
        timestamp = str(int(time.time()))
        filename = f"{session['user_id']}_{timestamp}_{filename}"
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        
        # Save file
        file.save(file_path)
        
        # Extract text from PDF
        print(f"Starting PDF extraction for file: {file_path}")
        extracted_text = extract_text_from_pdf(file_path)
        
        print(f"Extracted text length: {len(extracted_text) if extracted_text else 0}")
        if extracted_text:
            print(f"Sample of extracted text: {extracted_text[:500]}...")
        
        if not extracted_text:
            return jsonify({'error': 'Could not extract text from PDF. Check server logs for details.'}), 400
        
        # Extract skills and analyze resume
        print("Starting skill extraction...")
        skills = extract_skills_from_text(extracted_text)
        print(f"Found skills: {skills}")
        
        print("Starting experience extraction...")
        experience_years = extract_experience_years(extracted_text)
        print(f"Detected experience: {experience_years} years")
        
        # Suggest roles based on resume
        print("Starting role matching...")
        suggested_roles = suggest_roles(skills, experience_years)
        print(f"Suggested roles: {len(suggested_roles)} roles found")
        
        # Save resume info to database including suggested roles
        execute_query(
            """INSERT INTO user_resumes 
               (user_id, filename, file_path, extracted_text, skills, experience_years, suggested_roles) 
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (session['user_id'], file.filename, file_path, 
             extracted_text, json.dumps(skills), experience_years, json.dumps(suggested_roles))
        )
        
        return jsonify({
            'message': 'Resume uploaded and processed successfully',
            'data': {
                'filename': file.filename,
                'skills': skills,
                'experience_years': experience_years,
                'suggested_roles': suggested_roles
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Resume upload failed', 'details': str(e)}), 500

@resume_bp.route('/analysis', methods=['GET'])
def get_resume_analysis():
    """Get user's latest resume analysis"""
    try:
        print(f"Session data: {session}")
        print(f"User ID in session: {'user_id' in session}")

        if 'user_id' not in session:
            print("User not authenticated")
            return jsonify({'error': 'Not authenticated'}), 401

        user_id = session['user_id']
        print(f"Looking for resumes for user_id: {user_id}")

        resume = execute_query(
            """SELECT filename, skills, experience_years, suggested_roles, uploaded_at
               FROM user_resumes
               WHERE user_id = ?
               ORDER BY uploaded_at DESC
               LIMIT 1""",
            (user_id,),
            fetch=True
        )

        # Check if resume exists
        if not resume:
            return jsonify({'error': 'No resume found', 'message': 'Please upload a resume first'}), 404

        resume_data = resume[0]

        try:
            skills = json.loads(resume_data['skills']) if resume_data['skills'] else []
        except:
            skills = []

        try:
            suggested_roles = json.loads(resume_data['suggested_roles']) if resume_data['suggested_roles'] else []
        except:
            suggested_roles = []

        return jsonify({
            'resume': {
                'filename': resume_data['filename'],
                'skills': skills,
                'experience_years': resume_data['experience_years'],
                'uploaded_at': resume_data['uploaded_at'],
                'suggested_roles': suggested_roles
            }
        }), 200

    except Exception as e:
        print(f"Error in get_resume_analysis: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Failed to get resume analysis', 'details': str(e)}), 500

@resume_bp.route('/history', methods=['GET'])
def get_resume_history():
    """Get user's resume upload history"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        resumes = execute_query(
            """SELECT id, filename, experience_years, uploaded_at 
               FROM user_resumes 
               WHERE user_id = ? 
               ORDER BY uploaded_at DESC""",
            (session['user_id'],),
            fetch=True
        )
        
        return jsonify({'resumes': resumes}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get resume history', 'details': str(e)}), 500

def extract_experience_years(text):
    """Extract years of experience from resume text"""
    import re
    
    text_lower = text.lower()
    
    # Check for fresh graduate indicators first - be more specific
    fresh_grad_indicators = [
        'mba candidate', 'pursuing', 'fresh graduate', 'recent graduate', 
        'looking to apply', 'seeking entry', 'entry level', 'new graduate',
        'mba.*pursuing.*2025', 'pursuing.*2025', 'candidate with knowledge'
    ]
    
    for indicator in fresh_grad_indicators:
        if re.search(indicator, text_lower):
            return 0  # Fresh graduate
    
    # Common patterns for explicit experience
    patterns = [
        r'(\d+)\+?\s*years?\s*of\s*experience',
        r'(\d+)\+?\s*years?\s*experience',
        r'experience:\s*(\d+)\+?\s*years?',
        r'(\d+)\+?\s*yrs?\s*experience',
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, text_lower)
        if matches:
            return max(int(match) for match in matches)
    
    # Check for internship patterns (indicates less than 1 year)
    internship_keywords = ['intern', 'internship', 'trainee', 'apprentice', 'co-op']
    internship_count = sum(1 for keyword in internship_keywords if keyword in text_lower)
    
    if internship_count > 0:
        return 0  # Internship experience (less than 1 year)
    
    # If no explicit experience mentioned, try to estimate from job history
    # Look for various job roles
    job_keywords = [
        'analyst', 'associate', 'assistant', 'coordinator', 'specialist',
        'manager', 'lead', 'senior', 'junior', 'executive',
        'engineer', 'developer', 'programmer', 'consultant'
    ]
    
    job_count = sum(1 for keyword in job_keywords if keyword in text_lower)
    
    # Be more conservative with experience estimation
    if job_count >= 4:
        return 3  # Multiple roles might indicate 3+ years
    elif job_count >= 2:
        return 1  # A couple roles might indicate 1-2 years
    elif job_count >= 1:
        return 0  # Single role might be entry level
    
    return 0  # No clear experience indicators

@resume_bp.route('/debug', methods=['GET'])
def debug_latest_resume():
    """Debug endpoint to see what was extracted from the latest resume"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        resume = execute_query(
            """SELECT filename, extracted_text, skills, experience_years, uploaded_at 
               FROM user_resumes 
               WHERE user_id = ? 
               ORDER BY uploaded_at DESC 
               LIMIT 1""",
            (session['user_id'],),
            fetch=True
        )
        
        if not resume:
            return jsonify({'error': 'No resume found'}), 404
        
        resume_data = resume[0]
        skills = json.loads(resume_data['skills']) if resume_data['skills'] else []
        
        return jsonify({
            'debug_info': {
                'filename': resume_data['filename'],
                'extracted_text': resume_data['extracted_text'][:1000] + '...' if len(resume_data['extracted_text']) > 1000 else resume_data['extracted_text'],
                'extracted_text_length': len(resume_data['extracted_text']),
                'skills_found': skills,
                'skills_count': len(skills),
                'experience_years': resume_data['experience_years'],
                'uploaded_at': resume_data['uploaded_at']
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Debug failed', 'details': str(e)}), 500

@resume_bp.route('/clear-cache', methods=['DELETE'])
def clear_resume_cache():
    """Clear all resume data for current user"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        # Delete all resumes for this user
        execute_query(
            "DELETE FROM user_resumes WHERE user_id = ?",
            (session['user_id'],)
        )
        
        # Also clear any interview sessions
        execute_query(
            "DELETE FROM interview_sessions WHERE user_id = ?",
            (session['user_id'],)
        )
        
        return jsonify({'message': 'All user data cleared successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to clear cache', 'details': str(e)}), 500

