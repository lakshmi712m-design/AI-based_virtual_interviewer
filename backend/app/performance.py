from flask import Blueprint, request, jsonify, session
from config.database_sqlite import execute_query
import json
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any
import logging
from utils.ai_data_manager import ai_data_manager

logger = logging.getLogger(__name__)

performance_bp = Blueprint('performance', __name__)

def convert_numpy_types(data: Any) -> Any:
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

def extract_performance_insights(performance_data: Dict) -> List[str]:
    """
    Extract key insights from AI analysis performance data
    """
    insights = []

    try:
        # Extract insights from video analysis
        if 'responses_analysis' in performance_data:
            for response in performance_data['responses_analysis']:
                if 'video_analysis' in response:
                    video_data = response['video_analysis']
                    if 'overall_metrics' in video_data:
                        metrics = video_data['overall_metrics']
                        if metrics.get('confidence_score', 0) < 60:
                            insights.append('Low confidence detected in video analysis')
                        if metrics.get('engagement_score', 0) < 60:
                            insights.append('Engagement could be improved based on facial analysis')

                if 'audio_analysis' in response:
                    audio_data = response['audio_analysis']
                    if 'speech_quality' in audio_data:
                        speech = audio_data['speech_quality']
                        if speech.get('avg_log_probability', 0) < -0.5:
                            insights.append('Speech clarity needs improvement based on audio analysis')

                if 'answer_analysis' in response:
                    answer_data = response['answer_analysis']
                    if answer_data.get('accuracy_score', 0) < 60:
                        insights.append('Answer accuracy could be enhanced based on content analysis')

    except Exception as e:
        logger.warning(f'Error extracting insights: {e}')

    return insights

def calculate_avg_confidence(responses_analysis: List[Dict]) -> float:
    """Calculate average confidence score from video analysis"""
    confidence_scores = []
    for response in responses_analysis:
        video_analysis = response.get('video_analysis', {})
        overall_metrics = video_analysis.get('overall_metrics', {})
        if 'confidence_score' in overall_metrics:
            confidence_scores.append(overall_metrics['confidence_score'])
    return sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0

def calculate_avg_engagement(responses_analysis: List[Dict]) -> float:
    """Calculate average engagement score from video analysis"""
    engagement_scores = []
    for response in responses_analysis:
        video_analysis = response.get('video_analysis', {})
        overall_metrics = video_analysis.get('overall_metrics', {})
        if 'engagement_score' in overall_metrics:
            engagement_scores.append(overall_metrics['engagement_score'])
    return sum(engagement_scores) / len(engagement_scores) if engagement_scores else 0.0

def calculate_avg_speech_quality(responses_analysis: List[Dict]) -> float:
    """Calculate average speech quality from audio analysis"""
    quality_scores = []
    for response in responses_analysis:
        audio_analysis = response.get('audio_analysis', {})
        speech_quality = audio_analysis.get('speech_quality', {})
        if 'quality_score' in speech_quality:
            quality_scores.append(speech_quality['quality_score'])
    return sum(quality_scores) / len(quality_scores) if quality_scores else 0.0

def calculate_avg_video_quality(responses_analysis: List[Dict]) -> float:
    """Calculate average video quality from video analysis"""
    quality_scores = []
    for response in responses_analysis:
        video_analysis = response.get('video_analysis', {})
        overall_metrics = video_analysis.get('overall_metrics', {})
        if 'video_quality_score' in overall_metrics:
            quality_scores.append(overall_metrics['video_quality_score'])
    return sum(quality_scores) / len(quality_scores) if quality_scores else 0.0

def calculate_avg_nervousness(responses_analysis: List[Dict]) -> float:
    """Calculate average nervousness level from audio analysis"""
    nervousness_scores = []
    for response in responses_analysis:
        audio_analysis = response.get('audio_analysis', {})
        voice_analysis = audio_analysis.get('voice_analysis', {})
        if 'nervousness_score' in voice_analysis:
            nervousness_scores.append(voice_analysis['nervousness_score'])
    return sum(nervousness_scores) / len(nervousness_scores) if nervousness_scores else 0.0

def calculate_avg_professionalism(responses_analysis: List[Dict]) -> float:
    """Calculate average professionalism score from video analysis"""
    professionalism_scores = []
    for response in responses_analysis:
        video_analysis = response.get('video_analysis', {})
        overall_metrics = video_analysis.get('overall_metrics', {})
        if 'professionalism_score' in overall_metrics:
            professionalism_scores.append(overall_metrics['professionalism_score'])
    return sum(professionalism_scores) / len(professionalism_scores) if professionalism_scores else 0.0

def calculate_avg_words_per_minute(responses_analysis: List[Dict]) -> float:
    """Calculate average words per minute from audio analysis"""
    wpm_scores = []
    for response in responses_analysis:
        audio_analysis = response.get('audio_analysis', {})
        speech_quality = audio_analysis.get('speech_quality', {})
        if 'words_per_minute' in speech_quality:
            wpm_scores.append(speech_quality['words_per_minute'])
    return sum(wpm_scores) / len(wpm_scores) if wpm_scores else 0.0

def extract_dominant_emotions(responses_analysis: List[Dict]) -> List[str]:
    """Extract dominant emotions from video analysis"""
    emotions = []
    for response in responses_analysis:
        video_analysis = response.get('video_analysis', {})
        emotion_analysis = video_analysis.get('emotion_analysis', {})
        if 'dominant_emotion' in emotion_analysis:
            emotions.append(emotion_analysis['dominant_emotion'])
    return emotions

@performance_bp.route('/save-interview', methods=['POST'])
def save_interview_results():
    """Save interview results to database"""
    try:
        data = request.get_json()

        # Extract interview data
        role_name = data.get('role')
        duration_seconds = data.get('duration_seconds')
        questions_answered = data.get('questions_answered', 0)
        scores = data.get('scores', {})
        performance_data = data.get('performance_data', {})

        # Get role ID
        role_result = execute_query(
            "SELECT id FROM roles WHERE role_name = ?",
            (role_name,),
            fetch=True
        )

        if not role_result:
            return jsonify({'error': 'Role not found'}), 404

        role_id = role_result[0]['id']

        # Create interview session record
        execute_query(
            """INSERT INTO interview_sessions
               (user_id, role_id, difficulty, duration_seconds, questions_answered,
                overall_score, technical_score, behavioral_score, communication_score,
                content_accuracy_score, overall_rating, analysis_type, performance_data,
                completed_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))""",
            (
                1,  # Temporary user_id for testing
                role_id,
                'intermediate',
                duration_seconds,
                questions_answered,
                scores.get('overall_score'),
                scores.get('technical_score'),
                scores.get('behavioral_score'),
                scores.get('communication_score'),
                scores.get('content_accuracy_score'),
                scores.get('overall_rating'),
                scores.get('analysis_type', 'simplified_scoring'),
                json.dumps(convert_numpy_types(performance_data))
            )
        )

        # Get the last inserted session ID
        session_id_result = execute_query(
            "SELECT LAST_INSERT_ID() as session_id",
            fetch=True
        )
        session_id = session_id_result[0]['session_id'] if session_id_result else None

        return jsonify({
            'success': True,
            'session_id': session_id,
            'message': 'Interview results saved successfully'
        }), 200

    except Exception as e:
        return jsonify({'error': 'Failed to save interview results', 'details': str(e)}), 500

@performance_bp.route('/statistics', methods=['GET'])
def get_performance_statistics():
    """Get comprehensive performance statistics"""
    try:
        # Get user_id from session or default to 1 for testing
        user_id = session.get('user_id', 1)

        # Get overall statistics from both sources
        overall_stats = execute_query(
            """SELECT
                COUNT(*) as total_interviews,
                AVG(overall_score) as avg_overall_score,
                AVG(technical_score) as avg_technical_score,
                AVG(behavioral_score) as avg_behavioral_score,
                AVG(communication_score) as avg_communication_score,
                AVG(content_accuracy_score) as avg_content_accuracy_score,
                AVG(duration_seconds) as avg_duration,
                MAX(overall_score) as best_score,
                MIN(overall_score) as lowest_score
               FROM interview_sessions
               WHERE user_id = ? AND completed_at IS NOT NULL
                 AND duration_seconds IS NOT NULL AND duration_seconds > 0""",
            (user_id,),
            fetch=True
        )

        # Get enhanced statistics from interview_sessions table with AI analysis
        enhanced_stats = execute_query(
            """SELECT
                COUNT(CASE WHEN has_detailed_analysis = 1 THEN 1 END) as detailed_interviews,
                AVG(confidence_score) as avg_confidence,
                AVG(engagement_score) as avg_engagement,
                AVG(nervousness_level) as avg_nervousness,
                AVG(avg_words_per_minute) as overall_wpm,
                AVG(speech_quality_score) as avg_speech_quality,
                AVG(video_quality_score) as avg_video_quality,
                AVG(professionalism_score) as avg_professionalism
               FROM interview_sessions
               WHERE user_id = ? AND completed_at IS NOT NULL""",
            (user_id,),
            fetch=True
        )

        # Get performance by role
        role_performance = execute_query(
            """SELECT
                r.role_name,
                COUNT(s.id) as interview_count,
                AVG(s.overall_score) as avg_score,
                MAX(s.overall_score) as best_score,
                AVG(s.duration_seconds) as avg_duration
               FROM interview_sessions s
               JOIN roles r ON s.role_id = r.id
               WHERE s.user_id = ? AND s.completed_at IS NOT NULL
                 AND s.duration_seconds IS NOT NULL AND s.duration_seconds > 0
               GROUP BY r.id, r.role_name
               ORDER BY avg_score DESC""",
            (user_id,),
            fetch=True
        )

        # Get recent performance trend (last 30 days)
        performance_trend = execute_query(
            """SELECT
                DATE(completed_at) as date,
                AVG(overall_score) as avg_score,
                AVG(confidence_score) as avg_confidence,
                AVG(engagement_score) as avg_engagement,
                AVG(nervousness_level) as avg_nervousness,
                COUNT(*) as interview_count
               FROM interview_sessions
               WHERE user_id = ?
                 AND completed_at >= datetime("now", "-30 days")
                 AND completed_at IS NOT NULL
                 AND has_detailed_analysis = 1
                 AND analysis_status = 'completed'
               GROUP BY DATE(completed_at)
               ORDER BY date ASC""",
            (user_id,),
            fetch=True
        )

        # Get score distribution
        score_distribution = execute_query(
            """SELECT
                CASE
                    WHEN overall_score >= 90 THEN 'Excellent (90-100%%)'
                    WHEN overall_score >= 80 THEN 'Good (80-89%%)'
                    WHEN overall_score >= 70 THEN 'Average (70-79%%)'
                    WHEN overall_score >= 60 THEN 'Below Average (60-69%%)'
                    WHEN overall_score > 0 THEN 'Needs Improvement (1-59%%)'
                    ELSE 'Insufficient (0%%)'
                END as score_range,
                COUNT(*) as count
               FROM interview_sessions
               WHERE user_id = ? AND completed_at IS NOT NULL
               GROUP BY score_range
               ORDER BY MIN(overall_score) DESC""",
            (user_id,),
            fetch=True
        )

        # Get recent interviews
        recent_interviews = execute_query(
            """SELECT
                r.role_name,
                s.overall_score,
                s.overall_rating,
                s.duration_seconds,
                s.questions_answered,
                s.completed_at
               FROM interview_sessions s
               JOIN roles r ON s.role_id = r.id
               WHERE s.user_id = ? AND s.completed_at IS NOT NULL
               ORDER BY s.completed_at DESC
               LIMIT 10""",
            (user_id,),
            fetch=True
        )

        # Combine statistics
        stats_data = overall_stats[0] if overall_stats else {}
        if enhanced_stats and enhanced_stats[0]:
            stats_data.update(enhanced_stats[0])

        return jsonify({
            'overall_stats': stats_data,
            'role_performance': role_performance or [],
            'performance_trend': performance_trend or [],
            'score_distribution': score_distribution or [],
            'recent_interviews': recent_interviews or [],
            'ai_analysis_available': bool(enhanced_stats and enhanced_stats[0]['detailed_interviews'] > 0)
        }), 200

    except Exception as e:
        return jsonify({'error': 'Failed to get performance statistics', 'details': str(e)}), 500

@performance_bp.route('/detailed-scores', methods=['GET'])
def get_detailed_scores():
    """Get detailed score breakdown for charts"""
    try:
        # Get user_id from session or default to 1 for testing
        user_id = session.get('user_id', 1)

        # Get detailed score breakdown - ONLY sessions with real AI analysis
        detailed_scores = execute_query(
            """SELECT
                s.completed_at,
                r.role_name,
                s.technical_score,
                s.behavioral_score,
                s.communication_score,
                s.content_accuracy_score,
                s.overall_score,
                s.analysis_type,
                s.confidence_score,
                s.engagement_score,
                s.nervousness_level,
                s.avg_words_per_minute,
                s.speech_quality_score,
                s.video_quality_score,
                s.professionalism_score,
                s.has_detailed_analysis,
                s.analysis_status
               FROM interview_sessions s
               JOIN roles r ON s.role_id = r.id
               WHERE s.user_id = ?
                 AND s.completed_at IS NOT NULL
                 AND s.completed_at >= datetime("now", "-90 days")
                 AND s.has_detailed_analysis = 1
                 AND s.analysis_status = 'completed'
               ORDER BY s.completed_at ASC""",
            (user_id,),
            fetch=True
        )

        # Get additional AI insights
        ai_insights = ai_data_manager.get_user_performance_data(user_id, 90)

        return jsonify({
            'detailed_scores': detailed_scores or [],
            'ai_insights': ai_insights or []
        }), 200

    except Exception as e:
        return jsonify({'error': 'Failed to get detailed scores', 'details': str(e)}), 500

@performance_bp.route('/improvement-suggestions', methods=['GET'])
def get_improvement_suggestions():
    """Get personalized improvement suggestions based on performance"""
    try:
        # Get user_id from session or default to 1 for testing
        user_id = session.get('user_id', 1)

        # Get average scores ONLY from sessions with real AI analysis
        category_scores = execute_query(
            """SELECT
                AVG(technical_score) as avg_technical,
                AVG(behavioral_score) as avg_behavioral,
                AVG(communication_score) as avg_communication,
                AVG(content_accuracy_score) as avg_content_accuracy,
                AVG(confidence_score) as avg_confidence,
                AVG(engagement_score) as avg_engagement,
                AVG(nervousness_level) as avg_nervousness,
                AVG(speech_quality_score) as avg_speech_quality,
                COUNT(*) as total_interviews,
                analysis_type
               FROM interview_sessions
               WHERE user_id = ?
                 AND completed_at IS NOT NULL
                 AND completed_at >= datetime("now", "-30 days")
                 AND has_detailed_analysis = 1
                 AND analysis_status = 'completed'""",
            (user_id,),
            fetch=True
        )

        suggestions = []

        if category_scores and category_scores[0]['total_interviews'] > 0:
            scores = category_scores[0]

            # Generate AI-powered suggestions based on real analysis metrics
            ai_insights = []

            # Analyze confidence levels
            if scores['avg_confidence'] is not None and scores['avg_confidence'] < 60:
                ai_insights.append('Low confidence detected from DeepFace facial analysis')

            # Analyze nervousness levels
            if scores['avg_nervousness'] is not None and scores['avg_nervousness'] > 70:
                ai_insights.append('High nervousness detected from Librosa audio analysis')

            # Analyze speech quality
            if scores['avg_speech_quality'] is not None and scores['avg_speech_quality'] < 60:
                ai_insights.append('Speech clarity issues detected from Whisper analysis')

            # Analyze engagement
            if scores['avg_engagement'] is not None and scores['avg_engagement'] < 60:
                ai_insights.append('Low engagement detected from facial expression analysis')

            # Generate suggestions based on AI analysis results
            if scores['avg_technical'] and scores['avg_technical'] < 60:
                tech_suggestion = 'Focus on strengthening your technical knowledge. Review fundamental concepts and practice coding problems.'
                # Add AI-specific insights if available
                if any('speech' in insight.lower() for insight in ai_insights):
                    tech_suggestion = 'Whisper analysis shows unclear technical explanations - practice explaining concepts more slowly and clearly.'
                suggestions.append({
                    'category': 'Technical Skills',
                    'priority': 'high',
                    'suggestion': tech_suggestion,
                    'score': round(scores['avg_technical'], 1)
                })

            if scores['avg_behavioral'] and scores['avg_behavioral'] < 60:
                behavioral_suggestion = 'Work on your confidence and composure during interviews. Practice common behavioral questions.'
                # Add AI-specific insights if available
                if any('confidence' in insight.lower() for insight in ai_insights):
                    behavioral_suggestion = 'DeepFace analysis shows low confidence levels - practice maintaining eye contact and confident posture.'
                elif any('nervousness' in insight.lower() for insight in ai_insights):
                    behavioral_suggestion = 'Librosa audio analysis detected nervousness - practice breathing exercises and relaxation techniques.'
                suggestions.append({
                    'category': 'Behavioral Skills',
                    'priority': 'high',
                    'suggestion': behavioral_suggestion,
                    'score': round(scores['avg_behavioral'], 1)
                })

            if scores['avg_communication'] and scores['avg_communication'] < 60:
                comm_suggestion = 'Improve your communication clarity. Practice explaining concepts in simple terms.'
                # Add AI-specific insights if available
                if any('speech' in insight.lower() for insight in ai_insights):
                    comm_suggestion = 'Whisper speech analysis shows unclear pronunciation - practice speaking more slowly and enunciating clearly.'
                suggestions.append({
                    'category': 'Communication',
                    'priority': 'medium',
                    'suggestion': comm_suggestion,
                    'score': round(scores['avg_communication'], 1)
                })

            if scores['avg_content_accuracy'] and scores['avg_content_accuracy'] < 60:
                content_suggestion = 'Focus on providing more accurate and complete answers. Take time to understand questions fully.'
                # Add AI-specific insights if available
                if any('engagement' in insight.lower() for insight in ai_insights):
                    content_suggestion = 'DeepFace analysis shows low engagement - work on showing more enthusiasm and interest in your responses.'
                suggestions.append({
                    'category': 'Content Accuracy',
                    'priority': 'high',
                    'suggestion': content_suggestion,
                    'score': round(scores['avg_content_accuracy'], 1)
                })

        # Add suggestions if no real AI analysis is available
        if not suggestions:
            if not category_scores or category_scores[0]['total_interviews'] == 0:
                suggestions.append({
                    'category': 'AI Analysis',
                    'priority': 'high',
                    'suggestion': 'Complete more interviews with real AI analysis (Whisper, Librosa, DeepFace) to get personalized improvement suggestions.',
                    'score': None
                })
            else:
                suggestions.append({
                    'category': 'Performance',
                    'priority': 'low',
                    'suggestion': 'Your performance is good across all areas based on AI analysis. Keep practicing to maintain consistency.',
                    'score': None
                })

        return jsonify({
            'suggestions': suggestions,
            'analysis_period': '30 days'
        }), 200

    except Exception as e:
        return jsonify({'error': 'Failed to get improvement suggestions', 'details': str(e)}), 500

@performance_bp.route('/ai-analysis/<session_id>', methods=['GET'])
def get_session_ai_analysis(session_id: str):
    """Get comprehensive AI analysis results for a specific session"""
    try:
        # Get user_id from session for security
        user_id = session.get('user_id', 1)

        # Verify session belongs to user
        session_check = execute_query(
            "SELECT user_id FROM interview_sessions WHERE session_id = ?",
            (session_id,),
            fetch=True
        )

        if not session_check or session_check[0]['user_id'] != user_id:
            return jsonify({'error': 'Unauthorized access to session'}), 403

        # Get comprehensive AI analysis
        analysis_data = ai_data_manager.get_detailed_session_analysis(session_id)

        return jsonify({
            'success': True,
            'session_id': session_id,
            'analysis_data': analysis_data
        }), 200

    except Exception as e:
        logger.error(f"Error getting AI analysis for session {session_id}: {e}")
        return jsonify({'error': 'Failed to get AI analysis', 'details': str(e)}), 500

@performance_bp.route('/user-trends/<int:user_id>', methods=['GET'])
def get_user_performance_trends(user_id: int):
    """Get detailed performance trends with AI analysis"""
    try:
        # Security check - ensure user can only access their own data
        if session.get('user_id', 1) != user_id:
            return jsonify({'error': 'Unauthorized access'}), 403

        # Get comprehensive performance data
        performance_data = ai_data_manager.get_user_performance_data(user_id, 180)  # 6 months

        # Group data by time periods
        trends = {
            'confidence_trends': [],
            'nervousness_trends': [],
            'speech_quality_trends': [],
            'engagement_trends': [],
            'technical_progress': [],
            'communication_progress': []
        }

        for record in performance_data:
            date_str = record.get('analysis_completed_at', '').split(' ')[0]  # Extract date

            trends['confidence_trends'].append({
                'date': date_str,
                'score': record.get('confidence_score', 0),
                'role': record.get('role_name', '')
            })

            trends['nervousness_trends'].append({
                'date': date_str,
                'score': record.get('nervousness_level', 0),
                'role': record.get('role_name', '')
            })

            trends['speech_quality_trends'].append({
                'date': date_str,
                'wpm': record.get('avg_words_per_minute', 0),
                'role': record.get('role_name', '')
            })

            trends['engagement_trends'].append({
                'date': date_str,
                'score': record.get('engagement_score', 0),
                'role': record.get('role_name', '')
            })

        return jsonify({
            'success': True,
            'user_id': user_id,
            'trends': trends,
            'total_sessions_analyzed': len(performance_data)
        }), 200

    except Exception as e:
        logger.error(f"Error getting user trends for {user_id}: {e}")
        return jsonify({'error': 'Failed to get user trends', 'details': str(e)}), 500

def save_interview_performance(session_id: str, final_report: Dict, total_questions: int, total_duration_seconds: int = None) -> Dict:
    """
    Save comprehensive interview performance data with detailed AI analysis.
    Stores data in separate tables for better querying and analysis.

    Args:
        session_id: The interview session ID
        final_report: The analysis report from the interview completion
        total_questions: Number of questions answered
        total_duration_seconds: Duration of the interview in seconds

    Returns:
        Dict with success status and session_id
    """
    try:
        logger.info(f'Saving comprehensive performance data for session {session_id}')

        # Get session details including role information
        session_data = execute_query(
            """SELECT s.user_id, s.role_id, r.role_name
               FROM interview_sessions s
               JOIN roles r ON s.role_id = r.id
               WHERE s.session_id = ?""",
            (session_id,),
            fetch=True
        )

        if not session_data:
            logger.warning(f'Session {session_id} not found in database - attempting to create it')

            # Try to create a basic session record for this session_id
            # This handles cases where the session creation failed but the interview completed
            try:
                # First try to extract role from final_report if available
                role_name_from_report = None
                session_info = final_report.get('session_info', {})
                if session_info and 'role' in session_info:
                    role_name_from_report = session_info['role']
                    logger.info(f'Extracted role "{role_name_from_report}" from final_report for session {session_id}')

                role_id = None

                # Try to find role by name from report
                if role_name_from_report:
                    role_by_name = execute_query(
                        "SELECT id FROM roles WHERE role_name = ?",
                        (role_name_from_report,),
                        fetch=True
                    )
                    if role_by_name:
                        role_id = role_by_name[0]['id']
                        logger.info(f'Found role ID {role_id} for role "{role_name_from_report}"')

                # Fall back to default role if role extraction failed
                if not role_id:
                    default_role = execute_query("SELECT id FROM roles LIMIT 1", fetch=True)
                    if not default_role:
                        logger.error(f'No roles found in database - cannot create session {session_id}')
                        return {'success': False, 'error': 'Session not found and no default role available'}
                    role_id = default_role[0]['id']
                    logger.warning(f'Using default role ID {role_id} for session {session_id}')

                # Get user_id from Flask session if available, or default to 1
                try:
                    from flask import session as flask_session
                    user_id = flask_session.get('user_id', 1)
                except RuntimeError:
                    # Outside request context, use default user for testing
                    user_id = 1
                    logger.warning(f'Using default user_id=1 for session {session_id} (outside request context)')

                execute_query(
                    """INSERT INTO interview_sessions
                       (user_id, role_id, session_id, started_at, duration_minutes)
                       VALUES (?, ?, ?, ?, ?)""",
                    (user_id, role_id, session_id, datetime.now(), total_duration_seconds // 60 if total_duration_seconds else 5)
                )

                logger.info(f'Created missing session {session_id} for user {user_id}')

                # Re-fetch the session data
                session_data = execute_query(
                    """SELECT s.user_id, s.role_id, r.role_name
                       FROM interview_sessions s
                       JOIN roles r ON s.role_id = r.id
                       WHERE s.session_id = ?""",
                    (session_id,),
                    fetch=True
                )

                if not session_data:
                    logger.error(f'Failed to create or retrieve session {session_id}')
                    return {'success': False, 'error': 'Session not found and creation failed'}

            except Exception as e:
                logger.error(f'Failed to create missing session {session_id}: {e}')
                return {'success': False, 'error': f'Session not found and creation failed: {str(e)}'}

        session_info = session_data[0]
        user_id = session_info['user_id']
        role_id = session_info['role_id']
        role_name = session_info['role_name']

        # Extract scores from final_report
        overall_performance = final_report.get('overall_performance', {})
        scores = {
            'overall_score': overall_performance.get('overall_score', 0),
            'technical_score': overall_performance.get('technical_score', 0),
            'behavioral_score': overall_performance.get('behavioral_score', 0),
            'communication_score': overall_performance.get('communication_score', 0),
            'content_accuracy_score': overall_performance.get('content_accuracy_score', 0),
            'overall_rating': overall_performance.get('overall_rating', 'Unknown'),
            'analysis_type': overall_performance.get('analysis_type', 'automated')
        }

        # Store detailed AI analysis data ONLY if real AI analysis is available
        responses_analysis = final_report.get('responses_analysis', [])
        questions_with_analysis = 0

        # Check if this is real AI analysis (not fallback/simplified scoring)
        analysis_type = overall_performance.get('analysis_type', 'unknown')
        is_real_ai_analysis = analysis_type in ['full_ai_analysis', 'automated', 'lightweight_ai', 'ai_enhanced']

        # Additional check: reject simplified_scoring explicitly
        if analysis_type == 'simplified_scoring':
            is_real_ai_analysis = False

        logger.info(f"Analysis type detected: {analysis_type}, is_real_ai_analysis: {is_real_ai_analysis}")

        if is_real_ai_analysis and responses_analysis:
            for response in responses_analysis:
                question_index = response.get('question_index', 0)
                has_real_analysis = False

                # Store Whisper analysis (if speech analysis was attempted)
                if 'audio_analysis' in response:
                    speech_quality = response['audio_analysis'].get('speech_quality', {})
                    # Even with no speech, Whisper still provides valuable analysis (no_speech_prob, duration, etc.)
                    if speech_quality.get('avg_log_probability') is not None:
                        ai_data_manager.store_whisper_analysis(
                            session_id, question_index, response['audio_analysis']
                        )
                        has_real_analysis = True

                # Store Librosa analysis (if audio feature analysis was performed)
                if 'audio_analysis' in response:
                    audio_features = response['audio_analysis'].get('audio_features', {})
                    # Check if Librosa analysis actually ran (even on silence, it provides features)
                    if audio_features.get('duration') is not None or audio_features.get('nervousness_score') is not None:
                        ai_data_manager.store_librosa_analysis(
                            session_id, question_index, response['audio_analysis']
                        )
                        has_real_analysis = True

                # Store DeepFace analysis (only if real facial analysis exists)
                if 'video_analysis' in response:
                    emotion_analysis = response['video_analysis'].get('emotion_analysis', {})
                    overall_metrics = response['video_analysis'].get('overall_metrics', {})
                    if emotion_analysis.get('dominant_emotion') or overall_metrics.get('confidence_score') is not None:
                        ai_data_manager.store_deepface_analysis(
                            session_id, question_index, response['video_analysis']
                        )
                        has_real_analysis = True

                # Store Answer analysis (only if real content analysis exists)
                if 'answer_analysis' in response:
                    answer_data = response['answer_analysis'].copy()
                    if answer_data.get('accuracy_score') is not None or answer_data.get('technical_accuracy') is not None:
                        answer_data.update({
                            'question_text': response.get('question_text', ''),
                            'response_time_seconds': response.get('duration_seconds', 0.0)
                        })
                        ai_data_manager.store_answer_analysis(
                            session_id, question_index, answer_data
                        )
                        has_real_analysis = True

                if has_real_analysis:
                    questions_with_analysis += 1

        else:
            logger.info(f"Skipping AI data storage for session {session_id} - analysis type: {analysis_type}, no real AI analysis available")

        # Calculate aggregated metrics from real AI analysis
        # Accept real AI analysis if we have the analysis type, even without detailed question-by-question data
        if is_real_ai_analysis:
            summary_data = {
                'total_questions': total_questions,
                'questions_with_analysis': questions_with_analysis,
                'overall_score': scores['overall_score'],
                'technical_score': scores['technical_score'],
                'behavioral_score': scores['behavioral_score'],
                'communication_score': scores['communication_score'],
                'content_accuracy_score': scores['content_accuracy_score'],
                'confidence_score': calculate_avg_confidence(responses_analysis),
                'engagement_score': calculate_avg_engagement(responses_analysis),
                'speech_quality_score': calculate_avg_speech_quality(responses_analysis),
                'video_quality_score': calculate_avg_video_quality(responses_analysis),
                'nervousness_level': calculate_avg_nervousness(responses_analysis),
                'professionalism_score': calculate_avg_professionalism(responses_analysis),
                'avg_response_time': total_duration_seconds / total_questions if total_questions > 0 else 0,
                'total_speech_duration': total_duration_seconds,
                'avg_words_per_minute': calculate_avg_words_per_minute(responses_analysis),
                'dominant_emotions': extract_dominant_emotions(responses_analysis),
                'key_strengths': overall_performance.get('strengths', []),
                'improvement_areas': overall_performance.get('improvement_areas', []),
                'analysis_type': scores['analysis_type']
            }

            # Store AI analysis summary in enhanced database
            ai_data_manager.store_performance_summary(session_id, user_id, role_id, summary_data)

            # Update interview_sessions with detailed analysis flag
            execute_query(
                """UPDATE interview_sessions
                   SET duration_seconds = ?, questions_answered = ?,
                       overall_score = ?, technical_score = ?, behavioral_score = ?,
                       communication_score = ?, content_accuracy_score = ?,
                       overall_rating = ?, analysis_type = ?, performance_data = ?,
                       has_detailed_analysis = 1, analysis_status = 'completed'
                   WHERE session_id = ?""",
                (
                    total_duration_seconds, total_questions,
                    scores.get('overall_score'), scores.get('technical_score'),
                    scores.get('behavioral_score'), scores.get('communication_score'),
                    scores.get('content_accuracy_score'), scores.get('overall_rating'),
                    scores.get('analysis_type'), json.dumps(convert_numpy_types(final_report)),
                    session_id
                )
            )

            logger.info(f'Real AI analysis data saved for session {session_id} with {questions_with_analysis} analyzed responses')

        else:
            # No real AI analysis available - store only basic scores
            execute_query(
                """UPDATE interview_sessions
                   SET duration_seconds = ?, questions_answered = ?,
                       overall_score = ?, technical_score = ?, behavioral_score = ?,
                       communication_score = ?, content_accuracy_score = ?,
                       overall_rating = ?, analysis_type = ?, performance_data = ?,
                       has_detailed_analysis = 0, analysis_status = 'basic_only'
                   WHERE session_id = ?""",
                (
                    total_duration_seconds, total_questions,
                    scores.get('overall_score'), scores.get('technical_score'),
                    scores.get('behavioral_score'), scores.get('communication_score'),
                    scores.get('content_accuracy_score'), scores.get('overall_rating'),
                    scores.get('analysis_type'), json.dumps(convert_numpy_types(final_report)),
                    session_id
                )
            )

            logger.info(f'Basic scores saved for session {session_id} - no real AI analysis available')

            return {
                'success': True,
                'session_id': session_id,
                'role': role_name,
                'scores_saved': scores,
                'detailed_analysis_saved': False,
                'questions_analyzed': 0,
                'note': 'No real AI analysis available - basic scores only'
            }

        return {
            'success': True,
            'session_id': session_id,
            'role': role_name,
            'scores_saved': scores,
            'detailed_analysis_saved': questions_with_analysis > 0,
            'questions_analyzed': questions_with_analysis
        }

    except Exception as e:
        logger.error(f'Failed to save performance data for session {session_id}: {e}')
        return {'success': False, 'error': str(e)}