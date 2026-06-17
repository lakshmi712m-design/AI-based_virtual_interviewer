# Test Cases & Unit Testing
## Simple Testing Guide for Interview Tool

---

## **What Are We Testing?**

Our interview tool has several parts that need to work correctly:
- Audio processing (speech to text)
- Video analysis (facial expressions)
- Content analysis (answer quality)
- Database operations
- User interface

---

## **Types of Tests**

### **Unit Tests**
Test individual functions one at a time

### **Integration Tests**
Test how different parts work together

### **End-to-End Tests**
Test the complete user experience

---

## **Key Test Examples**

### **1. Audio Processing Tests**

#### **Test Case: Normal Audio Processing**
```python
def test_audio_works():
    # Give it a good audio file
    audio_file = "test_sounds/clear_voice.wav"
    result = process_audio(audio_file)

    # Check it worked
    assert result['has_speech'] == True
    assert result['duration'] > 30
    assert result['quality'] > 0
```

#### **Test Case: Speed Racer Detection**
```python
def test_short_answers():
    # Give it a very short audio file
    short_audio = "test_sounds/quick_15sec.wav"
    result = process_audio(short_audio)

    # Should detect it's too short
    assert result['is_speed_racer'] == True
    assert result['duration'] < 30
```

### **2. Video Analysis Tests**

#### **Test Case: Face Detection**
```python
def test_face_emotions():
    # Give it a video with a clear face
    video_file = "test_videos/confident_person.mp4"
    result = analyze_video(video_file)

    # Should detect confidence and engagement
    assert result['face_found'] == True
    assert result['confidence_score'] > 0
    assert result['engagement_score'] > 0
```

### **3. Content Quality Tests**

#### **Test Case: Answer Relevance**
```python
def test_answer_quality():
    # Ask a programming question
    question = "What is object-oriented programming?"
    answer = "OOP uses classes, objects, inheritance and polymorphism"

    score = check_answer_quality(question, answer)

    # Should be a good match
    assert score > 70  # Good relevance score
```

### **4. Database Tests**

#### **Test Case: Save User Data**
```python
def test_save_user():
    # Create a test user
    user_data = {
        'email': 'student@college.edu',
        'name': 'Test Student'
    }

    user_id = create_user(user_data)
    saved_user = get_user(user_id)

    # Should save and retrieve correctly
    assert saved_user['email'] == 'student@college.edu'
    assert saved_user['name'] == 'Test Student'
```

### **5. Score Calculation Tests**

#### **Test Case: Overall Score Math**
```python
def test_final_score():
    # Give it component scores
    scores = {
        'technical': 80,      # Technical skills
        'communication': 70,   # Speaking quality
        'behavioral': 75      # Confidence/engagement
    }

    final_score = calculate_final_score(scores)

    # Should combine them correctly
    # Formula: (80 × 0.4) + (70 × 0.3) + (75 × 0.3) = 75.5
    expected = 75.5
    assert abs(final_score - expected) < 1  # Close enough
```

---

## **Test Setup**

### **Required Tools**
```bash
# Install testing tools
pip install pytest
pip install mock
```

### **Test Files Structure**
```
tests/
├── test_audio.py      # Audio processing tests
├── test_video.py      # Video analysis tests
├── test_content.py    # Content quality tests
├── test_database.py   # Database tests
└── test_scores.py     # Score calculation tests
```

### **Sample Test Data**
```
test_data/
├── good_audio.wav           # Clear 60-second speech
├── short_audio.wav          # 15-second response
├── silent_audio.wav         # No speech
├── confident_video.mp4      # Good eye contact
└── nervous_video.mp4        # Poor body language
```

---

## **Running Tests**

### **Run All Tests**
```bash
pytest
```

### **Run Specific Test File**
```bash
pytest tests/test_audio.py
```

### **See Test Coverage**
```bash
pytest --cov=backend
```

---

## **What Good Tests Look Like**

### **Simple Test Structure**
1. **Setup**: Create test data
2. **Action**: Run the function
3. **Check**: Verify it worked

### **Example**
```python
def test_user_login():
    # 1. Setup - create test user
    email = "test@student.edu"
    password = "password123"
    create_test_user(email, password)

    # 2. Action - try to login
    result = login_user(email, password)

    # 3. Check - should succeed
    assert result['success'] == True
    assert result['user_email'] == email
```

---

## **Common Test Patterns**

### **Testing Error Cases**
```python
def test_bad_audio_file():
    # Give it a broken file
    with pytest.raises(AudioError):
        process_audio("broken_file.wav")
```

### **Testing Edge Cases**
```python
def test_empty_answer():
    # What if user says nothing?
    result = process_audio("silent_audio.wav")
    assert result['has_speech'] == False
    assert result['score'] == 0
```

### **Testing with Mock Data**
```python
def test_ai_service_down():
    # Pretend AI service is broken
    with mock.patch('ai_service.analyze', return_value=None):
        result = analyze_interview("test.wav", "test.mp4")
        # Should handle gracefully
        assert result['error_handled'] == True
```

---

## **Testing Goals**

### **Coverage Targets**
- Core functions: 90%+ tested
- Error handling: 100% tested
- User workflows: 95%+ tested

### **Performance Goals**
- Tests run in under 30 seconds
- No test should take over 5 seconds
- Memory usage stays under 100MB

---

## **Tips for Good Tests**

1. **Keep tests simple** - One thing per test
2. **Use clear names** - `test_user_can_login()` not `test1()`
3. **Test realistic scenarios** - What will users actually do?
4. **Test error cases** - What happens when things go wrong?
5. **Clean up after tests** - Don't leave test data around

---

*Testing ensures our interview tool works reliably for all students and provides accurate feedback.*

---

## 🔄 **Integration Test Scenarios**

### **Full Interview Flow Test**
```python
def test_complete_interview_flow():
    """End-to-end test of entire interview process"""

    # 1. User registration
    user = create_test_user()

    # 2. Resume upload
    resume_result = upload_resume(user['id'], "test_resume.pdf")
    assert resume_result['success'] == True

    # 3. Start interview
    interview = start_interview(user['id'], role='Software Engineer')
    assert len(interview['questions']) > 0

    # 4. Submit answers
    for i, question in enumerate(interview['questions']):
        audio_file = f"test_data/answer_{i}.wav"
        video_file = f"test_data/answer_{i}.mp4"

        result = submit_answer(
            interview['session_id'],
            question['id'],
            audio_file,
            video_file
        )
        assert result['success'] == True

    # 5. Get final results
    results = get_interview_results(interview['session_id'])
    assert 'overall_score' in results
    assert 'breakdown' in results
```

---

## 🎭 **Mock Data & Test Fixtures**

### **Audio Test Files**
```
test_data/
├── clear_speech_60s.wav      # High-quality 60-second response
├── short_response_15s.wav    # Speed Racer test case
├── silence_45s.wav           # Silent audio
├── noisy_audio.wav           # Background noise test
├── technical_answer.wav      # Programming concepts
└── behavioral_answer.wav     # Soft skills response
```

### **Video Test Files**
```
test_data/
├── confident_interview_60s.mp4    # Good eye contact, confident
├── nervous_interview.mp4          # Fidgeting, poor eye contact
├── engaged_candidate.mp4          # High engagement
└── low_quality_video.mp4          # Poor lighting/resolution
```

### **Expected Responses**
```python
EXPECTED_SCORES = {
    'technical_question_1': {
        'min_similarity': 0.75,
        'expected_keywords': ['inheritance', 'polymorphism', 'encapsulation'],
        'technical_depth': 'intermediate'
    },
    'behavioral_question_1': {
        'min_confidence': 70,
        'min_engagement': 65,
        'expected_themes': ['teamwork', 'problem-solving']
    }
}
```

---

## ⚡ **Performance Test Cases**

### **Load Testing**
```python
def test_concurrent_interviews():
    """Test system under concurrent interview load"""
    import threading

    def run_interview():
        # Simulate complete interview
        start_time = time.time()
        result = run_full_interview_simulation()
        duration = time.time() - start_time

        assert duration < 300  # Should complete within 5 minutes
        assert result['success'] == True

    # Run 10 concurrent interviews
    threads = [threading.Thread(target=run_interview) for _ in range(10)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
```

### **Memory Usage**
```python
def test_memory_usage():
    """Test memory consumption during AI processing"""
    import psutil
    import os

    process = psutil.Process(os.getpid())
    initial_memory = process.memory_info().rss / 1024 / 1024  # MB

    # Process large video file
    analyze_large_video_file("test_data/long_interview_10min.mp4")

    final_memory = process.memory_info().rss / 1024 / 1024
    memory_increase = final_memory - initial_memory

    # Should not exceed 500MB increase
    assert memory_increase < 500
```

---

## 🎨 **Frontend Test Cases**

### **UI Component Tests**
```javascript
// Test interview recording controls
describe('Interview Controls', () => {
    test('should start recording when button clicked', () => {
        const startButton = screen.getByText('Start Recording');
        fireEvent.click(startButton);

        expect(mockStartRecording).toHaveBeenCalled();
        expect(screen.getByText('Stop Recording')).toBeInTheDocument();
    });

    test('should show Speed Racer message for short responses', () => {
        const mockReport = { duration: 20, is_speed_racer: true };
        dashboard.showSpeedRacerResultsOnly(mockReport);

        expect(screen.getByText(/Speed Racer/)).toBeInTheDocument();
    });
});
```

---

## 🔧 **Test Environment Setup**

### **Dependencies**
```bash
# Install test dependencies
pip install pytest pytest-mock requests-mock
pip install selenium webdriver-manager
npm install jest @testing-library/react
```

### **Configuration**
```python
# pytest.ini
[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --tb=short --strict-markers
```

### **Test Database**
```python
# Test database setup
@pytest.fixture(scope="function")
def test_db():
    """Create clean test database for each test"""
    db_path = "test_interview.db"
    create_test_database(db_path)
    yield db_path
    os.remove(db_path)
```

---

## 📊 **Test Coverage Goals**

### **Minimum Coverage Requirements**
- **Backend Code**: 85% line coverage
- **AI Analysis Modules**: 90% coverage
- **API Endpoints**: 95% coverage
- **Critical Path Functions**: 100% coverage

### **Coverage Command**
```bash
# Generate coverage report
pytest --cov=backend --cov-report=html --cov-report=term-missing
```

---

## 🚨 **Edge Case Testing**

### **Boundary Conditions**
- 0-second audio files
- 10-hour long recordings
- Maximum file size uploads
- Network timeout scenarios
- Database connection failures

### **Invalid Input Handling**
- Malformed JSON requests
- Missing required parameters
- Invalid file formats
- Corrupted media files
- SQL injection attempts

---

## 🔍 **Testing Best Practices**

### **Test Organization**
1. **Arrange**: Set up test data and environment
2. **Act**: Execute the function being tested
3. **Assert**: Verify expected outcomes

### **Naming Conventions**
- Test files: `test_[module_name].py`
- Test functions: `test_[function_being_tested]_[scenario]`
- Test classes: `Test[ClassName]`

### **Data Management**
- Use fixtures for reusable test data
- Clean up after each test
- Never depend on test execution order
- Mock external dependencies

---

*Comprehensive testing ensures reliable AI-powered interview assessment with confidence in every component.*