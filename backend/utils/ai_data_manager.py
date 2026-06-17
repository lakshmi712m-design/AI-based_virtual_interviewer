"""
AI Data Manager
Handles storage and retrieval of AI analysis results using existing interview_db structure
"""

from config.database_sqlite import execute_query
import json
import logging
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class AIDataManager:
    """
    Manages storage and retrieval of AI analysis data within existing database structure
    """

    def __init__(self):
        self.ensure_enhanced_schema()

    def ensure_enhanced_schema(self):
        """Ensure enhanced schema exists in the existing database"""
        try:
            # Add AI analysis columns to existing interview_sessions table
            ai_columns = [
                "confidence_score REAL DEFAULT NULL",
                "engagement_score REAL DEFAULT NULL",
                "nervousness_level REAL DEFAULT NULL",
                "speech_quality_score REAL DEFAULT NULL",
                "video_quality_score REAL DEFAULT NULL",
                "professionalism_score REAL DEFAULT NULL",
                "avg_words_per_minute REAL DEFAULT NULL",
                "dominant_emotions TEXT DEFAULT NULL",
                "ai_analysis_version TEXT DEFAULT '1.0'",
                "has_detailed_analysis INTEGER DEFAULT 0",
                "analysis_status TEXT DEFAULT 'pending'"
            ]

            for column_def in ai_columns:
                try:
                    column_name = column_def.split()[0]
                    execute_query(f"ALTER TABLE interview_sessions ADD COLUMN {column_def}")
                    logger.info(f"Added column {column_name} to interview_sessions")
                except Exception:
                    # Column already exists
                    pass

            # Add AI analysis columns to existing interview_responses table if it exists
            response_columns = [
                "whisper_transcription TEXT",
                "whisper_confidence REAL DEFAULT NULL",
                "whisper_words_per_minute REAL DEFAULT NULL",
                "librosa_pitch_stability REAL DEFAULT NULL",
                "librosa_nervousness REAL DEFAULT NULL",
                "librosa_voice_quality REAL DEFAULT NULL",
                "deepface_dominant_emotion TEXT",
                "deepface_confidence REAL DEFAULT NULL",
                "deepface_engagement REAL DEFAULT NULL",
                "deepface_eye_contact REAL DEFAULT NULL",
                "answer_relevance_score REAL DEFAULT NULL",
                "answer_structure_score REAL DEFAULT NULL",
                "answer_keyword_match REAL DEFAULT NULL",
                "response_quality_json TEXT DEFAULT NULL"
            ]

            for column_def in response_columns:
                try:
                    column_name = column_def.split()[0]
                    execute_query(f"ALTER TABLE interview_responses ADD COLUMN {column_def}")
                    logger.info(f"Added column {column_name} to interview_responses")
                except Exception:
                    # Column already exists or table doesn't exist
                    pass

            # Create AI analysis details table
            execute_query("""
                CREATE TABLE IF NOT EXISTS ai_analysis_details (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    question_index INTEGER NOT NULL,
                    analysis_type TEXT NOT NULL,
                    analysis_data TEXT NOT NULL,
                    confidence_level REAL DEFAULT NULL,
                    processing_time_ms INTEGER DEFAULT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create AI insights table
            execute_query("""
                CREATE TABLE IF NOT EXISTS ai_insights (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    insight_category TEXT NOT NULL,
                    skill_area TEXT NOT NULL,
                    insight_text TEXT NOT NULL,
                    confidence_level REAL DEFAULT NULL,
                    source_analysis TEXT NOT NULL,
                    priority_level TEXT DEFAULT 'medium',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create performance trends table
            execute_query("""
                CREATE TABLE IF NOT EXISTS performance_trends (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    date_recorded TEXT NOT NULL,
                    metric_name TEXT NOT NULL,
                    metric_value REAL NOT NULL,
                    role_id INTEGER DEFAULT NULL,
                    session_id TEXT DEFAULT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            logger.info("Enhanced schema applied to existing database successfully")

        except Exception as e:
            logger.error(f"Error enhancing database schema: {e}")

    def store_whisper_analysis(self, session_id: str, question_index: int, analysis_data: Dict):
        """Store Whisper speech analysis results in existing tables"""
        try:
            speech_quality = analysis_data.get('speech_quality', {})

            # Store in ai_analysis_details table
            execute_query("""
                INSERT INTO ai_analysis_details (
                    session_id, question_index, analysis_type, analysis_data, confidence_level
                ) VALUES (?, ?, ?, ?, ?)
            """, (
                session_id, question_index, 'whisper',
                json.dumps(analysis_data),
                speech_quality.get('avg_log_probability', 0.0)
            ))

            # Update interview_responses table if it exists
            try:
                execute_query("""
                    UPDATE interview_responses
                    SET whisper_transcription = ?,
                        whisper_confidence = ?,
                        whisper_words_per_minute = ?
                    WHERE session_id = ? AND question_id = ?
                """, (
                    speech_quality.get('transcription', ''),
                    speech_quality.get('avg_log_probability', 0.0),
                    speech_quality.get('words_per_minute', 0.0),
                    session_id, question_index
                ))
            except Exception:
                # interview_responses table might not exist or have different structure
                pass

            logger.info(f"Stored Whisper analysis for session {session_id}, question {question_index}")

        except Exception as e:
            logger.error(f"Error storing Whisper analysis: {e}")

    def store_librosa_analysis(self, session_id: str, question_index: int, analysis_data: Dict):
        """Store Librosa audio analysis results"""
        try:
            audio_features = analysis_data.get('audio_features', {})
            voice_analysis = analysis_data.get('voice_analysis', {})

            execute_query("""
                INSERT INTO librosa_analysis (
                    session_id, question_index, pitch_mean, pitch_std, pitch_stability_score,
                    spectral_centroid_mean, spectral_bandwidth_mean, spectral_rolloff_mean,
                    mfcc_features, speech_rate_syllables_per_sec, tempo_bpm,
                    rhythm_consistency_score, voice_breaks_count, pause_frequency,
                    energy_variation, nervousness_score, voice_quality_score, speaking_pace_score
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id, question_index,
                audio_features.get('pitch_mean', 0.0),
                audio_features.get('pitch_std', 0.0),
                voice_analysis.get('pitch_stability_score', 0.0),
                audio_features.get('spectral_centroid_mean', 0.0),
                audio_features.get('spectral_bandwidth_mean', 0.0),
                audio_features.get('spectral_rolloff_mean', 0.0),
                json.dumps(audio_features.get('mfcc_features', [])),
                voice_analysis.get('speech_rate', 0.0),
                audio_features.get('tempo_bpm', 0.0),
                voice_analysis.get('rhythm_consistency', 0.0),
                voice_analysis.get('voice_breaks_count', 0),
                voice_analysis.get('pause_frequency', 0.0),
                voice_analysis.get('energy_variation', 0.0),
                voice_analysis.get('nervousness_score', 0.0),
                voice_analysis.get('voice_quality_score', 0.0),
                voice_analysis.get('speaking_pace_score', 0.0)
            ))

            logger.info(f"Stored Librosa analysis for session {session_id}, question {question_index}")

        except Exception as e:
            logger.error(f"Error storing Librosa analysis: {e}")

    def store_deepface_analysis(self, session_id: str, question_index: int, analysis_data: Dict):
        """Store DeepFace video analysis results"""
        try:
            overall_metrics = analysis_data.get('overall_metrics', {})
            emotion_analysis = analysis_data.get('emotion_analysis', {})
            behavioral_analysis = analysis_data.get('behavioral_analysis', {})

            # Get emotion scores
            emotions = emotion_analysis.get('avg_emotions', {})

            execute_query("""
                INSERT INTO deepface_analysis (
                    session_id, question_index, dominant_emotion,
                    emotion_angry, emotion_disgust, emotion_fear, emotion_happy,
                    emotion_sad, emotion_surprise, emotion_neutral,
                    age_estimate, gender, confidence_score, engagement_score,
                    professionalism_score, eye_contact_score, posture_score,
                    facial_stability_score, anxiety_indicators, micro_expressions_detected,
                    frames_analyzed, video_quality_score
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id, question_index,
                emotion_analysis.get('dominant_emotion', 'neutral'),
                emotions.get('angry', 0.0),
                emotions.get('disgust', 0.0),
                emotions.get('fear', 0.0),
                emotions.get('happy', 0.0),
                emotions.get('sad', 0.0),
                emotions.get('surprise', 0.0),
                emotions.get('neutral', 0.0),
                overall_metrics.get('age_estimate', 25),
                overall_metrics.get('gender', 'unknown'),
                overall_metrics.get('confidence_score', 0.0),
                overall_metrics.get('engagement_score', 0.0),
                overall_metrics.get('professionalism_score', 0.0),
                behavioral_analysis.get('eye_contact_score', 0.0),
                behavioral_analysis.get('posture_score', 0.0),
                behavioral_analysis.get('facial_stability_score', 0.0),
                behavioral_analysis.get('anxiety_indicators', 0.0),
                json.dumps(analysis_data.get('micro_expressions', [])),
                overall_metrics.get('frames_analyzed', 0),
                overall_metrics.get('video_quality_score', 0.0)
            ))

            logger.info(f"Stored DeepFace analysis for session {session_id}, question {question_index}")

        except Exception as e:
            logger.error(f"Error storing DeepFace analysis: {e}")

    def store_answer_analysis(self, session_id: str, question_index: int, analysis_data: Dict):
        """Store answer content analysis results"""
        try:
            execute_query("""
                INSERT INTO answer_analysis (
                    session_id, question_index, question_text, expected_answer,
                    user_transcription, role_context, accuracy_score, technical_accuracy,
                    completeness_score, relevance_score, structure_score,
                    keyword_match_score, content_depth_score, examples_provided,
                    technical_terms_used, answer_length_words, response_time_seconds
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id, question_index,
                analysis_data.get('question_text', ''),
                analysis_data.get('expected_answer', ''),
                analysis_data.get('user_transcription', ''),
                analysis_data.get('role_context', ''),
                analysis_data.get('accuracy_score', 0.0),
                analysis_data.get('technical_accuracy', 0.0),
                analysis_data.get('completeness_score', 0.0),
                analysis_data.get('relevance_score', 0.0),
                analysis_data.get('structure_score', 0.0),
                analysis_data.get('keyword_match_score', 0.0),
                analysis_data.get('content_depth_score', 0.0),
                1 if analysis_data.get('examples_provided', False) else 0,
                analysis_data.get('technical_terms_used', 0),
                analysis_data.get('answer_length_words', 0),
                analysis_data.get('response_time_seconds', 0.0)
            ))

            logger.info(f"Stored Answer analysis for session {session_id}, question {question_index}")

        except Exception as e:
            logger.error(f"Error storing Answer analysis: {e}")

    def store_performance_summary(self, session_id: str, user_id: int, role_id: int, summary_data: Dict):
        """Store aggregated performance summary in existing interview_sessions table"""
        try:
            # Update the existing interview_sessions table with AI analysis results
            execute_query("""
                UPDATE interview_sessions
                SET confidence_score = ?,
                    engagement_score = ?,
                    nervousness_level = ?,
                    speech_quality_score = ?,
                    video_quality_score = ?,
                    professionalism_score = ?,
                    avg_words_per_minute = ?,
                    dominant_emotions = ?,
                    has_detailed_analysis = 1,
                    analysis_status = 'completed'
                WHERE session_id = ?
            """, (
                summary_data.get('confidence_score', 0.0),
                summary_data.get('engagement_score', 0.0),
                summary_data.get('nervousness_level', 0.0),
                summary_data.get('speech_quality_score', 0.0),
                summary_data.get('video_quality_score', 0.0),
                summary_data.get('professionalism_score', 0.0),
                summary_data.get('avg_words_per_minute', 0.0),
                json.dumps(summary_data.get('dominant_emotions', [])),
                session_id
            ))

            # Store performance trends for time-series analysis
            metrics_to_track = [
                ('confidence_score', summary_data.get('confidence_score', 0.0)),
                ('engagement_score', summary_data.get('engagement_score', 0.0)),
                ('nervousness_level', summary_data.get('nervousness_level', 0.0)),
                ('speech_quality_score', summary_data.get('speech_quality_score', 0.0)),
                ('words_per_minute', summary_data.get('avg_words_per_minute', 0.0)),
                ('overall_score', summary_data.get('overall_score', 0.0))
            ]

            for metric_name, metric_value in metrics_to_track:
                if metric_value is not None and metric_value > 0:
                    execute_query("""
                        INSERT INTO performance_trends (
                            user_id, date_recorded, metric_name, metric_value, role_id, session_id
                        ) VALUES (?, date('now'), ?, ?, ?, ?)
                    """, (user_id, metric_name, metric_value, role_id, session_id))

            logger.info(f"Stored performance summary for session {session_id} in existing tables")

        except Exception as e:
            logger.error(f"Error storing performance summary: {e}")

    def get_user_performance_data(self, user_id: int, days_back: int = 90) -> List[Dict]:
        """Get comprehensive performance data for a user from existing tables"""
        try:
            return execute_query("""
                SELECT
                    s.session_id,
                    s.role_id,
                    r.role_name,
                    s.overall_score,
                    s.technical_score,
                    s.behavioral_score,
                    s.communication_score,
                    s.content_accuracy_score,
                    s.confidence_score,
                    s.engagement_score,
                    s.nervousness_level,
                    s.avg_words_per_minute,
                    s.speech_quality_score,
                    s.video_quality_score,
                    s.professionalism_score,
                    s.completed_at as analysis_completed_at,
                    s.dominant_emotions,
                    s.has_detailed_analysis,
                    s.analysis_status
                FROM interview_sessions s
                JOIN roles r ON s.role_id = r.id
                WHERE s.user_id = ?
                  AND s.completed_at IS NOT NULL
                  AND s.completed_at >= datetime('now', '-{} days')
                ORDER BY s.completed_at DESC
            """.format(days_back), (user_id,), fetch=True)

        except Exception as e:
            logger.error(f"Error getting user performance data: {e}")
            return []

    def get_detailed_session_analysis(self, session_id: str) -> Dict:
        """Get detailed analysis for a specific session from enhanced tables"""
        try:
            # Get main session data
            session_data = execute_query("""
                SELECT s.*, r.role_name
                FROM interview_sessions s
                JOIN roles r ON s.role_id = r.id
                WHERE s.session_id = ?
            """, (session_id,), fetch=True)

            # Get detailed AI analysis data
            ai_analysis_data = execute_query("""
                SELECT * FROM ai_analysis_details WHERE session_id = ? ORDER BY question_index
            """, (session_id,), fetch=True)

            # Get AI insights
            insights_data = execute_query("""
                SELECT * FROM ai_insights WHERE session_id = ? ORDER BY priority_level DESC
            """, (session_id,), fetch=True)

            # Get response-level data if available
            responses_data = execute_query("""
                SELECT * FROM interview_responses WHERE session_id = ? ORDER BY question_id
            """, (session_id,), fetch=True)

            # Organize analysis data by type
            analysis_by_type = {}
            for analysis in ai_analysis_data or []:
                analysis_type = analysis['analysis_type']
                if analysis_type not in analysis_by_type:
                    analysis_by_type[analysis_type] = []

                # Parse JSON data
                try:
                    analysis_json = json.loads(analysis['analysis_data'])
                    analysis_json['question_index'] = analysis['question_index']
                    analysis_json['confidence_level'] = analysis['confidence_level']
                    analysis_by_type[analysis_type].append(analysis_json)
                except json.JSONDecodeError:
                    logger.warning(f"Invalid JSON in analysis data for {session_id}")

            return {
                'session_info': session_data[0] if session_data else {},
                'whisper_analysis': analysis_by_type.get('whisper', []),
                'librosa_analysis': analysis_by_type.get('librosa', []),
                'deepface_analysis': analysis_by_type.get('deepface', []),
                'answer_analysis': analysis_by_type.get('answer_content', []),
                'ai_insights': insights_data or [],
                'responses_data': responses_data or [],
                'has_detailed_analysis': bool(ai_analysis_data)
            }

        except Exception as e:
            logger.error(f"Error getting detailed session analysis: {e}")
            return {}

# Global instance
ai_data_manager = AIDataManager()