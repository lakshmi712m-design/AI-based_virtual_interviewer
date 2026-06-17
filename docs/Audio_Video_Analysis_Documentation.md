# Audio & Video Analysis Documentation

## Overview

The Interview Tool uses advanced AI-powered audio and video analysis to provide comprehensive candidate evaluation beyond just interview answers. This system analyzes speech quality, emotional expressions, confidence levels, and behavioral patterns to generate detailed performance insights.

## Table of Contents

1. [Technology Stack](#technology-stack)
2. [Audio Analysis](#audio-analysis)
3. [Video Analysis](#video-analysis)
4. [Combined Analysis](#combined-analysis)
5. [Installation & Setup](#installation--setup)
6. [API Reference](#api-reference)
7. [Configuration](#configuration)
8. [Troubleshooting](#troubleshooting)

---

## Technology Stack

### Audio Processing Libraries

| Library | Version | Purpose | Key Features |
|---------|---------|---------|--------------|
| **OpenAI Whisper** | 20231117 | Speech-to-text & quality analysis | Language detection, transcription accuracy, speech clarity |
| **Librosa** | 0.10.1 | Audio feature extraction | Pitch analysis, rhythm detection, spectral analysis |
| **SoundFile** | 0.12.1 | Audio file handling | Multiple format support, efficient I/O |
| **SciPy** | 1.11.3 | Signal processing | Statistical analysis, filtering, transforms |
| **NumPy** | 1.24.3 | Numerical computing | Array operations, mathematical functions |

### Video Processing Libraries

| Library | Version | Purpose | Key Features |
|---------|---------|---------|--------------|
| **DeepFace** | 0.0.79 | Facial emotion recognition | 7 emotion categories, demographic analysis |
| **OpenCV** | 4.8.1.78 | Computer vision & video processing | Frame extraction, image preprocessing |
| **TensorFlow** | 2.13.0 | Deep learning backend | Neural network inference, model execution |
| **FFmpeg-Python** | 0.2.0 | Video format handling | Format conversion, compression |
| **MoviePy** | 1.0.3 | Video editing & processing | Clipping, effects, audio-video sync |

---

## Audio Analysis

### Core Capabilities

The audio analysis system uses **OpenAI Whisper** for speech recognition and **Librosa** for advanced audio feature extraction.

#### 1. Speech Quality Analysis (Whisper-based)

```python
from backend.utils.audio_analyzer import AudioAnalyzer

analyzer = AudioAnalyzer(model_size="base")
speech_analysis = analyzer.analyze_speech_quality("audio.wav")
```

**Metrics Provided:**
- **Transcription**: Accurate speech-to-text conversion
- **Language Detection**: Automatic language identification with confidence
- **Speech Clarity**: Assessment based on log probabilities
- **Grammar Score**: Basic grammatical structure evaluation
- **Fluency Score**: Speech smoothness and coherence
- **Compression Rate**: Information density measure

#### 2. Audio Feature Analysis (Librosa-based)

```python
audio_features = analyzer.analyze_audio_features("audio.wav")
```

**Feature Categories:**

##### Pitch Analysis
- **Mean Pitch**: Average fundamental frequency
- **Pitch Standard Deviation**: Voice variation measure
- **Pitch Range**: Difference between highest and lowest pitch
- **Pitch Stability**: Consistency of vocal tone (0-100%)

##### Rhythm & Tempo Analysis
- **Tempo**: Beats per minute estimation
- **Onset Detection**: Speech segment boundaries
- **Rhythm Consistency**: Regularity of speech patterns
- **Speech Rhythm Classification**: "consistent" vs "variable"

##### Spectral Analysis
- **Spectral Centroid**: Brightness of the sound
- **Spectral Bandwidth**: Frequency range
- **Spectral Rolloff**: High-frequency content
- **Zero Crossing Rate**: Speech/silence transitions
- **Spectral Clarity**: Overall audio clarity (0-100%)

##### Voice Quality Indicators
- **MFCC Features**: Mel-frequency cepstral coefficients
- **Energy Variation**: Voice volume consistency
- **Harmonic Ratio**: Voice vs noise ratio
- **Voice Stability**: Overall vocal steadiness (0-100%)

#### 3. Speech Pattern Detection

##### Pause & Break Analysis
- **Total Breaks**: Number of significant pauses
- **Break Frequency**: Pauses per minute
- **Total Break Time**: Cumulative silence duration
- **Longest Break**: Maximum pause duration
- **Break Details**: Timestamps and durations

##### Speech Rate Calculation
- **Words Per Minute (WPM)**: Speaking speed estimation
- **Syllables Per Second**: Pronunciation rate
- **Rate Assessment**: "slow", "normal", "fast", "very_fast"

#### 4. Behavioral Indicators

##### Nervousness Detection
Algorithm combines multiple factors:
- Pitch instability (weight: 30%)
- Irregular rhythm (weight: 25%)
- Frequent breaks (weight: 25%)
- Long hesitations (weight: 20%)

**Score**: 0-100 (higher = more nervous)

##### Communication Effectiveness
Combined metric considering:
- Fluency score (40%)
- Normalized speaking rate (30%)
- Voice stability (30%)

---

## Video Analysis

### Core Capabilities

The video analysis system uses **DeepFace** for emotion recognition and **OpenCV** for video processing.

#### 1. Frame-by-Frame Analysis

```python
from backend.utils.video_analyzer import VideoAnalyzer

analyzer = VideoAnalyzer()
video_analysis = analyzer.analyze_video_file("interview.mp4")
```

#### 2. Emotion Recognition

**Seven Emotion Categories:**
1. **Happy**: Positive, confident expressions
2. **Sad**: Disappointment, dejection
3. **Angry**: Frustration, irritation
4. **Fear**: Anxiety, nervousness
5. **Surprise**: Engagement, interest
6. **Disgust**: Disapproval, discomfort
7. **Neutral**: Calm, composed expressions

#### 3. Derived Metrics

##### Confidence Score
```
Confidence = 100 - (angry + fear + sad)
```
Higher scores indicate more confident appearance.

##### Nervousness Score
```
Nervousness = fear + (sad × 0.3)
```
Combines anxiety indicators with weighted sadness.

##### Engagement Score
```
Engagement = (happy + surprise × 0.5) - (neutral × 0.3)
```
Measures active participation and interest.

##### Anxiety Score
Calculated from multiple indicators:
- High fear (>30%): +25 points
- High sadness (>25%): +25 points
- Low happiness (<10%): +25 points
- High neutral (>70%): +25 points

#### 4. Performance Assessment

**Rating Categories:**
- **Excellent** (80-100): High confidence, good engagement, composed
- **Good** (70-79): Generally confident, adequate engagement, minor nervousness
- **Average** (60-69): Moderate confidence, variable engagement, some anxiety
- **Needs Improvement** (<60): Low confidence, poor engagement, high anxiety

#### 5. Trend Analysis

**Confidence Trend**: Linear regression analysis of confidence over time
**Nervousness Trend**: Pattern detection for anxiety changes
**Classifications**: "increasing", "decreasing", "stable"

---

## Combined Analysis

### Overall Quality Score

```python
overall_quality = (
    grammar_score * 0.3 +
    fluency_score * 0.3 +
    (100 - nervousness_score) * 0.4
)
```

### Communication Effectiveness

```python
communication_effectiveness = (
    fluency_score * 0.4 +
    normalized_wpm * 0.3 +
    voice_stability * 0.3
)
```

### Complete Analysis Function

```python
from backend.utils.audio_analyzer import analyze_interview_audio
from backend.utils.video_analyzer import analyze_interview_video

# Analyze both modalities
audio_results = analyze_interview_audio("interview_audio.wav")
video_results = analyze_interview_video("interview_video.mp4")

# Combined insights
final_report = {
    'audio_analysis': audio_results,
    'video_analysis': video_results,
    'combined_scores': {
        'overall_performance': calculate_combined_score(audio_results, video_results),
        'recommendations': generate_recommendations(audio_results, video_results)
    }
}
```

---

## Installation & Setup

### Prerequisites

1. **System Requirements:**
   ```bash
   # macOS
   brew install ffmpeg portaudio

   # Ubuntu/Debian
   sudo apt-get install ffmpeg portaudio19-dev

   # Windows
   # Download FFmpeg from https://ffmpeg.org/download.html
   ```

2. **Python Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Model Downloads:**
   ```python
   # Whisper models are downloaded automatically on first use
   import whisper
   model = whisper.load_model("base")  # Downloads ~142MB

   # DeepFace models download automatically
   from deepface import DeepFace
   # First use downloads emotion recognition models (~100MB)
   ```

### Configuration

#### Whisper Model Selection

| Model | Size | Speed | Accuracy | Use Case |
|-------|------|-------|----------|----------|
| tiny | 39 MB | Fastest | Basic | Development/testing |
| base | 142 MB | Fast | Good | **Recommended default** |
| small | 488 MB | Medium | Better | High accuracy needs |
| medium | 1.5 GB | Slow | High | Professional analysis |
| large | 3.0 GB | Slowest | Highest | Research/critical applications |

#### Video Analysis Settings

```python
# Sample rate configuration
video_analysis = analyzer.analyze_video_file(
    "video.mp4", 
    sample_rate=30  # Analyze every 30th frame (1/sec at 30fps)
)

# For faster processing: sample_rate=60 (every 2 seconds)
# For higher accuracy: sample_rate=15 (every 0.5 seconds)
```

---

## API Reference

### AudioAnalyzer Class

#### Constructor
```python
AudioAnalyzer(model_size: str = "base")
```

#### Methods

##### analyze_speech_quality()
```python
analyze_speech_quality(audio_path: str) -> Dict
```
**Returns:**
```json
{
    "transcription": "Hello, my name is John...",
    "language": "en",
    "language_confidence": 0.99,
    "avg_log_probability": -0.45,
    "compression_rate": 2.34,
    "no_speech_prob": 0.01,
    "grammar_score": 85.2,
    "fluency_score": 78.5,
    "speech_clarity": "good"
}
```

##### analyze_audio_features()
```python
analyze_audio_features(audio_path: str) -> Dict
```
**Returns:**
```json
{
    "duration": 45.2,
    "sample_rate": 22050,
    "pitch_analysis": {
        "mean_pitch": 180.5,
        "pitch_std": 25.3,
        "pitch_range": 120.7,
        "pitch_stability": 82.4
    },
    "rhythm_analysis": {
        "tempo": 120.5,
        "onset_count": 156,
        "rhythm_consistency": 74.2,
        "speech_rhythm": "consistent"
    },
    "voice_quality": {
        "voice_stability": 78.9,
        "energy_variation": 0.23,
        "harmonic_ratio": 0.67
    },
    "speech_rate": {
        "words_per_minute": 145.8,
        "rate_assessment": "normal"
    },
    "nervousness_score": 25.3
}
```

### VideoAnalyzer Class

#### Methods

##### analyze_video_file()
```python
analyze_video_file(video_path: str, sample_rate: int = 30) -> Dict
```
**Returns:**
```json
{
    "video_duration": 45.2,
    "frames_analyzed": 90,
    "face_detection_rate": 95.6,
    "overall_metrics": {
        "confidence_score": 78.5,
        "nervousness_score": 22.1,
        "engagement_score": 65.3,
        "anxiety_score": 15.0,
        "performance_rating": "good"
    },
    "emotion_analysis": {
        "happy": 35.2,
        "neutral": 45.8,
        "fear": 8.1,
        "sad": 5.2,
        "surprise": 3.9,
        "angry": 1.5,
        "disgust": 0.3
    },
    "trends": {
        "confidence_trend": "increasing",
        "nervousness_trend": "stable"
    }
}
```

### Convenience Functions

```python
# Complete audio analysis
analyze_interview_audio(audio_path: str, model_size: str = "base") -> Dict

# Complete video analysis
analyze_interview_video(video_path: str) -> Dict
```

---

## Configuration

### Environment Variables

```bash
# Optional: Set Whisper model cache directory
WHISPER_CACHE_DIR=/path/to/cache

# Optional: TensorFlow GPU settings
TF_ENABLE_GPU=true

# Optional: Logging level
ANALYSIS_LOG_LEVEL=INFO
```

### Performance Tuning

#### For Speed Optimization:
```python
# Use smaller Whisper model
analyzer = AudioAnalyzer(model_size="tiny")

# Reduce video sampling rate
video_analysis = analyzer.analyze_video_file("video.mp4", sample_rate=60)

# Disable detailed frame analysis
analyzer.detailed_analysis = False
```

#### For Accuracy Optimization:
```python
# Use larger Whisper model
analyzer = AudioAnalyzer(model_size="medium")

# Increase video sampling rate
video_analysis = analyzer.analyze_video_file("video.mp4", sample_rate=15)

# Enable all analysis features
analyzer.detailed_analysis = True
```

---

## Troubleshooting

### Common Issues

#### 1. Audio Analysis Fails
**Problem**: `OSError: cannot load library 'libsndfile.so'`
**Solution**:
```bash
# Ubuntu/Debian
sudo apt-get install libsndfile1

# macOS
brew install libsndfile

# Windows
conda install libsndfile
```

#### 2. Video Analysis Slow
**Problem**: Video processing takes too long
**Solutions**:
- Increase `sample_rate` parameter (analyze fewer frames)
- Use smaller video resolution
- Enable GPU acceleration for TensorFlow

#### 3. Memory Issues
**Problem**: Out of memory errors
**Solutions**:
```python
# Process in smaller chunks
for chunk_start in range(0, video_duration, 30):
    chunk_analysis = analyze_chunk(video_path, chunk_start, 30)

# Use smaller Whisper model
analyzer = AudioAnalyzer(model_size="tiny")
```

#### 4. Model Download Issues
**Problem**: Models fail to download
**Solutions**:
```bash
# Manual Whisper model download
python -c "import whisper; whisper.load_model('base')"

# Clear model cache if corrupted
rm -rf ~/.cache/whisper
rm -rf ~/.deepface
```

### Performance Benchmarks

#### Processing Times (Base Models)

| Media Length | Audio Analysis | Video Analysis | Total Time |
|--------------|----------------|----------------|------------|
| 30 seconds | 5-10 seconds | 15-30 seconds | 20-40s |
| 2 minutes | 15-25 seconds | 60-120 seconds | 75-145s |
| 5 minutes | 30-60 seconds | 150-300 seconds | 180-360s |

*Times measured on MacBook Pro M1, may vary based on hardware*

#### Memory Usage

| Component | Base Memory | Peak Memory |
|-----------|-------------|-------------|
| Whisper (base) | ~500MB | ~800MB |
| DeepFace | ~300MB | ~600MB |
| Video Processing | ~200MB | ~1GB |
| **Total System** | ~1GB | ~2.4GB |

### Debugging

#### Enable Detailed Logging
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Audio analysis with debug info
analyzer = AudioAnalyzer()
result = analyzer.analyze_speech_quality("audio.wav")
```

#### Test Individual Components
```python
# Test audio processing
from backend.utils.audio_analyzer import AudioAnalyzer
analyzer = AudioAnalyzer(model_size="tiny")
result = analyzer.analyze_speech_quality("test.wav")
print(f"Analysis successful: {'transcription' in result}")

# Test video processing
from backend.utils.video_analyzer import VideoAnalyzer
analyzer = VideoAnalyzer()
result = analyzer.analyze_video_file("test.mp4")
print(f"Analysis successful: {result['face_detection_rate'] > 0}")
```

---

## Best Practices

### 1. Audio Recording Quality
- **Sample Rate**: 16kHz or higher
- **Format**: WAV, FLAC preferred; MP3 acceptable
- **Noise**: Minimize background noise
- **Duration**: 10 seconds minimum for reliable analysis

### 2. Video Recording Quality
- **Resolution**: 720p minimum, 1080p preferred
- **Frame Rate**: 30fps recommended
- **Lighting**: Good facial illumination
- **Angle**: Face clearly visible and centered

### 3. Production Deployment
- **Model Caching**: Pre-download models in production
- **Batch Processing**: Process multiple files together
- **Error Handling**: Implement fallbacks for failed analysis
- **Monitoring**: Track processing times and success rates

### 4. Privacy Considerations
- **Data Storage**: Store analysis results, not raw audio/video
- **Encryption**: Encrypt media files during processing
- **Retention**: Implement automatic cleanup policies
- **Consent**: Ensure user consent for biometric analysis

---

## Integration Examples

### Flask Route Example
```python
@app.route('/api/analyze-interview', methods=['POST'])
def analyze_interview():
    try:
        # Get uploaded files
        audio_file = request.files['audio']
        video_file = request.files['video']
        
        # Save temporarily
        audio_path = save_temp_file(audio_file)
        video_path = save_temp_file(video_file)
        
        # Analyze
        audio_results = analyze_interview_audio(audio_path)
        video_results = analyze_interview_video(video_path)
        
        # Combine results
        final_analysis = {
            'audio': audio_results,
            'video': video_results,
            'timestamp': datetime.utcnow().isoformat(),
            'overall_score': calculate_combined_score(audio_results, video_results)
        }
        
        # Cleanup
        os.remove(audio_path)
        os.remove(video_path)
        
        return jsonify(final_analysis)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
```

### Background Processing Example
```python
from celery import Celery

@celery.task
def process_interview_async(session_id, audio_path, video_path):
    """Process interview analysis in background"""
    try:
        # Perform analysis
        audio_results = analyze_interview_audio(audio_path)
        video_results = analyze_interview_video(video_path)
        
        # Store results in database
        store_analysis_results(session_id, audio_results, video_results)
        
        # Notify user of completion
        send_analysis_complete_notification(session_id)
        
    except Exception as e:
        # Handle errors and notify user
        handle_analysis_error(session_id, str(e))
```

---

This documentation provides a comprehensive guide to the audio and video analysis capabilities of the Interview Tool. The system offers production-ready, AI-powered analysis that goes far beyond simple transcription to provide deep insights into candidate performance and behavior patterns.