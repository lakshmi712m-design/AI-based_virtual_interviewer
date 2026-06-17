# Answer Analysis Setup Guide

## Overview
This guide helps you set up the new answer evaluation features that provide semantic similarity analysis, technical accuracy assessment, and grammar checking.

## New Dependencies

### 1. Install Required Packages
```bash
pip install sentence-transformers==2.2.2
pip install spacy==3.7.2
pip install language-tool-python==2.7.1
pip install textstat==0.7.3
pip install openai==0.28.1
pip install scikit-learn==1.3.0
```

### 2. Download spaCy Language Model
```bash
python -m spacy download en_core_web_sm
```

### 3. Optional: OpenAI API Setup
For advanced AI-powered analysis, set up OpenAI API:
```bash
export OPENAI_API_KEY="your-api-key-here"
```

## Usage Examples

### Basic Answer Analysis
```python
from backend.utils.answer_analyzer import analyze_interview_answer

result = analyze_interview_answer(
    user_answer="React uses a virtual DOM for performance optimization",
    expected_answer="The Virtual DOM is a JavaScript representation...",
    question="What is the Virtual DOM?",
    role="Frontend Developer", 
    difficulty="intermediate"
)
```

### With OpenAI Integration
```python
result = analyze_interview_answer(
    user_answer="...",
    expected_answer="...", 
    question="...",
    role="Frontend Developer",
    difficulty="intermediate",
    openai_api_key="your-key"
)
```

## Features Added

✅ **Semantic Similarity**: Compares meaning between user and expected answers
✅ **Technical Accuracy**: Evaluates use of correct technical terms and concepts  
✅ **Completeness Analysis**: Checks if all key points are covered
✅ **Advanced Grammar**: Detailed grammar and style checking
✅ **AI-Powered Evaluation**: Optional OpenAI integration for expert-level analysis

## New Metrics in Interview Results

The interview analysis now includes:

- `answer_analysis_summary.avg_answer_accuracy`: Overall answer quality (0-100)
- `answer_analysis_summary.avg_technical_accuracy`: Technical correctness (0-100) 
- `answer_analysis_summary.avg_completeness`: Response completeness (0-100)
- `answer_analysis_summary.avg_grammar_score`: Grammar quality (0-100)
- `overall_performance.content_accuracy_score`: Combined content score

## Troubleshooting

### Common Issues:

1. **spaCy model not found**: Run `python -m spacy download en_core_web_sm`
2. **Language tool errors**: Ensure Java is installed for grammar checking
3. **Slow analysis**: Use smaller models or disable OpenAI integration for faster processing

## Performance Impact

- **Setup time**: ~2-3 minutes for model downloads
- **Analysis time**: +10-30 seconds per answer depending on length
- **Memory usage**: +500MB for loaded models
- **Storage**: +2GB for all model files

The enhanced answer analysis provides comprehensive evaluation beyond just behavioral assessment!