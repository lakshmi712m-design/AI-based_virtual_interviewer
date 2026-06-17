"""
Audio Analysis Module for Interview Tool
Uses Whisper for speech quality and Librosa for audio features
"""

import whisper
import librosa
import numpy as np
import soundfile as sf
import os
import logging
from typing import Dict, List, Optional, Tuple
import json
from scipy import signal
from scipy.stats import zscore

# Fix for newer scipy versions - add hann to signal namespace if missing
try:
    from scipy.signal.windows import hann
    if not hasattr(signal, 'hann'):
        signal.hann = hann
except ImportError:
    # Fallback for older scipy versions
    pass

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AudioAnalyzer:
    """
    Analyzes audio recordings for speech quality, clarity, and delivery metrics
    """
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize audio analyzer with Whisper model
        
        Args:
            model_size: Whisper model size ('tiny', 'base', 'small', 'medium', 'large')
        """
        self.whisper_model = whisper.load_model(model_size)
        logger.info(f"Loaded Whisper model: {model_size}")
    
    def analyze_speech_quality(self, audio_path: str) -> Dict:
        """
        Analyze speech quality using Whisper

        Args:
            audio_path: Path to audio file

        Returns:
            Dict containing speech quality metrics
        """
        try:
            # Validate file exists and has content
            if not os.path.exists(audio_path):
                raise FileNotFoundError(f"Audio file not found: {audio_path}")

            file_size = os.path.getsize(audio_path)
            if file_size == 0:
                raise ValueError(f"Audio file is empty: {audio_path}")

            if file_size < 1000:  # Less than 1KB
                logger.warning(f"Very small audio file ({file_size} bytes), may be corrupted")

            # Load and preprocess audio for Whisper
            audio = whisper.load_audio(audio_path)
            duration_seconds = len(audio) / whisper.audio.SAMPLE_RATE

            # Process short audio with Whisper instead of early return
            # Short answers are still valid interview responses
            if duration_seconds < 10:
                logger.warning(f"Very short audio ({duration_seconds}s) - processing anyway")
            elif duration_seconds < 30:
                logger.info(f"Short audio ({duration_seconds}s) - processing with Whisper")

            audio = whisper.pad_or_trim(audio)

            # Make log-mel spectrogram
            mel = whisper.log_mel_spectrogram(audio).to(self.whisper_model.device)
            
            # Detect language
            _, probs = self.whisper_model.detect_language(mel)
            detected_language = max(probs, key=probs.get)
            
            # Transcribe with detailed options
            options = whisper.DecodingOptions(
                language=detected_language,
                without_timestamps=False,
                fp16=False
            )
            
            result = whisper.decode(self.whisper_model, mel, options)
            
            # Calculate quality metrics
            avg_log_probability = getattr(result, 'avg_logprob', -1.0)
            no_speech_prob = getattr(result, 'no_speech_prob', 0.0)
            compression_rate = self._calculate_compression_rate(result.text, audio.shape[0])
            
            # Grammar and fluency analysis
            grammar_score = self._analyze_grammar(result.text)
            fluency_score = self._analyze_fluency(result.text, avg_log_probability)
            
            # Calculate overall quality score
            words = result.text.split() if result.text else []
            has_meaningful_content = any(word.isalpha() for word in words) if words else False

            # Calculate quality score based on all components
            speech_confidence = (100 - no_speech_prob * 100)  # Convert to positive score

            # Always calculate a weighted score - even for detected silence
            quality_score = (
                grammar_score * 0.3 +
                fluency_score * 0.3 +
                speech_confidence * 0.4
            )

            # Only apply severe penalty for definitive silence AND no transcription
            if no_speech_prob > 0.9 and not result.text.strip():
                quality_score *= 0.1  # 90% penalty but not zero
            elif no_speech_prob > 0.8:
                quality_score *= 0.3  # 70% penalty
            elif no_speech_prob > 0.6:
                quality_score *= 0.7  # 30% penalty

            quality_score = min(100, max(0, quality_score))

            return {
                'transcription': result.text,
                'language': detected_language,
                'language_confidence': probs[detected_language],
                'duration_seconds': round(duration_seconds, 2),
                'avg_log_probability': round(avg_log_probability, 4),
                'compression_rate': round(compression_rate, 4),
                'no_speech_prob': round(no_speech_prob, 4),
                'grammar_score': round(grammar_score, 2),
                'fluency_score': round(fluency_score, 2),
                'quality_score': round(quality_score, 2),
                'speech_clarity': self._assess_speech_clarity(avg_log_probability, no_speech_prob)
            }
            
        except Exception as e:
            logger.error(f"Speech quality analysis failed: {e}")
            return self._get_default_speech_analysis()
    
    def analyze_audio_features(self, audio_path: str) -> Dict:
        """
        Analyze audio features using Librosa

        Args:
            audio_path: Path to audio file

        Returns:
            Dict containing audio feature analysis
        """
        try:
            # Validate file exists and has content
            if not os.path.exists(audio_path):
                raise FileNotFoundError(f"Audio file not found: {audio_path}")

            file_size = os.path.getsize(audio_path)
            if file_size == 0:
                raise ValueError(f"Audio file is empty: {audio_path}")

            # Load audio with librosa
            y, sr = librosa.load(audio_path, sr=None)
            duration = len(y) / sr
            
            # Extract fundamental audio features
            pitch_analysis = self._analyze_pitch(y, sr)
            rhythm_analysis = self._analyze_rhythm(y, sr)
            spectral_analysis = self._analyze_spectral_features(y, sr)
            voice_quality = self._analyze_voice_quality(y, sr)
            
            # Detect speech patterns and breaks
            speech_breaks = self._detect_speech_breaks(y, sr)
            speech_rate = self._calculate_speech_rate(y, sr, duration)
            
            # Nervousness indicators
            nervousness_score = self._calculate_nervousness_score(
                pitch_analysis, rhythm_analysis, speech_breaks
            )
            
            return {
                'duration': round(duration, 2),
                'sample_rate': sr,
                'pitch_analysis': pitch_analysis,
                'rhythm_analysis': rhythm_analysis,
                'spectral_analysis': spectral_analysis,
                'voice_quality': voice_quality,
                'speech_rate': speech_rate,
                'speech_breaks': speech_breaks,
                'nervousness_score': round(nervousness_score, 2),
                'overall_clarity': self._assess_overall_clarity(spectral_analysis, voice_quality)
            }
            
        except Exception as e:
            logger.error(f"Audio feature analysis failed: {e}")
            return self._get_default_audio_analysis()
    
    def _analyze_pitch(self, y: np.ndarray, sr: int) -> Dict:
        """Analyze pitch characteristics"""
        # Extract fundamental frequency
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr, threshold=0.1)
        
        # Get pitch values where magnitude is significant
        pitch_values = []
        for t in range(pitches.shape[1]):
            index = magnitudes[:, t].argmax()
            pitch = pitches[index, t]
            if pitch > 0:
                pitch_values.append(pitch)
        
        if not pitch_values:
            return {
                'mean_pitch': 0,
                'pitch_std': 0,
                'pitch_range': 0,
                'pitch_stability': 0
            }
        
        pitch_values = np.array(pitch_values)
        
        return {
            'mean_pitch': round(np.mean(pitch_values), 2),
            'pitch_std': round(np.std(pitch_values), 2),
            'pitch_range': round(np.ptp(pitch_values), 2),
            'pitch_stability': round(100 - min(np.std(pitch_values) / np.mean(pitch_values) * 100, 100), 2)
        }
    
    def _analyze_rhythm(self, y: np.ndarray, sr: int) -> Dict:
        """Analyze rhythm and tempo"""
        # Onset detection
        onset_frames = librosa.onset.onset_detect(y=y, sr=sr)
        onset_times = librosa.onset.onset_detect(y=y, sr=sr, units='time')
        
        # Tempo estimation
        tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
        
        # Calculate rhythm consistency
        if len(onset_times) > 1:
            intervals = np.diff(onset_times)
            rhythm_consistency = 100 - min(np.std(intervals) / np.mean(intervals) * 100, 100)
        else:
            rhythm_consistency = 0
        
        return {
            'tempo': round(float(tempo), 2),
            'onset_count': len(onset_times),
            'rhythm_consistency': round(rhythm_consistency, 2),
            'speech_rhythm': 'consistent' if rhythm_consistency > 70 else 'variable'
        }
    
    def _analyze_spectral_features(self, y: np.ndarray, sr: int) -> Dict:
        """Analyze spectral characteristics"""
        # Spectral features
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        spectral_bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)[0]
        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
        zero_crossing_rate = librosa.feature.zero_crossing_rate(y)[0]
        
        return {
            'spectral_centroid_mean': round(np.mean(spectral_centroids), 2),
            'spectral_bandwidth_mean': round(np.mean(spectral_bandwidth), 2),
            'spectral_rolloff_mean': round(np.mean(spectral_rolloff), 2),
            'zero_crossing_rate_mean': round(np.mean(zero_crossing_rate), 4),
            'spectral_clarity': round(np.mean(spectral_centroids) / 4000 * 100, 2)  # Normalized clarity
        }
    
    def _analyze_voice_quality(self, y: np.ndarray, sr: int) -> Dict:
        """Analyze voice quality indicators"""
        # MFCC features for voice quality
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        
        # Energy analysis
        rms = librosa.feature.rms(y=y)[0]
        energy_variation = np.std(rms) / np.mean(rms)
        
        # Harmonic-percussive separation
        y_harmonic, y_percussive = librosa.effects.hpss(y)
        harmonic_ratio = np.mean(np.abs(y_harmonic)) / (np.mean(np.abs(y)) + 1e-8)
        
        return {
            'mfcc_mean': np.mean(mfccs[0]).round(2),
            'mfcc_std': np.std(mfccs[0]).round(2),
            'energy_variation': round(energy_variation, 4),
            'harmonic_ratio': round(harmonic_ratio, 4),
            'voice_stability': round(100 - min(energy_variation * 100, 100), 2)
        }
    
    def _detect_speech_breaks(self, y: np.ndarray, sr: int) -> Dict:
        """Detect pauses and breaks in speech"""
        # Use RMS energy to detect silence
        frame_length = 2048
        hop_length = 512
        
        rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=hop_length)[0]
        
        # Threshold for silence detection
        silence_threshold = np.percentile(rms, 20)
        
        # Find silent frames
        silent_frames = rms < silence_threshold
        
        # Convert to time
        times = librosa.frames_to_time(np.arange(len(silent_frames)), sr=sr, hop_length=hop_length)
        
        # Find continuous silent periods
        breaks = []
        in_break = False
        break_start = 0
        
        for i, (time, is_silent) in enumerate(zip(times, silent_frames)):
            if is_silent and not in_break:
                in_break = True
                break_start = time
            elif not is_silent and in_break:
                in_break = False
                break_duration = time - break_start
                if break_duration > 0.5:  # Only count breaks longer than 0.5s
                    breaks.append({
                        'start': round(break_start, 2),
                        'end': round(time, 2),
                        'duration': round(break_duration, 2)
                    })
        
        total_break_time = sum(b['duration'] for b in breaks)
        break_frequency = len(breaks) / (len(y) / sr) * 60  # breaks per minute
        
        return {
            'total_breaks': len(breaks),
            'total_break_time': round(total_break_time, 2),
            'break_frequency': round(break_frequency, 2),
            'longest_break': max((b['duration'] for b in breaks), default=0),
            'breaks_detail': breaks[-10:]  # Last 10 breaks
        }
    
    def _calculate_speech_rate(self, y: np.ndarray, sr: int, duration: float) -> Dict:
        """Calculate speech rate metrics"""
        # Estimate syllables using onset detection
        onset_frames = librosa.onset.onset_detect(y=y, sr=sr, pre_max=3, post_max=3, pre_avg=3, post_avg=5, delta=0.5, wait=10)
        estimated_syllables = len(onset_frames)
        
        # Words per minute (rough estimate)
        estimated_words = estimated_syllables / 2.5  # Average syllables per word
        wpm = (estimated_words / duration) * 60
        
        # Syllables per second
        sps = estimated_syllables / duration
        
        # Assess speech rate
        if wpm < 100:
            rate_assessment = 'slow'
        elif wpm < 160:
            rate_assessment = 'normal'
        elif wpm < 200:
            rate_assessment = 'fast'
        else:
            rate_assessment = 'very_fast'
        
        return {
            'words_per_minute': round(wpm, 2),
            'syllables_per_second': round(sps, 2),
            'estimated_syllables': estimated_syllables,
            'rate_assessment': rate_assessment
        }
    
    def _calculate_nervousness_score(self, pitch_analysis: Dict, rhythm_analysis: Dict, speech_breaks: Dict) -> float:
        """Calculate nervousness score based on audio features"""
        nervousness_factors = []
        
        # Pitch instability indicates nervousness
        if pitch_analysis['pitch_stability'] < 70:
            nervousness_factors.append(30)
        
        # Irregular rhythm indicates nervousness
        if rhythm_analysis['rhythm_consistency'] < 60:
            nervousness_factors.append(25)
        
        # Frequent breaks indicate nervousness
        if speech_breaks['break_frequency'] > 10:
            nervousness_factors.append(25)
        
        # Long breaks indicate hesitation
        if speech_breaks['longest_break'] > 3:
            nervousness_factors.append(20)
        
        return min(sum(nervousness_factors), 100)
    
    def _calculate_compression_rate(self, text: str, audio_length: int) -> float:
        """Calculate compression rate for speech quality assessment"""
        if not text or audio_length == 0:
            return 0.0
        
        text_length = len(text.encode('utf-8'))
        return text_length / (audio_length / 16000)  # Normalize by sample rate
    
    def _analyze_grammar(self, text: str) -> float:
        """Basic grammar analysis (can be enhanced with NLP libraries)"""
        if not text or not text.strip():
            return 0.0

        # Simple grammar scoring based on text characteristics
        sentences = text.split('.')
        words = text.split()

        if len(words) == 0:
            return 0.0

        # Check for meaningful content - must have actual alphabetic words
        if not any(word.isalpha() for word in words):
            return 0.0

        # Basic metrics
        avg_words_per_sentence = len(words) / len(sentences) if sentences else len(words)
        capitalization_score = sum(1 for s in sentences if s.strip() and s.strip()[0].isupper()) / len(sentences) if sentences else 0

        # Dynamic scoring based on text quality indicators
        # Start with base score proportional to word count (more words = better foundation)
        base_score = min(len(words) * 5, 60)  # Cap at 60 for base
        grammar_score = min(base_score + (capitalization_score * 20) - abs(avg_words_per_sentence - 10), 100)

        return max(0, grammar_score)
    
    def _analyze_fluency(self, text: str, avg_log_prob: float) -> float:
        """Analyze speech fluency"""
        if not text or not text.strip():
            return 0.0

        words = text.split()
        if len(words) == 0:
            return 0.0

        # Check for meaningful content - must have actual alphabetic words
        if not any(word.isalpha() for word in words):
            return 0.0

        # Use log probability as primary fluency indicator
        fluency_base = min(100, (abs(avg_log_prob) - 0.5) * -50)  # Convert log prob to 0-100 scale

        # Adjust based on text characteristics - scale bonus with word count
        word_bonus = min(len(words) * 2, 20)  # Progressive bonus up to 20 points
        fluency_base += word_bonus

        return max(0, min(100, fluency_base))
    
    def _assess_speech_clarity(self, avg_log_prob: float, no_speech_prob: float) -> str:
        """Assess overall speech clarity"""
        if no_speech_prob > 0.7:
            return 'poor'
        elif avg_log_prob > -0.5:
            return 'excellent'
        elif avg_log_prob > -1.0:
            return 'good'
        elif avg_log_prob > -1.5:
            return 'fair'
        else:
            return 'poor'
    
    def _assess_overall_clarity(self, spectral_analysis: Dict, voice_quality: Dict) -> str:
        """Assess overall audio clarity"""
        clarity_score = (
            spectral_analysis['spectral_clarity'] * 0.4 +
            voice_quality['voice_stability'] * 0.3 +
            voice_quality['harmonic_ratio'] * 100 * 0.3
        )
        
        if clarity_score > 80:
            return 'excellent'
        elif clarity_score > 65:
            return 'good'
        elif clarity_score > 50:
            return 'fair'
        else:
            return 'poor'
    
    def _get_default_speech_analysis(self) -> Dict:
        """Default speech analysis when processing fails"""
        return {
            'transcription': '',
            'language': 'unknown',
            'language_confidence': 0.0,
            'duration_seconds': 0.0,
            'avg_log_probability': -2.0,
            'compression_rate': 0.0,
            'no_speech_prob': 1.0,
            'grammar_score': 0.0,
            'fluency_score': 0.0,
            'quality_score': 0.0,
            'speech_clarity': 'poor'
        }
    
    def _get_default_audio_analysis(self) -> Dict:
        """Default audio analysis when processing fails"""
        return {
            'duration': 0,
            'sample_rate': 0,
            'pitch_analysis': {'mean_pitch': 0, 'pitch_std': 0, 'pitch_range': 0, 'pitch_stability': 0},
            'rhythm_analysis': {'tempo': 0, 'onset_count': 0, 'rhythm_consistency': 0, 'speech_rhythm': 'unknown'},
            'spectral_analysis': {'spectral_centroid_mean': 0, 'spectral_bandwidth_mean': 0, 'spectral_rolloff_mean': 0, 'zero_crossing_rate_mean': 0, 'spectral_clarity': 0},
            'voice_quality': {'mfcc_mean': 0, 'mfcc_std': 0, 'energy_variation': 0, 'harmonic_ratio': 0, 'voice_stability': 0},
            'speech_rate': {'words_per_minute': 0, 'syllables_per_second': 0, 'estimated_syllables': 0, 'rate_assessment': 'unknown'},
            'speech_breaks': {'total_breaks': 0, 'total_break_time': 0, 'break_frequency': 0, 'longest_break': 0, 'breaks_detail': []},
            'nervousness_score': 0,
            'overall_clarity': 'unknown'
        }

def analyze_interview_audio(audio_path: str, model_size: str = "base") -> Dict:
    """
    Convenience function to analyze interview audio

    Args:
        audio_path: Path to the audio file
        model_size: Whisper model size

    Returns:
        Dict containing complete audio analysis
    """
    print(f"\n🎤 DEBUG: Starting audio analysis for {audio_path}")
    analyzer = AudioAnalyzer(model_size)

    # Combine speech quality and audio feature analysis
    speech_analysis = analyzer.analyze_speech_quality(audio_path)
    print(f"🎤 DEBUG: Speech analysis result: {speech_analysis}")

    audio_features = analyzer.analyze_audio_features(audio_path)
    print(f"🎤 DEBUG: Audio features result: {audio_features}")

    result = {
        'speech_quality': speech_analysis,
        'audio_features': audio_features,
        'combined_scores': {
            'overall_quality': round((
                speech_analysis['grammar_score'] * 0.3 +
                speech_analysis['fluency_score'] * 0.3 +
                (100 - audio_features['nervousness_score']) * 0.4
            ), 2),
            'communication_effectiveness': round((
                speech_analysis['fluency_score'] * 0.4 +
                audio_features['speech_rate']['words_per_minute'] / 160 * 100 * 0.3 +  # Normalize WPM
                audio_features['voice_quality']['voice_stability'] * 0.3
            ), 2)
        }
    }

    print(f"🎤 DEBUG: Final audio analysis result: {result}")
    return result

if __name__ == "__main__":
    # Test the analyzer
    test_audio = "test_audio.wav"
    if os.path.exists(test_audio):
        result = analyze_interview_audio(test_audio)
        print(json.dumps(result, indent=2))
    else:
        print("No test audio found")