"""
Lightweight Answer Analysis Module
Provides basic answer analysis without heavy AI dependencies
"""

import re
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

def analyze_answer_basic(user_answer: str, expected_answer: str, question: str, role: str) -> Dict:
    """
    Analyze user answer using basic text analysis techniques

    Args:
        user_answer: The user's response (transcribed from audio)
        expected_answer: Expected/sample answer
        question: The question that was asked
        role: The role being interviewed for

    Returns:
        Dictionary with answer analysis
    """
    try:
        # Basic text analysis
        word_count = len(user_answer.split())
        expected_word_count = len(expected_answer.split())

        # Simple keyword matching
        keywords = extract_keywords(expected_answer)
        user_keywords = extract_keywords(user_answer.lower())
        keyword_matches = len(set(keywords) & set(user_keywords))
        keyword_coverage = (keyword_matches / len(keywords) * 100) if keywords else 0

        # Length analysis
        length_ratio = min(100, (word_count / max(expected_word_count, 10)) * 100)

        # Grammar and structure analysis (basic)
        grammar_score = analyze_grammar_basic(user_answer)

        # Technical relevance (role-specific keywords)
        tech_relevance = analyze_technical_relevance(user_answer, role)

        # Completeness analysis
        completeness = estimate_completeness(user_answer, expected_answer)

        return {
            'overall_scores': {
                'total_score': round((keyword_coverage + length_ratio + grammar_score + tech_relevance) / 4, 1),
                'confidence_score': min(100, grammar_score + 10),
                'relevance_score': round((keyword_coverage + tech_relevance) / 2, 1)
            },
            'technical_accuracy': {
                'keyword_matches': keyword_matches,
                'keyword_total': len(keywords),
                'accuracy_percentage': round(keyword_coverage, 1),
                'technical_terms_used': len(extract_technical_terms(user_answer, role)),
                'domain_relevance': tech_relevance
            },
            'completeness': {
                'word_count': word_count,
                'expected_word_count': expected_word_count,
                'length_ratio': round(length_ratio, 1),
                'overall_completeness': round(completeness, 1),
                'coverage_analysis': 'detailed' if word_count > 50 else 'brief'
            },
            'grammar_quality': {
                'grammar_score': round(grammar_score, 1),
                'sentence_structure': 'good' if grammar_score > 70 else 'needs improvement',
                'clarity_score': round(grammar_score + 5, 1),
                'professional_language': grammar_score > 60
            },
            'content_analysis': {
                'main_concepts_covered': extract_concepts(user_answer),
                'examples_provided': count_examples(user_answer),
                'structured_response': has_structure(user_answer),
                'depth_of_explanation': 'detailed' if word_count > 100 else 'basic'
            },
            'improvement_suggestions': generate_improvement_suggestions(
                user_answer, keyword_coverage, grammar_score, word_count
            ),
            'analysis_method': 'lightweight_basic'
        }

    except Exception as e:
        logger.error(f"Error in lightweight answer analysis: {e}")
        return {
            'overall_scores': {
                'total_score': 50,
                'confidence_score': 50,
                'relevance_score': 50
            },
            'technical_accuracy': {
                'accuracy_percentage': 50,
                'error': str(e)
            },
            'completeness': {
                'overall_completeness': 50
            },
            'grammar_quality': {
                'grammar_score': 50
            },
            'analysis_method': 'lightweight_basic_fallback'
        }

def extract_keywords(text: str) -> List[str]:
    """
    Extract important keywords from text (basic approach)

    Args:
        text: Input text

    Returns:
        List of keywords
    """
    # Remove common stop words and extract meaningful words
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'must'}

    words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
    keywords = [word for word in words if len(word) > 2 and word not in stop_words]

    # Return unique keywords
    return list(set(keywords))

def extract_technical_terms(text: str, role: str) -> List[str]:
    """
    Extract technical terms relevant to the role

    Args:
        text: Input text
        role: Job role

    Returns:
        List of technical terms found
    """
    # Define role-specific technical terms
    technical_terms = {
        'Frontend Developer': ['html', 'css', 'javascript', 'react', 'vue', 'angular', 'dom', 'api', 'responsive', 'framework'],
        'Backend Developer': ['api', 'database', 'server', 'sql', 'rest', 'microservices', 'security', 'authentication', 'scaling'],
        'Full Stack Developer': ['frontend', 'backend', 'database', 'api', 'deployment', 'framework', 'security'],
        'Data Scientist': ['machine learning', 'python', 'statistics', 'model', 'algorithm', 'data', 'analysis', 'prediction'],
        'Machine Learning Engineer': ['machine learning', 'deep learning', 'neural network', 'model', 'training', 'algorithm', 'data', 'prediction', 'supervised', 'unsupervised'],
        'DevOps Engineer': ['deployment', 'docker', 'kubernetes', 'ci/cd', 'infrastructure', 'monitoring', 'automation', 'cloud'],
        'Mobile Developer': ['ios', 'android', 'mobile', 'app', 'native', 'cross-platform', 'react native', 'flutter'],
        'QA Engineer': ['testing', 'automation', 'manual', 'bug', 'quality', 'test case', 'regression', 'unit test']
    }

    role_terms = technical_terms.get(role, [])
    text_lower = text.lower()

    found_terms = []
    for term in role_terms:
        if term in text_lower:
            found_terms.append(term)

    return found_terms

def analyze_grammar_basic(text: str) -> float:
    """
    Basic grammar analysis using simple rules

    Args:
        text: Input text

    Returns:
        Grammar score (0-100)
    """
    if not text.strip():
        return 0

    score = 70  # Base score

    # Check for capitalization at sentence start
    sentences = re.split(r'[.!?]+', text)
    capitalized_sentences = sum(1 for s in sentences if s.strip() and s.strip()[0].isupper())
    if len(sentences) > 1:
        score += (capitalized_sentences / len(sentences)) * 10

    # Check for basic punctuation
    if any(p in text for p in '.!?'):
        score += 10

    # Penalize very short responses
    word_count = len(text.split())
    if word_count < 5:
        score -= 30
    elif word_count < 15:
        score -= 10

    # Check for complete sentences (basic heuristic)
    complete_sentences = len([s for s in sentences if len(s.split()) > 3])
    if complete_sentences > 0:
        score += 5

    return min(100, max(0, score))

def analyze_technical_relevance(text: str, role: str) -> float:
    """
    Analyze how technically relevant the response is

    Args:
        text: Input text
        role: Job role

    Returns:
        Technical relevance score (0-100)
    """
    tech_terms = extract_technical_terms(text, role)
    base_score = len(tech_terms) * 15  # 15 points per technical term

    # Bonus for role-specific keywords
    role_keywords = {
        'Frontend Developer': ['user interface', 'user experience', 'browser', 'web'],
        'Backend Developer': ['server', 'database', 'performance', 'scalability'],
        'Data Scientist': ['analysis', 'insights', 'patterns', 'statistical'],
        'Machine Learning Engineer': ['training', 'model', 'accuracy', 'features'],
        'DevOps Engineer': ['automation', 'monitoring', 'deployment', 'infrastructure'],
        'Mobile Developer': ['user interface', 'performance', 'platform', 'responsive'],
        'QA Engineer': ['quality', 'reliability', 'validation', 'verification']
    }

    text_lower = text.lower()
    role_specific_keywords = role_keywords.get(role, [])
    keyword_matches = sum(1 for keyword in role_specific_keywords if keyword in text_lower)
    base_score += keyword_matches * 10

    return min(100, max(20, base_score))  # Minimum 20, maximum 100

def estimate_completeness(user_answer: str, expected_answer: str) -> float:
    """
    Estimate how complete the answer is

    Args:
        user_answer: User's response
        expected_answer: Expected response

    Returns:
        Completeness score (0-100)
    """
    user_words = len(user_answer.split())
    expected_words = len(expected_answer.split())

    # Base completeness on length ratio
    if expected_words == 0:
        return 50

    length_completeness = min(100, (user_words / expected_words) * 100)

    # Adjust for very short or very long responses
    if user_words < 20:
        length_completeness *= 0.7  # Penalize very short responses
    elif user_words > expected_words * 2:
        length_completeness = min(length_completeness, 90)  # Cap very long responses

    return length_completeness

def extract_concepts(text: str) -> List[str]:
    """
    Extract main concepts from the text

    Args:
        text: Input text

    Returns:
        List of main concepts
    """
    # Simple approach: look for important phrases
    concepts = []

    # Look for definition patterns
    if 'is a' in text.lower() or 'is an' in text.lower():
        concepts.append('definition provided')

    # Look for example patterns
    if any(phrase in text.lower() for phrase in ['for example', 'such as', 'like', 'including']):
        concepts.append('examples given')

    # Look for comparison patterns
    if any(phrase in text.lower() for phrase in ['difference', 'compared to', 'versus', 'better than']):
        concepts.append('comparison made')

    # Look for process descriptions
    if any(phrase in text.lower() for phrase in ['first', 'then', 'next', 'finally', 'process']):
        concepts.append('process described')

    return concepts

def count_examples(text: str) -> int:
    """
    Count the number of examples in the text

    Args:
        text: Input text

    Returns:
        Number of examples
    """
    example_indicators = ['for example', 'such as', 'like', 'including', 'instance']
    count = 0

    text_lower = text.lower()
    for indicator in example_indicators:
        count += text_lower.count(indicator)

    return count

def has_structure(text: str) -> bool:
    """
    Check if the response has good structure

    Args:
        text: Input text

    Returns:
        True if structured, False otherwise
    """
    # Look for structural indicators
    structure_indicators = [
        'first', 'second', 'third', 'firstly', 'secondly',
        'next', 'then', 'finally', 'in conclusion',
        'on one hand', 'on the other hand', 'however', 'therefore'
    ]

    text_lower = text.lower()
    structure_count = sum(1 for indicator in structure_indicators if indicator in text_lower)

    return structure_count >= 2

def generate_improvement_suggestions(user_answer: str, keyword_coverage: float, grammar_score: float, word_count: int) -> List[str]:
    """
    Generate improvement suggestions based on analysis

    Args:
        user_answer: User's response
        keyword_coverage: Percentage of expected keywords covered
        grammar_score: Grammar quality score
        word_count: Number of words in response

    Returns:
        List of improvement suggestions
    """
    suggestions = []

    if keyword_coverage < 50:
        suggestions.append("Include more relevant technical terms and concepts in your answer")

    if grammar_score < 60:
        suggestions.append("Focus on clearer sentence structure and grammar")

    if word_count < 30:
        suggestions.append("Provide more detailed explanations and examples")

    if word_count < 50 and not has_structure(user_answer):
        suggestions.append("Organize your response with clear structure and examples")

    if count_examples(user_answer) == 0:
        suggestions.append("Include specific examples to illustrate your points")

    if not suggestions:
        suggestions.append("Good response! Consider adding more specific examples for even better clarity")

    return suggestions

def analyze_interview_answer_lightweight(user_answer: str, expected_answer: str, question: str, role: str) -> Dict:
    """
    Main function for lightweight answer analysis
    This is a drop-in replacement for the heavy AI version

    Args:
        user_answer: The user's response
        expected_answer: Expected/sample answer
        question: The question that was asked
        role: The role being interviewed for

    Returns:
        Answer analysis results
    """
    logger.info(f"Performing lightweight answer analysis for {role} role")
    return analyze_answer_basic(user_answer, expected_answer, question, role)