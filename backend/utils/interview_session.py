"""
Live Interview Session Management
Handles video recording, real-time analysis, and session management
"""

import cv2
import numpy as np
import os
import time
import json
import threading
import queue
from datetime import datetime
from typing import Dict, List, Optional, Callable
import logging
from dataclasses import dataclass, asdict
import uuid
import subprocess

from .audio_analyzer import AudioAnalyzer, analyze_interview_audio
from .video_analyzer import VideoAnalyzer, analyze_interview_video

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class InterviewQuestion:
    """Interview question data structure"""
    id: int
    question: str
    category: str
    difficulty: str
    expected_duration: int  # in seconds
    role: str
    expected_answer: str = ""  # Add expected answer field

@dataclass
class InterviewSession:
    """Interview session data structure"""
    session_id: str
    user_id: int
    role: str
    questions: List[InterviewQuestion]
    start_time: datetime
    end_time: Optional[datetime] = None
    status: str = "active"  # active, completed, cancelled
    recordings_path: str = ""
    current_question_index: int = 0

class LiveInterviewManager:
    """
    Manages live interview sessions with real-time video/audio capture and analysis
    """
    
    def __init__(self, recordings_dir: str = None):
        """
        Initialize the interview manager
        
        Args:
            recordings_dir: Directory to store interview recordings
        """
        if recordings_dir is None:
            # Use absolute path for cross-platform compatibility
            recordings_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'recordings'))
        self.recordings_dir = recordings_dir
        self.active_sessions: Dict[str, InterviewSession] = {}
        self.video_analyzers: Dict[str, VideoAnalyzer] = {}
        self.audio_analyzers: Dict[str, AudioAnalyzer] = {}
        
        # Create recordings directory
        os.makedirs(recordings_dir, exist_ok=True)
        
        logger.info("LiveInterviewManager initialized")
    
    def start_interview_session(self, user_id: int, role: str, questions: List[Dict]) -> str:
        """
        Start a new interview session
        
        Args:
            user_id: User ID
            role: Job role for interview
            questions: List of interview questions
            
        Returns:
            Session ID
        """
        session_id = str(uuid.uuid4())
        
        # Convert questions to InterviewQuestion objects
        interview_questions = [
            InterviewQuestion(
                id=q.get('id', i),
                question=q.get('question', ''),
                category=q.get('category', 'general'),
                difficulty=q.get('difficulty', 'intermediate'),
                expected_duration=q.get('expected_duration', 120),
                role=role,
                expected_answer=q.get('expected_answer', '')
            ) for i, q in enumerate(questions)
        ]
        
        # Create session directory
        session_dir = os.path.join(self.recordings_dir, f"session_{session_id}")
        os.makedirs(session_dir, exist_ok=True)
        
        # Create session
        session = InterviewSession(
            session_id=session_id,
            user_id=user_id,
            role=role,
            questions=interview_questions,
            start_time=datetime.now(),
            recordings_path=session_dir
        )
        
        self.active_sessions[session_id] = session
        
        # Initialize analyzers
        self.video_analyzers[session_id] = VideoAnalyzer()
        self.audio_analyzers[session_id] = AudioAnalyzer()
        
        logger.info(f"Started interview session {session_id} for user {user_id}, role: {role}")
        
        return session_id
    
    def get_session_status(self, session_id: str) -> Optional[Dict]:
        """
        Get current session status
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session status dict or None if not found
        """
        session = self.active_sessions.get(session_id)
        if not session:
            return None
        
        return {
            'session_id': session.session_id,
            'user_id': session.user_id,
            'role': session.role,
            'status': session.status,
            'start_time': session.start_time.isoformat(),
            'current_question_index': session.current_question_index,
            'total_questions': len(session.questions),
            'current_question': asdict(session.questions[session.current_question_index]) if session.current_question_index < len(session.questions) else None
        }
    
    def record_question_response(self, session_id: str, question_index: int, 
                                duration: int = 120) -> Dict:
        """
        Record video/audio response for a specific question
        
        Args:
            session_id: Session identifier
            question_index: Index of current question
            duration: Maximum recording duration in seconds
            
        Returns:
            Recording info dict
        """
        session = self.active_sessions.get(session_id)
        if not session or question_index >= len(session.questions):
            return {'error': 'Invalid session or question index'}
        
        question = session.questions[question_index]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # File paths
        video_path = os.path.join(session.recordings_path, f"q{question_index}_{timestamp}.mp4")
        audio_path = os.path.join(session.recordings_path, f"q{question_index}_{timestamp}.wav")
        
        try:
            # Start recording
            recording_info = self._record_video_audio(video_path, audio_path, duration)
            
            # Update session
            session.current_question_index = question_index
            
            return {
                'success': True,
                'video_path': video_path,
                'audio_path': audio_path,
                'question_id': question.id,
                'question_text': question.question,
                'recording_info': recording_info
            }
            
        except Exception as e:
            logger.error(f"Recording failed for session {session_id}: {e}")
            return {'error': str(e)}
    
    def analyze_question_response(self, session_id: str, question_index: int) -> Dict:
        """
        Analyze recorded response for a question
        
        Args:
            session_id: Session identifier
            question_index: Question index to analyze
            
        Returns:
            Analysis results
        """
        session = self.active_sessions.get(session_id)
        if not session:
            return {'error': 'Session not found'}
        
        # Find latest recording files for this question
        timestamp_pattern = f"q{question_index}_"
        video_file = None
        audio_file = None
        
        for file in os.listdir(session.recordings_path):
            if file.startswith(timestamp_pattern):
                if file.endswith('.mp4'):
                    video_file = os.path.join(session.recordings_path, file)
                elif file.endswith('.wav'):
                    audio_file = os.path.join(session.recordings_path, file)
        
        if not video_file or not audio_file:
            return {'error': 'Recording files not found'}
        
        try:
            # Analyze video and audio
            video_analysis = self.video_analyzers[session_id].analyze_video_file(video_file)
            audio_analysis = analyze_interview_audio(audio_file)

            # DEBUG: Print detailed analysis results
            print("\n" + "="*60)
            print(f"🎥 VIDEO ANALYSIS RESULTS for Question {question_index}:")
            print("="*60)
            print(f"Video file: {video_file}")
            print(f"Overall metrics: {video_analysis.get('overall_metrics', {})}")
            print(f"Emotion analysis: {video_analysis.get('emotion_analysis', {})}")
            print(f"Face detection rate: {video_analysis.get('face_detection_rate', 'N/A')}")
            print(f"Frames analyzed: {video_analysis.get('frames_analyzed', 'N/A')}")

            print("\n" + "="*60)
            print(f"🎤 AUDIO ANALYSIS RESULTS for Question {question_index}:")
            print("="*60)
            print(f"Audio file: {audio_file}")
            print(f"Speech quality: {audio_analysis.get('speech_quality', {})}")
            print(f"Audio features: {audio_analysis.get('audio_features', {})}")
            print(f"Combined scores: {audio_analysis.get('combined_scores', {})}")

            # Combine analyses
            combined_analysis = self._combine_analyses(
                video_analysis, audio_analysis, session.questions[question_index]
            )

            print("\n" + "="*60)
            print(f"📊 COMBINED ANALYSIS RESULTS for Question {question_index}:")
            print("="*60)
            print(f"Final scores: {combined_analysis.get('scores', {})}")
            print(f"Key insights: {combined_analysis.get('key_insights', {})}")
            print("="*60 + "\n")
            
            return {
                'success': True,
                'question_index': question_index,
                'question_text': session.questions[question_index].question,
                'analysis': combined_analysis
            }
            
        except Exception as e:
            logger.error(f"Analysis failed for session {session_id}, question {question_index}: {e}")
            return {'error': str(e)}
    
    def get_session_summary(self, session_id: str) -> Dict:
        """
        Get complete session summary and analysis
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session summary with all analyses
        """
        session = self.active_sessions.get(session_id)
        if not session:
            return {'error': 'Session not found'}
        
        # Collect all question analyses
        question_analyses = []
        for i in range(session.current_question_index + 1):
            analysis = self.analyze_question_response(session_id, i)
            if analysis.get('success'):
                question_analyses.append(analysis)
        
        # Calculate overall performance
        overall_performance = self._calculate_overall_performance(question_analyses)
        
        return {
            'session_info': {
                'session_id': session.session_id,
                'user_id': session.user_id,
                'role': session.role,
                'start_time': session.start_time.isoformat(),
                'end_time': session.end_time.isoformat() if session.end_time else None,
                'duration_minutes': (datetime.now() - session.start_time).total_seconds() / 60,
                'questions_answered': len(question_analyses),
                'total_questions': len(session.questions)
            },
            'question_analyses': question_analyses,
            'overall_performance': overall_performance,
            'recommendations': self._generate_recommendations(overall_performance)
        }
    
    def end_interview_session(self, session_id: str) -> Dict:
        """
        End an interview session and generate final report
        
        Args:
            session_id: Session identifier
            
        Returns:
            Final session report
        """
        session = self.active_sessions.get(session_id)
        if not session:
            return {'error': 'Session not found'}
        
        # Mark session as completed
        session.end_time = datetime.now()
        session.status = "completed"
        
        # Generate final summary
        final_report = self.get_session_summary(session_id)
        
        # Clean up analyzers
        if session_id in self.video_analyzers:
            del self.video_analyzers[session_id]
        if session_id in self.audio_analyzers:
            del self.audio_analyzers[session_id]
        
        logger.info(f"Ended interview session {session_id}")
        
        return final_report
    
    def _record_video_audio(self, video_path: str, audio_path: str, duration: int) -> Dict:
        """
        Record video and audio simultaneously
        
        Args:
            video_path: Output video file path
            audio_path: Output audio file path  
            duration: Recording duration in seconds
            
        Returns:
            Recording information
        """
        # Use OpenCV for video capture
        cap = cv2.VideoCapture(0)  # Default camera
        
        if not cap.isOpened():
            raise Exception("Cannot open camera")
        
        # Get camera properties
        fps = int(cap.get(cv2.CAP_PROP_FPS)) or 30
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Define codec and create VideoWriter
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(video_path, fourcc, fps, (width, height))
        
        start_time = time.time()
        frames_recorded = 0
        
        logger.info(f"Starting recording: {duration}s, {fps}FPS, {width}x{height}")
        
        try:
            while time.time() - start_time < duration:
                ret, frame = cap.read()
                if not ret:
                    break
                
                out.write(frame)
                frames_recorded += 1
                
                # Optional: Display frame (remove in production)
                cv2.imshow('Interview Recording', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
        finally:
            cap.release()
            out.release()
            cv2.destroyAllWindows()
        
        actual_duration = time.time() - start_time
        
        # Record audio using system command (requires ffmpeg)
        try:
            audio_cmd = [
                'ffmpeg', '-f', 'avfoundation', '-i', ':0',
                '-t', str(int(actual_duration)), 
                '-acodec', 'pcm_s16le', '-ar', '44100',
                audio_path, '-y'
            ]
            subprocess.run(audio_cmd, capture_output=True, check=True)
            audio_recorded = True
        except Exception as e:
            logger.warning(f"Audio recording failed: {e}")
            audio_recorded = False
        
        return {
            'video_recorded': os.path.exists(video_path),
            'audio_recorded': audio_recorded,
            'duration': actual_duration,
            'frames_recorded': frames_recorded,
            'fps': fps,
            'resolution': f"{width}x{height}"
        }
    
    def _combine_analyses(self, video_analysis: Dict, audio_analysis: Dict, 
                         question: InterviewQuestion) -> Dict:
        """
        Combine video and audio analyses into comprehensive assessment
        """
        # Extract key metrics
        video_metrics = video_analysis.get('overall_metrics', {})
        speech_quality = audio_analysis.get('speech_quality', {})
        audio_features = audio_analysis.get('audio_features', {})
        combined_scores = audio_analysis.get('combined_scores', {})
        
        # Calculate composite scores
        technical_score = (
            speech_quality.get('grammar_score', 0) * 0.4 +
            speech_quality.get('fluency_score', 0) * 0.3 +
            combined_scores.get('overall_quality', 0) * 0.3
        )
        
        behavioral_score = (
            video_metrics.get('confidence_score', 50) * 0.4 +
            video_metrics.get('engagement_score', 50) * 0.3 +
            (100 - video_metrics.get('anxiety_score', 0)) * 0.3
        )
        
        communication_score = (
            combined_scores.get('communication_effectiveness', 0) * 0.5 +
            (100 - audio_features.get('nervousness_score', 0)) * 0.3 +
            video_metrics.get('confidence_score', 50) * 0.2
        )
        
        overall_score = (technical_score + behavioral_score + communication_score) / 3
        
        return {
            'question_info': {
                'question': question.question,
                'category': question.category,
                'difficulty': question.difficulty,
                'role': question.role
            },
            'scores': {
                'technical_score': round(technical_score, 2),
                'behavioral_score': round(behavioral_score, 2), 
                'communication_score': round(communication_score, 2),
                'overall_score': round(overall_score, 2)
            },
            'detailed_analysis': {
                'video_analysis': video_analysis,
                'audio_analysis': audio_analysis
            },
            'key_insights': {
                'transcription': speech_quality.get('transcription', ''),
                'speech_clarity': speech_quality.get('speech_clarity', 'unknown'),
                'confidence_level': video_metrics.get('confidence_score', 0),
                'nervousness_indicators': {
                    'audio_nervousness': audio_features.get('nervousness_score', 0),
                    'video_anxiety': video_metrics.get('anxiety_score', 0),
                    'speech_breaks': audio_features.get('speech_breaks', {})
                },
                'engagement_metrics': {
                    'visual_engagement': video_metrics.get('engagement_score', 0),
                    'speech_rate': audio_features.get('speech_rate', {}),
                    'dominant_emotion': video_analysis.get('overall_metrics', {}).get('performance_rating', 'unknown')
                }
            }
        }
    
    def _calculate_overall_performance(self, question_analyses: List[Dict]) -> Dict:
        """
        Calculate overall interview performance from all questions
        """
        if not question_analyses:
            return self._get_default_performance()
        
        # Extract scores from all questions
        technical_scores = []
        behavioral_scores = []
        communication_scores = []
        overall_scores = []
        
        for analysis in question_analyses:
            if analysis.get('success') and 'analysis' in analysis:
                scores = analysis['analysis'].get('scores', {})
                technical_scores.append(scores.get('technical_score', 0))
                behavioral_scores.append(scores.get('behavioral_score', 0))
                communication_scores.append(scores.get('communication_score', 0))
                overall_scores.append(scores.get('overall_score', 0))
        
        if not overall_scores:
            return self._get_default_performance()
        
        # Calculate averages and trends
        avg_technical = np.mean(technical_scores)
        avg_behavioral = np.mean(behavioral_scores)
        avg_communication = np.mean(communication_scores)
        avg_overall = np.mean(overall_scores)
        
        # Calculate improvement trend
        if len(overall_scores) >= 3:
            trend_slope = np.polyfit(range(len(overall_scores)), overall_scores, 1)[0]
            if trend_slope > 2:
                performance_trend = 'improving'
            elif trend_slope < -2:
                performance_trend = 'declining'  
            else:
                performance_trend = 'stable'
        else:
            performance_trend = 'stable'
        
        # Determine overall rating
        if avg_overall >= 85:
            rating = 'excellent'
        elif avg_overall >= 75:
            rating = 'good'
        elif avg_overall >= 65:
            rating = 'satisfactory'
        elif avg_overall >= 50:
            rating = 'needs_improvement'
        else:
            rating = 'poor'
        
        return {
            'overall_rating': rating,
            'overall_score': round(avg_overall, 2),
            'category_scores': {
                'technical': round(avg_technical, 2),
                'behavioral': round(avg_behavioral, 2),
                'communication': round(avg_communication, 2)
            },
            'performance_trend': performance_trend,
            'questions_analyzed': len(question_analyses),
            'strengths': self._identify_strengths(avg_technical, avg_behavioral, avg_communication),
            'improvement_areas': self._identify_improvement_areas(avg_technical, avg_behavioral, avg_communication)
        }
    
    def _identify_strengths(self, technical: float, behavioral: float, communication: float) -> List[str]:
        """Identify candidate strengths based on scores"""
        strengths = []
        
        if technical >= 80:
            strengths.append("Strong technical knowledge and articulation")
        if behavioral >= 80:
            strengths.append("Excellent confidence and composure")
        if communication >= 80:
            strengths.append("Outstanding communication skills")
        
        if technical >= 75:
            strengths.append("Good technical understanding")
        if behavioral >= 75:
            strengths.append("Confident presentation")
        if communication >= 75:
            strengths.append("Clear communication")
        
        return strengths if strengths else ["Shows potential in interview setting"]
    
    def _identify_improvement_areas(self, technical: float, behavioral: float, communication: float) -> List[str]:
        """Identify areas for improvement based on scores"""
        improvements = []
        
        if technical < 60:
            improvements.append("Technical knowledge and explanation skills")
        if behavioral < 60:
            improvements.append("Confidence and anxiety management")
        if communication < 60:
            improvements.append("Speech clarity and fluency")
        
        if technical < 70:
            improvements.append("Technical articulation")
        if behavioral < 70:
            improvements.append("Interview composure")
        if communication < 70:
            improvements.append("Communication effectiveness")
        
        return improvements if improvements else ["Continue practicing interview skills"]
    
    def _generate_recommendations(self, performance: Dict) -> List[str]:
        """Generate personalized recommendations based on performance"""
        recommendations = []
        overall_score = performance.get('overall_score', 0)
        category_scores = performance.get('category_scores', {})
        
        # General recommendations based on overall score
        if overall_score < 50:
            recommendations.extend([
                "Practice mock interviews regularly",
                "Work on fundamental communication skills",
                "Consider interview coaching or training programs"
            ])
        elif overall_score < 70:
            recommendations.extend([
                "Continue practicing with mock interviews",
                "Focus on specific improvement areas identified"
            ])
        else:
            recommendations.append("Maintain current preparation level")
        
        # Specific recommendations based on category scores
        if category_scores.get('technical', 0) < 70:
            recommendations.extend([
                "Review technical concepts for the role",
                "Practice explaining technical topics clearly",
                "Prepare specific examples of your technical work"
            ])
        
        if category_scores.get('behavioral', 0) < 70:
            recommendations.extend([
                "Practice relaxation techniques before interviews",
                "Work on maintaining eye contact and confident posture",
                "Consider power posing before interviews"
            ])
        
        if category_scores.get('communication', 0) < 70:
            recommendations.extend([
                "Practice speaking slowly and clearly",
                "Work on reducing filler words (um, uh)",
                "Practice the STAR method for answering questions"
            ])
        
        return recommendations
    
    def _get_default_performance(self) -> Dict:
        """Default performance metrics when analysis fails"""
        return {
            'overall_rating': 'unknown',
            'overall_score': 0,
            'category_scores': {'technical': 0, 'behavioral': 0, 'communication': 0},
            'performance_trend': 'stable',
            'questions_analyzed': 0,
            'strengths': [],
            'improvement_areas': ['Unable to analyze - please try again']
        }

# Global interview manager instance
interview_manager = LiveInterviewManager()

def get_interview_manager() -> LiveInterviewManager:
    """Get the global interview manager instance"""
    return interview_manager