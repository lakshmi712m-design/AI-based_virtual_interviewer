"""
Live Interview API Blueprint
Handles live video interview sessions with real-time analysis
"""

from flask import Blueprint, request, jsonify, session
from config.database_sqlite import execute_query
import json
import os
import logging
import numpy as np
import glob
import time
from datetime import datetime
from typing import Dict, List

from utils.interview_session import get_interview_manager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def convert_numpy_types(data):
    """Convert numpy types to JSON-serializable Python types"""
    if isinstance(data, np.integer):
        return int(data)
    elif isinstance(data, np.floating):
        return float(data)
    elif isinstance(data, np.ndarray):
        return data.tolist()
    elif isinstance(data, dict):
        return {key: convert_numpy_types(value) for key, value in data.items()}
    elif isinstance(data, list):
        return [convert_numpy_types(item) for item in data]
    else:
        return data

live_interview_bp = Blueprint('live_interview', __name__)

def cleanup_old_media_files(max_age_hours=24):
    """
    Clean up old media files to prevent disk space issues

    Args:
        max_age_hours: Maximum age of files to keep (default: 24 hours)
    """
    try:
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600

        for media_type in ['video', 'audio']:
            media_dir = os.path.join(os.getcwd(), 'media', media_type)
            if not os.path.exists(media_dir):
                continue

            pattern = os.path.join(media_dir, '*')
            files = glob.glob(pattern)

            for file_path in files:
                try:
                    file_age = current_time - os.path.getmtime(file_path)
                    if file_age > max_age_seconds:
                        os.remove(file_path)
                        logger.info(f"Cleaned up old media file: {file_path}")
                except OSError as e:
                    logger.warning(f"Failed to remove old media file {file_path}: {e}")

    except Exception as e:
        logger.error(f"Error during media cleanup: {e}")

@live_interview_bp.route('/start-session', methods=['POST'])
def start_interview_session():
    """
    Start a new live interview session
    """
    try:
        # For testing: if no user_id in session, use default user
        if 'user_id' not in session:
            logger.warning('No user_id in session, using default user for testing')
            # Get first user from database as default
            default_user = execute_query('SELECT id FROM users LIMIT 1', fetch=True)
            if default_user:
                session['user_id'] = default_user[0]['id']
                logger.info(f'Using default user_id: {session["user_id"]}')
            else:
                return jsonify({'error': 'No users in database and not authenticated'}), 401
        
        data = request.get_json()
        role = data.get('role', '')
        duration_minutes = data.get('duration_minutes', 5)

        logger.info(f'Starting interview session - Role: {role}, Duration: {duration_minutes} minutes')
        
        if not role:
            logger.error('No role provided in request')
            return jsonify({'error': 'Role is required'}), 400
        
        # Get questions for the role from database
        logger.info(f'Looking for role: "{role}"')
        role_record = execute_query(
            "SELECT id FROM roles WHERE role_name = ?",
            (role,),
            fetch=True
        )
        
        if not role_record:
            # Log available roles for debugging
            available_roles = execute_query("SELECT role_name FROM roles", fetch=True)
            available_role_names = [r['role_name'] for r in available_roles] if available_roles else []
            logger.error(f'Role "{role}" not found. Available roles: {available_role_names}')
            return jsonify({'error': f'Role "{role}" not found. Available roles: {available_role_names}'}), 404
        
        role_id = role_record[0]['id']
        
        # Calculate approximate number of questions based on duration
        # Assuming 1 minute per question for faster interviews
        estimated_questions = max(1, duration_minutes)

        print(f"📊 QUESTION CALCULATION DEBUG:")
        print(f"📊 Duration: {duration_minutes} minutes")
        print(f"📊 Estimated questions: {estimated_questions}")
        print(f"📊 Formula: max(1, {duration_minutes})")

        # Fetch questions from database
        questions = execute_query(
            """SELECT id, question, answer
               FROM questions
               WHERE role_id = ?
               ORDER BY RANDOM()
               LIMIT ?""",
            (role_id, estimated_questions),
            fetch=True
        )
        
        if not questions:
            return jsonify({'error': 'No questions found for this role'}), 404
        
        # Format questions for interview session
        formatted_questions = []
        for q in questions:
            formatted_questions.append({
                'id': q['id'],
                'question': q['question'],
                'expected_answer': q['answer'],
                'category': 'technical',
                'expected_duration': 120  # 2 minutes default
            })
        
        # Start interview session
        interview_manager = get_interview_manager()
        session_id = interview_manager.start_interview_session(
            user_id=session['user_id'],
            role=role,
            questions=formatted_questions
        )
        
        # Store session in database
        try:
            execute_query(
                """INSERT INTO interview_sessions
                   (user_id, role_id, duration_minutes, questions_asked, started_at, session_id)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (session['user_id'], role_id, duration_minutes, json.dumps(formatted_questions),
                 datetime.now(), session_id)
            )
            logger.info(f"Session {session_id} successfully created in database for user {session['user_id']}")
        except Exception as e:
            logger.error(f"Failed to create session {session_id} in database: {e}")
            return jsonify({'error': f'Failed to create interview session: {str(e)}'}), 500
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'role': role,
            'duration_minutes': duration_minutes,
            'total_questions': len(formatted_questions),
            'first_question': formatted_questions[0] if formatted_questions else None,
            'message': 'Interview session started successfully'
        }), 200
        
    except Exception as e:
        logger.error(f"Error starting interview session: {e}")
        return jsonify({'error': 'Failed to start interview session', 'details': str(e)}), 500

@live_interview_bp.route('/session-status/<session_id>', methods=['GET'])
def get_session_status(session_id):
    """
    Get current interview session status
    """
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        interview_manager = get_interview_manager()
        status = interview_manager.get_session_status(session_id)
        
        if not status:
            return jsonify({'error': 'Session not found'}), 404
        
        # Verify user owns this session
        if status['user_id'] != session['user_id']:
            return jsonify({'error': 'Unauthorized access to session'}), 403
        
        return jsonify({
            'success': True,
            'status': status
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting session status: {e}")
        return jsonify({'error': 'Failed to get session status', 'details': str(e)}), 500

@live_interview_bp.route('/record-response', methods=['POST'])
def record_question_response():
    """
    Start recording response for current question
    """
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        data = request.get_json()
        session_id = data.get('session_id', '')
        question_index = data.get('question_index', 0)
        duration = data.get('duration', 120)  # Default 2 minutes
        
        if not session_id:
            return jsonify({'error': 'Session ID is required'}), 400
        
        interview_manager = get_interview_manager()
        
        # Verify session belongs to user
        status = interview_manager.get_session_status(session_id)
        if not status or status['user_id'] != session['user_id']:
            return jsonify({'error': 'Unauthorized access to session'}), 403
        
        # Start recording
        recording_result = interview_manager.record_question_response(
            session_id, question_index, duration
        )
        
        if 'error' in recording_result:
            return jsonify({
                'success': False,
                'error': recording_result['error']
            }), 400
        
        return jsonify({
            'success': True,
            'recording_info': recording_result,
            'message': 'Response recorded successfully'
        }), 200
        
    except Exception as e:
        logger.error(f"Error recording response: {e}")
        return jsonify({'error': 'Failed to record response', 'details': str(e)}), 500

@live_interview_bp.route('/analyze-response', methods=['POST'])
def analyze_question_response():
    """
    Analyze recorded response for current question
    """
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        data = request.get_json()
        session_id = data.get('session_id', '')
        question_index = data.get('question_index', 0)
        
        if not session_id:
            return jsonify({'error': 'Session ID is required'}), 400
        
        interview_manager = get_interview_manager()
        
        # Verify session belongs to user
        status = interview_manager.get_session_status(session_id)
        if not status or status['user_id'] != session['user_id']:
            return jsonify({'error': 'Unauthorized access to session'}), 403
        
        # Analyze response
        analysis_result = interview_manager.analyze_question_response(
            session_id, question_index
        )
        
        if 'error' in analysis_result:
            return jsonify({
                'success': False,
                'error': analysis_result['error']
            }), 400
        
        return jsonify({
            'success': True,
            'analysis': analysis_result,
            'message': 'Response analyzed successfully'
        }), 200
        
    except Exception as e:
        logger.error(f"Error analyzing response: {e}")
        return jsonify({'error': 'Failed to analyze response', 'details': str(e)}), 500

@live_interview_bp.route('/next-question', methods=['POST'])
def move_to_next_question():
    """
    Move to next question in the interview
    """
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        data = request.get_json()
        session_id = data.get('session_id', '')
        
        if not session_id:
            return jsonify({'error': 'Session ID is required'}), 400
        
        interview_manager = get_interview_manager()
        
        # Get current session status
        status = interview_manager.get_session_status(session_id)
        if not status or status['user_id'] != session['user_id']:
            return jsonify({'error': 'Unauthorized access to session'}), 403
        
        current_index = status['current_question_index']
        next_index = current_index + 1

        print(f"📊 QUESTION NAVIGATION DEBUG:")
        print(f"📊 Session ID: {session_id}")
        print(f"📊 Current question index: {current_index}")
        print(f"📊 Next question index: {next_index}")
        print(f"📊 Total questions: {status['total_questions']}")
        print(f"📊 Will complete? {next_index >= status['total_questions']}")

        # Check if there are more questions
        if next_index >= status['total_questions']:
            print(f"🏁 INTERVIEW COMPLETING: next_index {next_index} >= total_questions {status['total_questions']}")
            return jsonify({
                'success': False,
                'message': 'No more questions available',
                'interview_complete': True
            }), 200
        
        # Update session to next question
        session_obj = interview_manager.active_sessions[session_id]
        session_obj.current_question_index = next_index
        
        # Get next question
        next_question = session_obj.questions[next_index]
        
        return jsonify({
            'success': True,
            'next_question_index': next_index,
            'next_question': {
                'id': next_question.id,
                'question': next_question.question,
                'category': next_question.category,
                'difficulty': next_question.difficulty,
                'expected_duration': next_question.expected_duration
            },
            'remaining_questions': status['total_questions'] - next_index - 1,
            'message': 'Moved to next question'
        }), 200
        
    except Exception as e:
        logger.error(f"Error moving to next question: {e}")
        return jsonify({'error': 'Failed to move to next question', 'details': str(e)}), 500

@live_interview_bp.route('/session-summary/<session_id>', methods=['GET'])
def get_interview_summary(session_id):
    """
    Get complete interview session summary and analysis
    """
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        interview_manager = get_interview_manager()
        
        # Verify session belongs to user
        status = interview_manager.get_session_status(session_id)
        if not status or status['user_id'] != session['user_id']:
            return jsonify({'error': 'Unauthorized access to session'}), 403
        
        # Get complete summary
        summary = interview_manager.get_session_summary(session_id)
        
        if 'error' in summary:
            return jsonify({
                'success': False,
                'error': summary['error']
            }), 400
        
        return jsonify({
            'success': True,
            'summary': summary
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting session summary: {e}")
        return jsonify({'error': 'Failed to get session summary', 'details': str(e)}), 500

@live_interview_bp.route('/analyze-complete-interview', methods=['POST'])
def analyze_complete_interview():
    """
    Analyze all responses from a completed interview with real AI
    """
    print("\n" + "🚀"*50)
    print("📞 ANALYSIS ENDPOINT CALLED!")
    print("🚀"*50)

    try:
        # Clean up old media files to prevent disk space issues
        cleanup_old_media_files(max_age_hours=12)  # Clean files older than 12 hours
        session_id = request.form.get('session_id')
        total_questions = int(request.form.get('total_questions', 0))

        print(f"📋 Session ID: {session_id}")
        print(f"📋 Total questions: {total_questions}")
        
        if not session_id:
            return jsonify({'error': 'Session ID is required'}), 400
            
        if total_questions == 0:
            return jsonify({'error': 'No responses to analyze'}), 400
        
        logger.info(f'Analyzing complete interview for session {session_id} with {total_questions} responses')
        
        # Store uploaded files and analyze each response
        responses_analysis = []
        
        import tempfile
        import os
        
        # Try to import AI analysis modules, use lightweight fallback if they fail
        ai_analysis_available = False
        analysis_type = 'simple_scoring'  # Default to simple scoring

        try:
            from utils.video_analyzer import analyze_interview_video
            from utils.audio_analyzer import analyze_interview_audio
            from utils.answer_analyzer import analyze_interview_answer
            ai_analysis_available = True
            analysis_type = 'full_ai'
            logger.info('✅ AI analysis modules loaded successfully')
            print(f'🎯 REAL AI ANALYSIS STARTING - MODULES IMPORTED SUCCESSFULLY')
            print(f'🔥 DeepFace + Whisper + OpenAI analysis will be used for scoring')

            # Load OpenAI API key from environment
            import os
            openai_api_key = os.getenv('OPENAI_API_KEY')
            if openai_api_key and openai_api_key != 'your_openai_api_key_here':
                print(f'🔑 OpenAI API key loaded for enhanced content analysis')
            else:
                print(f'⚠️ OpenAI API key not configured - using basic content analysis')
        except Exception as e:
            logger.warning(f'❌ AI analysis modules unavailable: {e}')
            logger.info('Trying lightweight analysis fallback')
            print(f'❌ AI ANALYSIS FAILED: {e}')
            print(f'📋 Import error details: {type(e).__name__}: {str(e)}')
            print(f'🔄 SWITCHING TO LIGHTWEIGHT ANALYSIS')
            try:
                from utils.lightweight_video_analyzer import analyze_interview_video_lightweight
                from utils.lightweight_audio_analyzer import analyze_interview_audio_lightweight
                from utils.lightweight_answer_analyzer import analyze_interview_answer_lightweight
                # Alias the lightweight functions to the expected names
                analyze_interview_video = analyze_interview_video_lightweight
                analyze_interview_audio = analyze_interview_audio_lightweight
                analyze_interview_answer = analyze_interview_answer_lightweight
                ai_analysis_available = True  # Lightweight analysis is available
                analysis_type = 'lightweight_ai'
                logger.info('✅ Lightweight analysis modules loaded successfully')
                print(f'✅ LIGHTWEIGHT ANALYSIS AVAILABLE: Using basic analysis modules')
            except Exception as e2:
                logger.error(f'❌ Lightweight analysis also failed: {e2}')
                print(f'❌ LIGHTWEIGHT ANALYSIS FAILED: {e2}')
                print(f'🔄 FALLING BACK TO SIMPLE SCORING - GUARANTEED SCORING FOR WINDOWS')
                ai_analysis_available = False
                analysis_type = 'simple_scoring'

        # Always ensure simple scoring is available as final fallback
        try:
            from utils.simple_scoring import generate_simple_interview_analysis
            print(f'✅ Simple scoring fallback confirmed available')
        except Exception as e3:
            logger.error(f'❌ CRITICAL: Even simple scoring failed: {e3}')
            print(f'❌ CRITICAL ERROR: Simple scoring fallback failed: {e3}')
        
        # If AI analysis is not available, skip detailed processing and use simplified scoring
        if not ai_analysis_available:
            logger.info('Skipping detailed video analysis - using simplified scoring only')
            responses_analysis = [{
                'question_index': i,
                'question_text': request.form.get(f'response_{i}_question', f'Question {i+1}'),
                'duration_seconds': int(request.form.get(f'response_{i}_duration', 120000)) / 1000,
                'note': 'Simplified scoring - AI analysis unavailable'
            } for i in range(total_questions)]
        else:
            # Process each response with AI analysis
            for i in range(total_questions):
                question_key = f'response_{i}_question'
                video_key = f'response_{i}_video'
                duration_key = f'response_{i}_duration'
                
                question_text = request.form.get(question_key, f'Question {i+1}')
                video_file = request.files.get(video_key)
                duration = int(request.form.get(duration_key, 0))
                
                if video_file:
                    # Save file temporarily for analysis
                    print(f"📁 DEBUG: Processing video_file for question {i+1}")
                    print(f"  - video_file object: {type(video_file)}")
                    print(f"  - video_file.filename: {getattr(video_file, 'filename', 'N/A')}")
                    print(f"  - video_file size: {getattr(video_file, 'content_length', 'unknown')} bytes")

                    # Save to media directory instead of temp files
                    media_dir = os.path.join(os.getcwd(), 'media', 'video')
                    os.makedirs(media_dir, exist_ok=True)

                    import time
                    timestamp = int(time.time() * 1000)  # millisecond timestamp
                    video_filename = f"interview_{session_id}_q{i+1}_{timestamp}.webm"
                    temp_video_path = os.path.join(media_dir, video_filename)

                    video_file.save(temp_video_path)

                    # Check the actual file size after saving and validate
                    file_size = os.path.getsize(temp_video_path)
                    print(f"  - Saved video file: {temp_video_path}")
                    print(f"  - Saved file size: {file_size} bytes")

                    # Validate file is not corrupted
                    if file_size == 0:
                        logger.error(f"Video file is empty after saving: {temp_video_path}")
                        responses_analysis.append({
                            'question_index': i,
                            'question_text': question_text,
                            'duration_seconds': duration / 1000,
                            'note': 'Empty video file - recording failed'
                        })
                        continue

                    if file_size < 1000:  # Less than 1KB is suspicious
                        logger.warning(f"Very small video file ({file_size} bytes): {temp_video_path}")
                        # Continue processing but note the issue

                    try:
                        # Analyze video (includes audio extraction)
                        logger.info(f'Analyzing response {i+1}: {question_text}')

                        # Perform AI analysis
                        print(f'🎬 Starting REAL VIDEO ANALYSIS with DeepFace for question {i+1}')
                        video_analysis = analyze_interview_video(temp_video_path)
                        print(f'🎤 Starting REAL AUDIO ANALYSIS with Whisper+Librosa for question {i+1}')
                        audio_analysis = analyze_interview_audio(temp_video_path)
                        print(f'✅ AI Analysis completed for question {i+1}')

                        # Get session info for answer analysis
                        interview_manager = get_interview_manager()
                        session_obj = interview_manager.active_sessions.get(session_id)

                        # Analyze answer content if we have the expected answer
                        answer_analysis = {}
                        if session_obj and i < len(session_obj.questions):
                            question_data = session_obj.questions[i]
                            expected_answer = question_data.expected_answer
                            role = session_obj.role
                            # Get transcribed text from audio analysis
                            transcribed_text = ''
                            if 'speech_quality' in audio_analysis and 'transcription' in audio_analysis['speech_quality']:
                                transcribed_text = audio_analysis['speech_quality']['transcription']

                            if transcribed_text and expected_answer:
                                logger.info(f'Analyzing answer content for question {i+1}')
                                try:
                                    answer_analysis = analyze_interview_answer(
                                        transcribed_text,
                                        expected_answer,
                                        question_text,
                                        role
                                    )
                                    logger.info(f'Answer analysis completed for question {i+1}')
                                except Exception as e:
                                    logger.error(f'Answer analysis failed for question {i+1}: {e}')
                                    answer_analysis = {'error': f'Answer analysis failed: {str(e)}'}
                            else:
                                answer_analysis = {'note': 'No transcription or expected answer available'}

                        response_analysis = {
                            'question_index': i,
                            'question_text': question_text,
                            'duration_seconds': duration / 1000,  # Convert ms to seconds
                            'video_analysis': video_analysis,
                            'audio_analysis': audio_analysis,
                            'answer_analysis': answer_analysis
                        }

                        responses_analysis.append(response_analysis)
                        logger.info(f'Successfully analyzed response {i+1}')

                    except Exception as e:
                        logger.error(f'Error analyzing response {i+1}: {e}')
                        # Add error entry
                        responses_analysis.append({
                            'question_index': i,
                            'question_text': question_text,
                            'error': str(e),
                            'duration_seconds': duration / 1000
                        })

                    finally:
                        # Clean up temp file
                        try:
                            os.unlink(temp_video_path)
                        except:
                            pass
                else:
                    # No video file for this response (question was skipped)
                    logger.info(f'No video file for response {i+1}: {question_text} - question was skipped')
                    responses_analysis.append({
                        'question_index': i,
                        'question_text': question_text,
                        'duration_seconds': duration / 1000,
                        'note': 'Question was not answered (skipped)',
                        'skipped': True
                    })
        
        # Calculate total interview duration from all responses
        print(f"\n=== BACKEND DURATION CALCULATION ===")
        total_duration_seconds = 0
        for i in range(total_questions):
            duration_ms = int(request.form.get(f'response_{i}_duration', 120000))  # Default 2 minutes
            duration_sec = duration_ms / 1000
            total_duration_seconds += duration_sec
            print(f"Question {i+1}: {duration_ms}ms ({duration_sec:.1f}s)")

        print(f"TOTAL DURATION: {total_duration_seconds} seconds ({total_duration_seconds/60:.1f} minutes)")
        print(f"AVERAGE PER QUESTION: {total_duration_seconds/total_questions:.1f} seconds")
        logger.info(f'Total interview duration: {total_duration_seconds} seconds ({total_duration_seconds/60:.1f} minutes)')

        # Determine which analysis to use based on what's available
        valid_responses = [r for r in responses_analysis if 'error' not in r and not r.get('skipped', False)]

        print(f"\n🎯 FINAL SCORING DECISION:")
        print(f"   AI Analysis Available: {ai_analysis_available}")
        print(f"   Analysis Type: {analysis_type}")
        print(f"   Valid Responses: {len(valid_responses)}")
        print(f"   Total Responses: {len(responses_analysis)}")

        if ai_analysis_available and len(valid_responses) > 0:
            # Use AI/lightweight analysis results
            logger.info(f'Using {analysis_type} analysis results')
            print(f'✅ USING {analysis_type.upper()} ANALYSIS FOR SCORING')
            final_report = calculate_overall_performance(responses_analysis)
        else:
            # Use simplified scoring fallback - GUARANTEED to work on Windows
            logger.info('Using simplified scoring due to AI analysis unavailability or failures')
            print(f'✅ USING SIMPLE SCORING FALLBACK - GUARANTEED WINDOWS COMPATIBILITY')
            try:
                from utils.simple_scoring import generate_simple_interview_analysis
                final_report = generate_simple_interview_analysis(session_id, total_questions, len(responses_analysis), int(total_duration_seconds))
                print(f'✅ SIMPLE SCORING COMPLETED SUCCESSFULLY')
            except Exception as scoring_error:
                logger.error(f'CRITICAL: Simple scoring failed: {scoring_error}')
                print(f'❌ CRITICAL: Simple scoring failed: {scoring_error}')
                # Create emergency fallback report
                final_report = {
                    'overall_performance': {
                        'overall_score': 50.0,
                        'overall_rating': 'completed',
                        'strengths': ['Completed interview session'],
                        'improvement_areas': ['Technical analysis could not be performed'],
                        'technical_score': 50.0,
                        'behavioral_score': 50.0,
                        'communication_score': 50.0,
                        'content_accuracy_score': 50.0,
                        'analysis_type': 'emergency_fallback'
                    },
                    'session_info': {
                        'questions_answered': total_questions,
                        'analysis_successful': 0,
                        'emergency_fallback': True
                    }
                }
        
        # Store results in database
        try:
            from datetime import datetime
            execute_query(
                'UPDATE interview_sessions SET completed_at = ? WHERE session_id = ?',
                (datetime.now(), session_id)
            )
        except Exception as e:
            logger.warning(f'Failed to update session completion: {e}')

        # Automatically save performance data to the performance system
        try:
            from app.performance import save_interview_performance
            performance_saved = save_interview_performance(
                session_id=session_id,
                final_report=convert_numpy_types(final_report),
                total_questions=total_questions,
                total_duration_seconds=int(total_duration_seconds) if 'total_duration_seconds' in locals() else None
            )
            logger.info(f'Performance data saved: {performance_saved}')
        except Exception as e:
            logger.warning(f'Failed to save performance data: {e}')

        return jsonify({
            'success': True,
            'final_report': convert_numpy_types(final_report),
            'responses_analyzed': len(responses_analysis),
            'session_id': session_id
        })
        
    except Exception as e:
        logger.error(f"Error analyzing complete interview: {e}")
        return jsonify({'error': 'Failed to analyze interview', 'details': str(e)}), 500

def calculate_overall_performance(responses_analysis):
    """
    Calculate overall performance metrics from all responses
    """
    valid_responses = [r for r in responses_analysis if 'error' not in r]

    print(f"\n🔍 DEBUG: Starting performance calculation with {len(valid_responses)} valid responses")
    for i, response in enumerate(valid_responses):
        print(f"\n📊 DEBUG Response {i+1} structure:")
        print(f"  - Keys: {list(response.keys())}")
        if 'video_analysis' in response:
            print(f"  - Video analysis keys: {list(response['video_analysis'].keys())}")
        if 'audio_analysis' in response:
            print(f"  - Audio analysis keys: {list(response['audio_analysis'].keys())}")
        if 'content_analysis' in response:
            print(f"  - Content analysis keys: {list(response['content_analysis'].keys())}")

    # Check if responses are actually meaningful or just empty click-throughs
    meaningful_responses = []
    for i, response in enumerate(valid_responses):
        video_analysis = response.get('video_analysis', {})
        audio_analysis = response.get('audio_analysis', {})

        print(f"\n🎯 DEBUG Response {i+1} analysis:")
        print(f"  - Video analysis: {video_analysis}")
        print(f"  - Audio analysis: {audio_analysis}")

        # Check if this is an empty/short response
        is_empty_response = False
        if 'overall_metrics' in video_analysis:
            confidence = video_analysis['overall_metrics'].get('confidence_score', 0)
            engagement = video_analysis['overall_metrics'].get('engagement_score', 0)
            print(f"  - Video confidence: {confidence}, engagement: {engagement}")
            if confidence == 0 and engagement == 0:
                is_empty_response = True
                print(f"  - ❌ Marked as empty due to video metrics")

        if 'speech_quality' in audio_analysis:
            duration = audio_analysis['speech_quality'].get('duration_seconds', 0)
            quality = audio_analysis['speech_quality'].get('quality_score', 0)
            transcription = audio_analysis['speech_quality'].get('transcription', '')
            no_speech_prob = audio_analysis['speech_quality'].get('no_speech_prob', 0)
            print(f"  - Audio duration: {duration}s, quality: {quality}")
            print(f"  - Transcription: '{transcription}'")
            print(f"  - No speech probability: {no_speech_prob}")

            # More lenient criteria: Only reject very short responses with very high no-speech probability
            if duration < 5 and no_speech_prob > 0.9:
                is_empty_response = True
                print(f"  - ❌ Marked as empty: very short duration ({duration}s) + very high no_speech_prob ({no_speech_prob})")
            elif duration < 1:  # Only reject extremely short responses (less than 1 second)
                is_empty_response = True
                print(f"  - ❌ Marked as empty: extremely short ({duration}s)")
            else:
                print(f"  - ✅ Audio duration sufficient ({duration}s), keeping response")

        if not is_empty_response:
            meaningful_responses.append(response)
            print(f"  - ✅ Response {i+1} accepted as meaningful")
        else:
            print(f"  - ❌ Response {i+1} filtered out as empty")

    print(f"\n🚨 DEBUG: Found {len(meaningful_responses)} meaningful responses out of {len(valid_responses)} total responses")

    # If no meaningful responses found
    if not meaningful_responses:
        print(f"\n❌ DEBUG: No meaningful responses found - returning zero scores")
        return {
            'overall_performance': {
                'overall_score': 0,
                'overall_rating': 'no_content',
                'strengths': [],
                'improvement_areas': ['Please provide actual responses to questions instead of clicking through quickly'],
                'technical_score': 0,
                'behavioral_score': 0,
                'communication_score': 0,
                'content_accuracy_score': 0,
                'language_analysis': {
                    'languages_detected': [],
                    'non_english_detected': False
                }
            },
            'answer_analysis_summary': {
                'answers_analyzed': 0,
                'avg_answer_accuracy': 0,
                'avg_technical_accuracy': 0,
                'avg_completeness': 0,
                'avg_grammar_score': 0,
                'analysis_enabled': False
            },
            'session_info': {
                'questions_answered': len(responses_analysis),
                'meaningful_responses': 0,
                'analysis_note': 'No meaningful content detected - responses were too short or empty',
                'analysis_successful': 0,
                'detailed_responses': []
            }
        }

    # Use meaningful responses for calculation
    valid_responses = meaningful_responses

    if not valid_responses:
        return {
            'overall_performance': {
                'overall_score': 0,
                'overall_rating': 'incomplete',
                'strengths': ['Interview completed'],
                'improvement_areas': ['Technical analysis could not be performed']
            },
            'session_info': {
                'questions_answered': len(responses_analysis),
                'analysis_successful': 0
            }
        }
    
    # Aggregate scores from all responses
    total_confidence = 0
    total_speech_quality = 0
    total_nervousness = 0
    total_answer_accuracy = 0
    total_technical_accuracy = 0
    total_completeness = 0
    total_grammar_score = 0
    languages_detected = set()
    answer_analyses_count = 0
    responses_with_speech = 0  # Track responses that actually have speech

    for response in valid_responses:
        video_analysis = response.get('video_analysis', {})
        audio_analysis = response.get('audio_analysis', {})
        answer_analysis = response.get('answer_analysis', {})
        
        # Audio metrics (check first to determine if response has speech)
        speech_quality = audio_analysis.get('speech_quality', {})
        has_speech = True
        quality_score = 0

        if 'quality_score' in speech_quality:
            # Use the quality score calculated by the audio analyzer
            quality_score = speech_quality['quality_score']
            total_speech_quality += quality_score
        elif 'avg_log_probability' in speech_quality:
            # Fallback to converting log probability to percentage (higher is better)
            quality_score = min(100, max(0, (speech_quality['avg_log_probability'] + 1) * 50))
            total_speech_quality += quality_score

        # Check if there's no speech detected - be more lenient
        no_speech_prob = speech_quality.get('no_speech_prob', 0)
        transcription = speech_quality.get('transcription', '').strip()

        # Only mark as no speech if VERY confident AND no transcription
        if no_speech_prob > 0.8 and not transcription:
            has_speech = False
        else:
            responses_with_speech += 1

        # Video metrics - only count if there's speech
        if has_speech:
            if 'overall_metrics' in video_analysis:
                total_confidence += video_analysis['overall_metrics'].get('confidence_score', 0)
            elif 'confidence_score' in video_analysis:
                total_confidence += video_analysis['confidence_score']
        else:
            # No speech detected, so video analysis should also be 0
            pass  # Don't add anything to confidence scores
        
        # Handle different audio analysis structures - only if there's speech
        if has_speech:
            if 'audio_features' in audio_analysis:
                audio_features = audio_analysis['audio_features']
                if 'nervousness_score' in audio_features:
                    total_nervousness += audio_features['nervousness_score']
            elif 'voice_features' in audio_analysis:
                voice_features = audio_analysis['voice_features']
                if 'nervousness_score' in voice_features:
                    total_nervousness += voice_features['nervousness_score']
        
        # Answer analysis metrics - only if there's speech
        if has_speech and answer_analysis and 'error' not in answer_analysis:
            answer_analyses_count += 1

            # Overall answer scores
            if 'overall_scores' in answer_analysis:
                overall_scores = answer_analysis['overall_scores']
                total_answer_accuracy += overall_scores.get('total_score', 0)

            # Technical accuracy
            if 'technical_accuracy' in answer_analysis:
                tech_acc = answer_analysis['technical_accuracy']
                total_technical_accuracy += tech_acc.get('accuracy_percentage', 0)

            # Completeness
            if 'completeness' in answer_analysis:
                completeness = answer_analysis['completeness']
                total_completeness += completeness.get('overall_completeness', 0)

            # Grammar quality
            if 'grammar_quality' in answer_analysis:
                grammar = answer_analysis['grammar_quality']
                total_grammar_score += grammar.get('grammar_score', 0)
        
        # Language detection - only if there's speech
        if has_speech and 'language' in speech_quality:
            languages_detected.add(speech_quality['language'])
    
    # Calculate averages based on responses with actual speech
    num_responses = len(valid_responses)
    avg_confidence = total_confidence / responses_with_speech if responses_with_speech > 0 else 0
    avg_speech_quality = total_speech_quality / responses_with_speech if responses_with_speech > 0 else 0
    avg_nervousness = total_nervousness / responses_with_speech if responses_with_speech > 0 else 0
    
    # Calculate answer analysis averages (NEW)
    avg_answer_accuracy = total_answer_accuracy / answer_analyses_count if answer_analyses_count > 0 else 0
    avg_technical_accuracy = total_technical_accuracy / answer_analyses_count if answer_analyses_count > 0 else 0
    avg_completeness = total_completeness / answer_analyses_count if answer_analyses_count > 0 else 0
    avg_grammar_score = total_grammar_score / answer_analyses_count if answer_analyses_count > 0 else 0
    
    # Check for non-English responses
    non_english_detected = bool(languages_detected - {'english', 'en'})
    
    # Enhanced overall score calculation including answer analysis
    technical_score = avg_speech_quality
    behavioral_score = avg_confidence  
    communication_score = max(0, avg_speech_quality - (avg_nervousness * 0.5))
    
    # NEW: Content accuracy score (from answer analysis)
    content_accuracy_score = (avg_answer_accuracy + avg_technical_accuracy + avg_completeness) / 3 if answer_analyses_count > 0 else 50
    
    # Apply language penalty if non-English detected
    if non_english_detected:
        language_penalty = 70  # Significant penalty for non-English
        technical_score = max(0, technical_score - language_penalty)
        communication_score = max(0, communication_score - language_penalty)
    
    # Updated overall score with answer analysis (40% weight on content accuracy!)
    if answer_analyses_count > 0:
        overall_score = (
            content_accuracy_score * 0.40 +  # Answer accuracy is most important
            behavioral_score * 0.25 +        # Confidence and composure  
            technical_score * 0.20 +         # Speech quality
            communication_score * 0.15       # Communication effectiveness
        )
    else:
        # Fallback to original scoring if no answer analysis
        overall_score = (technical_score * 0.4) + (behavioral_score * 0.3) + (communication_score * 0.3)
    
    # Determine rating
    if overall_score >= 90:
        rating = 'excellent'
    elif overall_score >= 80:
        rating = 'good'
    elif overall_score >= 70:
        rating = 'average'
    elif overall_score >= 60:
        rating = 'below average'
    else:
        rating = 'needs improvement'
    
    # Generate insights including answer analysis
    strengths = []
    improvement_areas = []
    
    # Behavioral analysis
    if avg_confidence >= 75:
        strengths.append('Confident presentation and body language')
    elif avg_confidence < 50:
        improvement_areas.append('Work on building confidence and reducing anxiety')
    
    if avg_nervousness < 30:
        strengths.append('Calm and composed demeanor')
    elif avg_nervousness > 60:
        improvement_areas.append('Practice relaxation techniques to reduce nervousness')
    
    # Answer content analysis (NEW)
    if answer_analyses_count > 0:
        if avg_answer_accuracy >= 80:
            strengths.append('Strong technical knowledge and accurate answers')
        elif avg_answer_accuracy < 60:
            improvement_areas.append('Review fundamental concepts and practice technical questions')
        
        if avg_technical_accuracy >= 75:
            strengths.append('Good use of technical terminology and concepts')
        elif avg_technical_accuracy < 50:
            improvement_areas.append('Improve technical vocabulary and concept understanding')
        
        if avg_completeness >= 80:
            strengths.append('Comprehensive and detailed responses')
        elif avg_completeness < 60:
            improvement_areas.append('Provide more complete and detailed answers')
        
        if avg_grammar_score >= 85:
            strengths.append('Excellent grammar and communication clarity')
        elif avg_grammar_score < 70:
            improvement_areas.append('Focus on grammar and sentence structure')
    
    # Communication analysis  
    if non_english_detected:
        improvement_areas.append('Focus on English communication for better assessment')
        improvement_areas.append('Practice technical vocabulary in English')
    
    if avg_speech_quality >= 70:
        strengths.append('Good speech clarity and articulation')
    elif avg_speech_quality < 50:
        improvement_areas.append('Improve speech clarity and pacing')
    
    # Ensure we have some feedback
    if not strengths:
        strengths.append('Completed the interview process')
    if not improvement_areas:
        improvement_areas.append('Continue practicing interview skills')
    
    # Determine analysis type based on available data
    has_video_analysis = any(r.get('video_analysis', {}).get('overall_metrics', {}) for r in valid_responses)
    has_audio_analysis = any(r.get('audio_analysis', {}).get('speech_quality', {}) for r in valid_responses)
    has_answer_analysis = any(r.get('answer_analysis', {}) and 'error' not in r.get('answer_analysis', {}) for r in valid_responses)

    has_ai_analysis = has_video_analysis or has_audio_analysis or has_answer_analysis

    print(f"\n🔍 ANALYSIS TYPE DETECTION:")
    print(f"  Has Video Analysis (DeepFace): {has_video_analysis}")
    print(f"  Has Audio Analysis (Whisper/Librosa): {has_audio_analysis}")
    print(f"  Has Answer Analysis (OpenAI/SentenceTransformer): {has_answer_analysis}")
    print(f"  Overall Has AI Analysis: {has_ai_analysis}")

    analysis_type = 'automated' if has_ai_analysis else 'simplified_scoring'
    print(f"  Final Analysis Type: {analysis_type}")

    # Set a more specific analysis type based on what's available
    if has_video_analysis and has_audio_analysis and has_answer_analysis:
        analysis_type = 'full_ai_analysis'
    elif has_video_analysis and has_audio_analysis:
        analysis_type = 'automated'
    elif has_answer_analysis:
        analysis_type = 'ai_enhanced'
    elif has_ai_analysis:
        analysis_type = 'lightweight_ai'
    else:
        analysis_type = 'simplified_scoring'

    print(f"  Refined Analysis Type: {analysis_type}")

    final_result = {
        'overall_performance': {
            'overall_score': round(overall_score, 1),
            'overall_rating': rating,
            'strengths': strengths,
            'improvement_areas': improvement_areas,
            'technical_score': round(technical_score, 1),
            'behavioral_score': round(behavioral_score, 1),
            'communication_score': round(communication_score, 1),
            'content_accuracy_score': round(content_accuracy_score, 1),  # NEW
            'analysis_type': analysis_type,  # CRITICAL: Set analysis type for proper detection
            'language_analysis': {
                'languages_detected': list(languages_detected),
                'non_english_detected': non_english_detected
            }
        },
        'answer_analysis_summary': {  # NEW section
            'answers_analyzed': answer_analyses_count,
            'avg_answer_accuracy': round(avg_answer_accuracy, 1),
            'avg_technical_accuracy': round(avg_technical_accuracy, 1),
            'avg_completeness': round(avg_completeness, 1),
            'avg_grammar_score': round(avg_grammar_score, 1),
            'analysis_enabled': answer_analyses_count > 0
        },
        'session_info': {
            'questions_answered': len(responses_analysis),
            'analysis_successful': len(valid_responses),
            'detailed_responses': responses_analysis  # Include full analysis data
        }
    }

    # DEBUG: Print final calculated scores
    print("\n" + "🏁"*30)
    print("FINAL INTERVIEW REPORT CALCULATION")
    print("🏁"*30)
    print(f"📊 FINAL SCORES:")
    print(f"  Overall Score: {round(overall_score, 1)}% ({rating})")
    print(f"  Technical Score: {round(technical_score, 1)}%")
    print(f"  Behavioral Score: {round(behavioral_score, 1)}%")
    print(f"  Communication Score: {round(communication_score, 1)}%")
    print(f"  Content Accuracy: {round(content_accuracy_score, 1)}%")
    print(f"\n📈 RAW CALCULATIONS:")
    print(f"  Avg Confidence: {avg_confidence:.1f}%")
    print(f"  Avg Speech Quality: {avg_speech_quality:.1f}%")
    print(f"  Avg Nervousness: {avg_nervousness:.1f}%")
    print(f"  Questions Analyzed: {len(valid_responses)}/{len(responses_analysis)}")
    print(f"\n💡 FEEDBACK:")
    print(f"  Strengths: {len(strengths)} items")
    print(f"  Improvements: {len(improvement_areas)} items")
    print("🏁"*30 + "\n")

    return final_result

@live_interview_bp.route('/process-response', methods=['POST'])
def process_single_response():
    """
    Process a single interview response in real-time for faster analysis
    """
    print(f"\n🚀 REAL-TIME RESPONSE PROCESSING CALLED!")

    try:
        session_id = request.form.get('session_id')
        question_index = int(request.form.get('question_index', -1))
        question_text = request.form.get('question_text', '')
        duration = int(request.form.get('duration', 0))
        video_file = request.files.get('video')

        print(f"📋 Processing response {question_index + 1}: {question_text}")
        print(f"📋 Session ID: {session_id}")
        print(f"📋 Duration: {duration}ms")

        if not session_id or question_index < 0:
            return jsonify({'error': 'Session ID and question index are required'}), 400

        if not video_file:
            print(f"❌ No video file provided for question {question_index + 1}")
            return jsonify({'success': True, 'analysis': {'note': 'No video file - question skipped'}})

        # Try to import AI analysis modules
        try:
            from utils.video_analyzer import analyze_interview_video
            from utils.audio_analyzer import analyze_interview_audio
            from utils.answer_analyzer import analyze_interview_answer
            ai_analysis_available = True
            print(f'✅ AI modules loaded for real-time processing')
        except Exception as e:
            print(f'❌ AI analysis unavailable: {e}')
            try:
                from utils.lightweight_video_analyzer import analyze_interview_video_lightweight
                from utils.lightweight_audio_analyzer import analyze_interview_audio_lightweight
                from utils.lightweight_answer_analyzer import analyze_interview_answer_lightweight
                analyze_interview_video = analyze_interview_video_lightweight
                analyze_interview_audio = analyze_interview_audio_lightweight
                analyze_interview_answer = analyze_interview_answer_lightweight
                ai_analysis_available = True
                print(f'✅ Lightweight analysis loaded for real-time processing')
            except Exception as e2:
                print(f'❌ No analysis modules available: {e2}')
                ai_analysis_available = False

        if not ai_analysis_available:
            return jsonify({
                'success': True,
                'analysis': {
                    'note': 'AI analysis unavailable',
                    'question_index': question_index,
                    'duration_seconds': duration / 1000
                }
            })

        # Save video file to media directory for analysis
        import os
        import time

        # Save to media directory instead of temp files
        media_dir = os.path.join(os.getcwd(), 'media', 'video')
        os.makedirs(media_dir, exist_ok=True)

        timestamp = int(time.time() * 1000)  # millisecond timestamp
        video_filename = f"realtime_{session_id}_q{question_index + 1}_{timestamp}.webm"
        temp_video_path = os.path.join(media_dir, video_filename)

        video_file.save(temp_video_path)

        try:
            print(f'🎬 Starting real-time video analysis for question {question_index + 1}')
            video_analysis = analyze_interview_video(temp_video_path)

            print(f'🎤 Starting real-time audio analysis for question {question_index + 1}')
            audio_analysis = analyze_interview_audio(temp_video_path)

            # Get session info for answer analysis
            interview_manager = get_interview_manager()
            session_obj = interview_manager.active_sessions.get(session_id)

            answer_analysis = {}
            if session_obj and question_index < len(session_obj.questions):
                question_data = session_obj.questions[question_index]
                expected_answer = question_data.expected_answer
                role = session_obj.role

                # Get transcribed text from audio analysis
                transcribed_text = ''
                if 'speech_quality' in audio_analysis and 'transcription' in audio_analysis['speech_quality']:
                    transcribed_text = audio_analysis['speech_quality']['transcription']

                if transcribed_text and expected_answer:
                    try:
                        answer_analysis = analyze_interview_answer(
                            transcribed_text,
                            expected_answer,
                            question_text,
                            role
                        )
                        print(f'✅ Answer analysis completed for question {question_index + 1}')
                    except Exception as e:
                        print(f'❌ Answer analysis failed: {e}')
                        answer_analysis = {'error': f'Answer analysis failed: {str(e)}'}
                else:
                    answer_analysis = {'note': 'No transcription or expected answer available'}

            response_analysis = {
                'question_index': question_index,
                'question_text': question_text,
                'duration_seconds': duration / 1000,
                'video_analysis': video_analysis,
                'audio_analysis': audio_analysis,
                'answer_analysis': answer_analysis,
                'processed_at': datetime.now().isoformat(),
                'processing_type': 'real-time'
            }

            print(f'✅ Real-time analysis completed for question {question_index + 1}')

            return jsonify({
                'success': True,
                'analysis': convert_numpy_types(response_analysis),
                'message': f'Response {question_index + 1} processed successfully'
            })

        except Exception as e:
            print(f'❌ Error in real-time analysis: {e}')
            return jsonify({
                'success': False,
                'error': f'Analysis failed: {str(e)}',
                'analysis': {
                    'question_index': question_index,
                    'question_text': question_text,
                    'duration_seconds': duration / 1000,
                    'error': str(e)
                }
            }), 500

        finally:
            # Clean up temp file
            try:
                os.unlink(temp_video_path)
            except:
                pass

    except Exception as e:
        print(f'❌ Error in process_single_response: {e}')
        return jsonify({'error': 'Failed to process response', 'details': str(e)}), 500

@live_interview_bp.route('/end-session', methods=['POST'])
def end_interview_session():
    """
    End interview session and generate final report
    """
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        data = request.get_json()
        session_id = data.get('session_id', '')
        
        if not session_id:
            return jsonify({'error': 'Session ID is required'}), 400
        
        interview_manager = get_interview_manager()
        
        # Verify session belongs to user
        status = interview_manager.get_session_status(session_id)
        if not status or status['user_id'] != session['user_id']:
            return jsonify({'error': 'Unauthorized access to session'}), 403
        
        # End session and get final report
        final_report = interview_manager.end_interview_session(session_id)
        
        # Update database
        execute_query(
            "UPDATE interview_sessions SET completed_at = ? WHERE session_id = ?",
            (datetime.now(), session_id)
        )
        
        return jsonify({
            'success': True,
            'final_report': final_report,
            'message': 'Interview session completed successfully'
        }), 200
        
    except Exception as e:
        logger.error(f"Error ending interview session: {e}")
        return jsonify({'error': 'Failed to end interview session', 'details': str(e)}), 500

@live_interview_bp.route('/available-roles', methods=['GET'])
def get_available_roles():
    """
    Get all available roles for interviews
    """
    try:
        # Bypass authentication for testing
        logger.info('Getting available roles')
        
        # Get roles with question counts
        roles = execute_query(
            """SELECT r.id, r.role_name, r.description, 
                      COUNT(q.id) as question_count,
                      COUNT(CASE WHEN q.difficulty = 'easy' THEN 1 END) as easy_count,
                      COUNT(CASE WHEN q.difficulty = 'intermediate' THEN 1 END) as intermediate_count,
                      COUNT(CASE WHEN q.difficulty = 'advanced' THEN 1 END) as advanced_count
               FROM roles r 
               LEFT JOIN questions q ON r.id = q.role_id 
               GROUP BY r.id, r.role_name, r.description
               HAVING question_count > 0
               ORDER BY r.role_name""",
            fetch=True
        )
        
        return jsonify({
            'success': True,
            'roles': roles
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting available roles: {e}")
        return jsonify({'error': 'Failed to get available roles', 'details': str(e)}), 500

@live_interview_bp.route('/user-sessions', methods=['GET'])
def get_user_interview_sessions():
    """
    Get all interview sessions for current user
    """
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        
        # Get user's interview sessions
        sessions = execute_query(
            """SELECT is.id, is.session_id, r.role_name,
                      is.started_at, is.completed_at,
                      CASE WHEN is.completed_at IS NOT NULL THEN 'completed' ELSE 'active' END as status
               FROM interview_sessions is
               JOIN roles r ON is.role_id = r.id
               WHERE is.user_id = ?
               ORDER BY is.started_at DESC""",
            (session['user_id'],),
            fetch=True
        )
        
        return jsonify({
            'success': True,
            'sessions': sessions
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting user sessions: {e}")
        return jsonify({'error': 'Failed to get user sessions', 'details': str(e)}), 500

@live_interview_bp.route('/check-silence', methods=['POST'])
def check_silence_warning():
    """
    Check if user has been silent for more than 1 minute during interview
    """
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401

        data = request.get_json()
        session_id = data.get('session_id', '')
        silence_duration_seconds = data.get('silence_duration', 0)

        if not session_id:
            return jsonify({'error': 'Session ID is required'}), 400

        interview_manager = get_interview_manager()

        # Verify session belongs to user
        status = interview_manager.get_session_status(session_id)
        if not status or status['user_id'] != session['user_id']:
            return jsonify({'error': 'Unauthorized access to session'}), 403

        # Check if silence exceeds 1 minute (60 seconds)
        silence_threshold = 60  # seconds
        should_warn = silence_duration_seconds >= silence_threshold

        warning_message = None
        if should_warn:
            if silence_duration_seconds >= 120:  # 2 minutes
                warning_message = "You've been silent for over 2 minutes. Please continue with your answer or move to the next question."
            else:
                warning_message = "You've been silent for over 1 minute. Please continue speaking to complete your response."

        return jsonify({
            'success': True,
            'should_warn': should_warn,
            'silence_duration': silence_duration_seconds,
            'warning_message': warning_message,
            'threshold_seconds': silence_threshold
        }), 200

    except Exception as e:
        logger.error(f"Error checking silence: {e}")
        return jsonify({'error': 'Failed to check silence', 'details': str(e)}), 500

@live_interview_bp.route('/generate-final-report', methods=['POST'])
def generate_final_report():
    """
    Generate final interview report from already-processed real-time responses
    """
    try:
        # For testing: if no user_id in session, use default user
        if 'user_id' not in session:
            logger.warning('No user_id in session, using default user for testing')
            # Get first user from database as default
            default_user = execute_query('SELECT id FROM users LIMIT 1', fetch=True)
            if default_user:
                session['user_id'] = default_user[0]['id']
                logger.info(f'Using default user_id: {session["user_id"]}')
            else:
                return jsonify({'error': 'No users in database and not authenticated'}), 401

        session_id = request.form.get('session_id')
        processed_responses_json = request.form.get('processed_responses', '{}')
        total_questions = int(request.form.get('total_questions', 0))
        total_duration = int(request.form.get('total_duration', 0))

        print(f"\n🎯 GENERATING FINAL REPORT FROM PROCESSED RESPONSES")
        print(f"📋 Session ID: {session_id}")
        print(f"📋 Total questions: {total_questions}")
        print(f"📋 Total duration: {total_duration}ms")

        if not session_id:
            return jsonify({'error': 'Session ID is required'}), 400

        # Parse processed responses
        try:
            processed_responses = json.loads(processed_responses_json)
            print(f"📊 Processed responses parsed: {len(processed_responses)} items")
            print(f"📊 Raw processed_responses_json (first 200 chars): {processed_responses_json[:200]}...")
            print(f"📊 Processed responses keys: {list(processed_responses.keys())}")
        except json.JSONDecodeError as e:
            print(f"❌ Failed to parse processed responses JSON: {e}")
            print(f"❌ Raw JSON (first 200 chars): {processed_responses_json[:200]}...")
            return jsonify({'error': 'Invalid processed responses data'}), 400

        if not processed_responses:
            print(f"⚠️ No processed responses found, falling back to batch processing")
            return jsonify({'error': 'No processed responses available'}), 400

        # Convert processed responses to the format expected by calculate_overall_performance
        responses_analysis = []

        for question_index_str, response_data in processed_responses.items():
            print(f"🔍 Processing question_index_str: {question_index_str}")
            print(f"🔍 response_data keys: {list(response_data.keys()) if isinstance(response_data, dict) else 'Not a dict'}")

            if 'analysis' in response_data and response_data['analysis']:
                analysis = response_data['analysis']
                print(f"🔍 Analysis found for question {question_index_str}")
                print(f"🔍 Analysis keys: {list(analysis.keys()) if isinstance(analysis, dict) else 'Not a dict'}")

                responses_analysis.append({
                    'question_index': int(question_index_str),
                    'question_text': analysis.get('question_text', f'Question {int(question_index_str) + 1}'),
                    'duration_seconds': analysis.get('duration_seconds', 0),
                    'video_analysis': analysis.get('video_analysis', {}),
                    'audio_analysis': analysis.get('audio_analysis', {}),
                    'answer_analysis': analysis.get('answer_analysis', {}),
                    'processed_at': analysis.get('processed_at', ''),
                    'processing_type': 'real-time'
                })
                print(f"✅ Added response for question {question_index_str} to analysis")
            else:
                print(f"❌ No valid analysis found for question {question_index_str}")

        print(f"📊 Converted {len(responses_analysis)} processed responses for final calculation")

        if not responses_analysis:
            print(f"❌ No valid analysis data found in processed responses")
            return jsonify({'error': 'No valid analysis data found'}), 400

        # Calculate final report using existing logic
        final_report = calculate_overall_performance(responses_analysis)

        # Add session metadata
        final_report['session_info']['processing_type'] = 'real-time'
        final_report['session_info']['total_duration_seconds'] = total_duration // 1000
        final_report['session_info']['generation_method'] = 'from_processed_responses'

        # Store results in database
        try:
            execute_query(
                'UPDATE interview_sessions SET completed_at = ? WHERE session_id = ?',
                (datetime.now(), session_id)
            )
        except Exception as e:
            logger.warning(f'Failed to update session completion: {e}')

        # Save performance data
        try:
            from app.performance import save_interview_performance
            performance_saved = save_interview_performance(
                session_id=session_id,
                final_report=convert_numpy_types(final_report),
                total_questions=total_questions,
                total_duration_seconds=total_duration // 1000
            )
            logger.info(f'Performance data saved: {performance_saved}')
        except Exception as e:
            logger.warning(f'Failed to save performance data: {e}')

        print(f"✅ Final report generated successfully from processed responses")
        print(f"📊 Overall score: {final_report['overall_performance']['overall_score']}")

        return jsonify({
            'success': True,
            'final_report': convert_numpy_types(final_report),
            'session_id': session_id,
            'processing_method': 'real-time-aggregated'
        })

    except Exception as e:
        logger.error(f"Error generating final report from processed responses: {e}")
        return jsonify({'error': 'Failed to generate final report', 'details': str(e)}), 500

@live_interview_bp.route('/test-camera', methods=['GET'])
def test_camera_access():
    """
    Test camera access for interview preparation
    """
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401

        import cv2

        # Try to open camera
        cap = cv2.VideoCapture(0)

        if cap.isOpened():
            # Get camera properties
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS)

            cap.release()

            return jsonify({
                'success': True,
                'camera_available': True,
                'camera_info': {
                    'resolution': f"{width}x{height}",
                    'fps': fps
                },
                'message': 'Camera is ready for interview'
            }), 200
        else:
            return jsonify({
                'success': False,
                'camera_available': False,
                'message': 'Camera not accessible'
            }), 200

    except Exception as e:
        logger.error(f"Error testing camera: {e}")
        return jsonify({
            'success': False,
            'camera_available': False,
            'error': str(e)
        }), 200