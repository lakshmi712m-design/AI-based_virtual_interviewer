"""
Video Analysis Module for Interview Tool
Analyzes facial expressions, confidence, and engagement using DeepFace
"""

import cv2
import numpy as np
import os
from deepface import DeepFace
import logging
from typing import Dict, List, Optional, Tuple
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VideoAnalyzer:
    """
    Analyzes video recordings for facial expressions, emotions, and engagement metrics
    """
    
    def __init__(self):
        self.emotions = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
        self.engagement_metrics = {}
        
    def analyze_frame(self, frame: np.ndarray) -> Dict:
        """
        Analyze a single video frame for emotions and facial attributes
        
        Args:
            frame: Video frame as numpy array
            
        Returns:
            Dict containing analysis results
        """
        try:
            # Only analyze emotion - much faster than analyzing age, gender, race
            # For interview analysis, emotion is the most important metric
            result = DeepFace.analyze(
                frame, 
                actions=['emotion'],  # Reduced from 4 actions to 1 - 3-4x faster
                enforce_detection=False,
                silent=True  # Suppress verbose output for speed
            )
            
            if isinstance(result, list):
                result = result[0]
            
            # Extract confidence and nervousness indicators
            emotions = result.get('emotion', {})
            dominant_emotion = result.get('dominant_emotion', 'neutral')
            
            # Calculate confidence score (inverse of negative emotions)
            negative_emotions = ['angry', 'fear', 'sad']
            negative_score = sum(emotions.get(emotion, 0) for emotion in negative_emotions)
            confidence_score = max(0, 100 - negative_score)
            
            # Calculate nervousness (fear + anxiety indicators)
            nervousness_score = emotions.get('fear', 0) + emotions.get('sad', 0) * 0.3
            
            # Calculate engagement (happiness + surprise vs neutral)
            engagement_score = (emotions.get('happy', 0) + emotions.get('surprise', 0) * 0.5) - emotions.get('neutral', 0) * 0.3
            engagement_score = max(0, min(100, engagement_score))
            
            # Detect anxiety/discomfort patterns
            anxiety_indicators = {
                'high_fear': emotions.get('fear', 0) > 30,
                'high_sadness': emotions.get('sad', 0) > 25,
                'low_happiness': emotions.get('happy', 0) < 10,
                'high_neutral': emotions.get('neutral', 0) > 70
            }
            
            anxiety_score = sum(anxiety_indicators.values()) * 25  # 0-100 scale
            
            return {
                'timestamp': None,  # Will be set by caller
                'emotions': emotions,
                'dominant_emotion': dominant_emotion,
                'confidence_score': round(confidence_score, 2),
                'nervousness_score': round(nervousness_score, 2),
                'engagement_score': round(engagement_score, 2),
                'anxiety_score': round(anxiety_score, 2),
                'age': 0,  # Not analyzed for speed
                'gender': 'unknown',  # Not analyzed for speed
                'face_detected': True
            }
            
        except Exception as e:
            logger.warning(f"Frame analysis failed: {e}")
            return {
                'timestamp': None,
                'emotions': {},
                'dominant_emotion': 'unknown',
                'confidence_score': 50.0,  # Neutral default
                'nervousness_score': 0.0,
                'engagement_score': 50.0,
                'anxiety_score': 0.0,
                'age': 0,
                'gender': 'unknown',
                'face_detected': False
            }

    def _analyze_frames_parallel(self, frames_data: List[Tuple], max_workers: int = 4) -> List[Dict]:
        """
        Analyze frames in parallel using ThreadPoolExecutor

        Args:
            frames_data: List of (frame, timestamp) tuples
            max_workers: Number of parallel threads (default: 4)

        Returns:
            List of frame analysis results
        """
        frame_analyses = []

        def analyze_single_frame(frame_data):
            """Helper function to analyze a single frame"""
            frame, timestamp = frame_data
            analysis = self.analyze_frame(frame)
            analysis['timestamp'] = timestamp
            return analysis

        # Use ThreadPoolExecutor for parallel processing
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all frames for processing
            future_to_frame = {executor.submit(analyze_single_frame, frame_data): i
                             for i, frame_data in enumerate(frames_data)}

            # Collect results as they complete
            completed = 0
            for future in as_completed(future_to_frame):
                try:
                    result = future.result()
                    frame_analyses.append(result)
                    completed += 1

                    # Progress logging
                    if completed % 5 == 0 or completed == len(frames_data):
                        progress = (completed / len(frames_data)) * 100
                        logger.info(f"Parallel analysis progress: {progress:.1f}% ({completed}/{len(frames_data)} frames)")

                except Exception as e:
                    logger.warning(f"Frame analysis failed: {e}")

        # Sort by timestamp to maintain order
        frame_analyses.sort(key=lambda x: x['timestamp'])
        logger.info(f"Completed parallel analysis of {len(frame_analyses)} frames")

        return frame_analyses

    def analyze_video_file(self, video_path: str, sample_rate: int = 90, max_frames: int = 20) -> Dict:
        """
        Analyze complete video file for interview metrics

        Args:
            video_path: Path to video file
            sample_rate: Analyze every Nth frame (default: 90 = ~1 per 3 seconds at 30fps)
            max_frames: Maximum number of frames to analyze (default: 20 for speed)

        Returns:
            Dict containing comprehensive analysis results
        """
        # Comprehensive file validation
        if not os.path.exists(video_path):
            logger.error(f"Video file not found: {video_path}")
            return self._get_default_analysis()

        try:
            file_size = os.path.getsize(video_path)
            if file_size == 0:
                logger.error(f"Video file is empty: {video_path}")
                return self._get_default_analysis()

            if file_size < 10000:  # Less than 10KB
                logger.warning(f"Very small video file ({file_size} bytes), may be corrupted")

        except OSError as e:
            logger.error(f"Cannot access video file {video_path}: {e}")
            return self._get_default_analysis()

        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            logger.error(f"Cannot open video file: {video_path}")
            return self._get_default_analysis()
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        # Debug video properties
        logger.info(f"🎬 DEBUG: Video properties - FPS: {fps}, Total frames: {total_frames}")

        # Handle invalid FPS values
        if fps <= 0 or fps > 1000:  # Sanity check for FPS
            logger.warning(f"Invalid FPS detected: {fps}, using default 30 FPS")
            fps = 30.0  # Default to 30 FPS

        # Handle invalid frame count or file corruption
        if total_frames <= 0 or total_frames > 2000000000:  # Check for overflow or corruption
            logger.warning(f"Invalid frame count: {total_frames}, attempting to count manually")
            # For corrupted files, try to estimate based on file size and duration
            try:
                file_size = os.path.getsize(video_path)
                # Estimate frames based on file size (rough heuristic for WebM)
                estimated_frames = min(max(int(file_size / 50000), 10), 1000)  # 50KB per frame estimate
                total_frames = estimated_frames
                logger.info(f"Estimated {total_frames} frames based on file size {file_size} bytes")
            except:
                # Fallback to manual counting with safety limits
                frame_count = 0
                while True:
                    ret, _ = cap.read()
                    if not ret:
                        break
                    frame_count += 1
                    if frame_count > 1000:  # Lower limit for safety
                        break
                total_frames = frame_count
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Reset to beginning

        duration = total_frames / fps if fps > 0 else 0

        logger.info(f"🎬 DEBUG: Calculated duration: {duration:.1f}s from {total_frames} frames at {fps:.1f} FPS")

        # Early exit for very short videos (but be more lenient)
        if duration < 1:  # Changed from 3 to 1 second
            logger.info(f"Video too short ({duration:.1f}s), skipping analysis")
            cap.release()
            return self._get_default_analysis()
        
        logger.info(f"Analyzing video: {duration:.1f}s, {total_frames} frames, {fps:.1f} FPS")
        
        frame_analyses = []
        frames_to_analyze = []
        
        # Calculate which frames to analyze (jump directly to them)
        for i in range(0, total_frames, sample_rate):
            if len(frames_to_analyze) >= max_frames:
                break
            frames_to_analyze.append(i)
        
        logger.info(f"Analyzing {len(frames_to_analyze)} frames (sample_rate={sample_rate}, max={max_frames})")

        # Extract all frames first
        frames_data = []
        for frame_num in frames_to_analyze:
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
            ret, frame = cap.read()
            if ret:
                timestamp = frame_num / fps if fps > 0 else 0
                frames_data.append((frame.copy(), timestamp))

        cap.release()

        if not frames_data:
            logger.warning("No frames extracted successfully")
            return self._get_default_analysis()

        logger.info(f"Extracted {len(frames_data)} frames, starting parallel analysis...")

        # Analyze frames in parallel (much faster than sequential)
        frame_analyses = self._analyze_frames_parallel(frames_data)
        
        if not frame_analyses:
            logger.warning("No frames analyzed successfully")
            return self._get_default_analysis()
        
        # Calculate overall metrics
        return self._calculate_overall_metrics(frame_analyses, duration)
    
    def _calculate_overall_metrics(self, analyses: List[Dict], duration: float) -> Dict:
        """
        Calculate overall interview performance metrics from frame analyses
        """
        valid_analyses = [a for a in analyses if a['face_detected']]
        
        if not valid_analyses:
            return self._get_default_analysis()
        
        # Calculate averages
        avg_confidence = np.mean([a['confidence_score'] for a in valid_analyses])
        avg_nervousness = np.mean([a['nervousness_score'] for a in valid_analyses])
        avg_engagement = np.mean([a['engagement_score'] for a in valid_analyses])
        avg_anxiety = np.mean([a['anxiety_score'] for a in valid_analyses])
        
        # Calculate emotion distribution
        emotion_totals = {}
        for emotion in self.emotions:
            emotion_totals[emotion] = np.mean([
                a['emotions'].get(emotion, 0) for a in valid_analyses
            ])
        
        # Detect patterns
        confidence_trend = self._calculate_trend([a['confidence_score'] for a in valid_analyses])
        nervousness_trend = self._calculate_trend([a['nervousness_score'] for a in valid_analyses])
        
        # Calculate face detection rate
        face_detection_rate = len(valid_analyses) / len(analyses) * 100
        
        # Performance assessment
        overall_performance = self._assess_performance(
            avg_confidence, avg_nervousness, avg_engagement, avg_anxiety
        )
        
        return {
            'video_duration': duration,
            'frames_analyzed': len(analyses),
            'face_detection_rate': round(face_detection_rate, 2),
            'overall_metrics': {
                'confidence_score': round(avg_confidence, 2),
                'nervousness_score': round(avg_nervousness, 2),
                'engagement_score': round(avg_engagement, 2),
                'anxiety_score': round(avg_anxiety, 2),
                'performance_rating': overall_performance['rating'],
                'performance_notes': overall_performance['notes']
            },
            'emotion_analysis': {
                emotion: round(score, 2) for emotion, score in emotion_totals.items()
            },
            'trends': {
                'confidence_trend': confidence_trend,
                'nervousness_trend': nervousness_trend
            },
            'detailed_analysis': valid_analyses[-10:]  # Last 10 frame analyses
        }
    
    def _calculate_trend(self, values: List[float]) -> str:
        """Calculate if values are increasing, decreasing, or stable"""
        if len(values) < 3:
            return 'stable'
        
        # Linear regression to find trend
        x = np.arange(len(values))
        slope = np.polyfit(x, values, 1)[0]
        
        if slope > 2:
            return 'increasing'
        elif slope < -2:
            return 'decreasing'
        else:
            return 'stable'
    
    def _assess_performance(self, confidence: float, nervousness: float, 
                          engagement: float, anxiety: float) -> Dict:
        """
        Assess overall interview performance based on metrics
        """
        # Scoring algorithm
        score = (confidence * 0.3 + engagement * 0.3 + 
                (100 - nervousness) * 0.2 + (100 - anxiety) * 0.2)
        
        if score >= 80:
            rating = 'excellent'
            notes = ['High confidence', 'Good engagement', 'Composed demeanor']
        elif score >= 70:
            rating = 'good'
            notes = ['Generally confident', 'Adequate engagement', 'Minor nervousness']
        elif score >= 60:
            rating = 'average'
            notes = ['Moderate confidence', 'Variable engagement', 'Some anxiety visible']
        else:
            rating = 'needs_improvement'
            notes = ['Low confidence', 'Poor engagement', 'High anxiety levels']
        
        # Add specific recommendations
        if nervousness > 40:
            notes.append('Consider relaxation techniques')
        if engagement < 40:
            notes.append('Work on maintaining eye contact and active listening')
        if anxiety > 50:
            notes.append('Practice interview scenarios to reduce anxiety')
        
        return {
            'rating': rating,
            'score': round(score, 2),
            'notes': notes
        }
    
    def _get_default_analysis(self) -> Dict:
        """Return default analysis when video processing fails"""
        return {
            'video_duration': 0,
            'frames_analyzed': 0,
            'face_detection_rate': 0,
            'overall_metrics': {
                'confidence_score': 50.0,
                'nervousness_score': 0.0,
                'engagement_score': 50.0,
                'anxiety_score': 0.0,
                'performance_rating': 'unknown',
                'performance_notes': ['Video analysis failed']
            },
            'emotion_analysis': {emotion: 0.0 for emotion in self.emotions},
            'trends': {
                'confidence_trend': 'stable',
                'nervousness_trend': 'stable'
            },
            'detailed_analysis': []
        }

def analyze_interview_video(video_path: str) -> Dict:
    """
    Convenience function to analyze interview video

    Args:
        video_path: Path to the interview video file

    Returns:
        Dict containing complete video analysis
    """
    print(f"\n🎬 DEBUG: Starting video analysis for {video_path}")
    analyzer = VideoAnalyzer()
    result = analyzer.analyze_video_file(video_path)
    print(f"🎬 DEBUG: Video analysis result: {result}")
    return result

if __name__ == "__main__":
    # Test the analyzer
    test_video = "test_video.mp4"
    if os.path.exists(test_video):
        result = analyze_interview_video(test_video)
        print(json.dumps(result, indent=2))
    else:
        print("No test video found")