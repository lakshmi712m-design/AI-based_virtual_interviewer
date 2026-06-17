"""
Answer Analysis Module for Interview Tool
Evaluates answer accuracy, completeness, and technical correctness
"""

import openai
import json
import re
import logging
from typing import Dict, List, Optional, Tuple
from sentence_transformers import SentenceTransformer
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import spacy
from textstat import flesch_reading_ease, flesch_kincaid_grade
import language_tool_python

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AnswerAnalyzer:
    """
    Analyzes interview answers for accuracy, completeness, and technical correctness
    """
    
    def __init__(self, openai_api_key: Optional[str] = None):
        """
        Initialize answer analyzer with required models
        
        Args:
            openai_api_key: OpenAI API key for advanced analysis
        """
        # Initialize models
        try:
            # Load sentence transformer for semantic similarity
            self.similarity_model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("Loaded sentence similarity model")
            
            # Load spaCy for NLP analysis
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("Loaded spaCy model")
            
            # Initialize grammar checker (optional - requires Java)
            try:
                self.grammar_checker = language_tool_python.LanguageTool('en-US')
                logger.info("Initialized LanguageTool grammar checker")
            except Exception as java_error:
                logger.warning(f"LanguageTool grammar checker not available (requires Java): {java_error}")
                self.grammar_checker = None
            
            # Set up OpenAI if API key provided
            if openai_api_key:
                openai.api_key = openai_api_key
                self.openai_enabled = True
                logger.info("OpenAI API configured")
            else:
                self.openai_enabled = False
                logger.warning("OpenAI API not configured - advanced analysis unavailable")
                
        except Exception as e:
            logger.error(f"Error initializing models: {e}")
            raise
    
    def evaluate_answer(self, user_answer: str, expected_answer: str,
                       question: str, role: str) -> Dict:
        """
        Comprehensive answer evaluation
        
        Args:
            user_answer: Candidate's transcribed answer
            expected_answer: Model/expected answer from database
            question: The interview question
            role: Job role (e.g., "Frontend Developer")

        Returns:
            Dict containing comprehensive evaluation results
        """
        try:
            logger.info(f"Evaluating answer for {role} question")
            
            # Basic validation
            if not user_answer or not user_answer.strip():
                return self._get_empty_answer_result()
            
            # Core analysis components
            semantic_analysis = self._analyze_semantic_similarity(user_answer, expected_answer)
            technical_analysis = self._analyze_technical_accuracy(user_answer, expected_answer, role)
            completeness_analysis = self._analyze_completeness(user_answer, expected_answer)
            grammar_analysis = self._analyze_advanced_grammar(user_answer)
            readability_analysis = self._analyze_readability(user_answer)
            
            # Advanced AI analysis (if OpenAI available)
            ai_analysis = {}
            if self.openai_enabled:
                ai_analysis = self._analyze_with_openai(
                    user_answer, expected_answer, question, role
                )
            
            # Calculate overall scores
            overall_scores = self._calculate_overall_scores(
                semantic_analysis, technical_analysis, completeness_analysis,
                grammar_analysis, ai_analysis
            )
            
            # Generate recommendations
            recommendations = self._generate_recommendations(
                semantic_analysis.get('similarity_score', 0),
                technical_analysis.get('accuracy_percentage', 0),
                grammar_analysis.get('grammar_score', 0),
                completeness_analysis.get('overall_completeness', 0),
                role
            )
            
            return {
                'semantic_similarity': semantic_analysis,
                'technical_accuracy': technical_analysis,
                'completeness': completeness_analysis,
                'grammar_quality': grammar_analysis,
                'readability': readability_analysis,
                'ai_evaluation': ai_analysis,
                'overall_scores': overall_scores,
                'recommendations': recommendations,
                'metadata': {
                    'question': question,
                    'role': role,
                    'answer_length': len(user_answer.split()),
                    'expected_length': len(expected_answer.split())
                }
            }
            
        except Exception as e:
            logger.error(f"Answer evaluation failed: {e}")
            return self._get_error_result(str(e))
    
    def _analyze_semantic_similarity(self, user_answer: str, expected_answer: str) -> Dict:
        """Analyze semantic similarity between user and expected answers"""
        try:
            # Encode sentences
            user_embedding = self.similarity_model.encode([user_answer])
            expected_embedding = self.similarity_model.encode([expected_answer])
            
            # Calculate cosine similarity
            similarity_score = cosine_similarity(user_embedding, expected_embedding)[0][0]
            similarity_percentage = float(similarity_score * 100)
            
            # Determine similarity level
            if similarity_percentage >= 80:
                similarity_level = "excellent"
                explanation = "Answer closely matches expected response"
            elif similarity_percentage >= 65:
                similarity_level = "good"
                explanation = "Answer covers most key concepts"
            elif similarity_percentage >= 50:
                similarity_level = "fair"
                explanation = "Answer partially addresses the question"
            else:
                similarity_level = "poor"
                explanation = "Answer diverges significantly from expected response"
            
            # Extract key concepts
            user_concepts = self._extract_key_concepts(user_answer)
            expected_concepts = self._extract_key_concepts(expected_answer)
            
            # Concept coverage analysis
            concept_coverage = self._analyze_concept_coverage(user_concepts, expected_concepts)
            
            return {
                'similarity_score': round(similarity_percentage, 2),
                'similarity_level': similarity_level,
                'explanation': explanation,
                'concept_coverage': concept_coverage,
                'user_concepts': user_concepts,
                'expected_concepts': expected_concepts
            }
            
        except Exception as e:
            logger.error(f"Semantic similarity analysis failed: {e}")
            return {
                'similarity_score': 0.0,
                'similarity_level': 'unknown',
                'explanation': f'Analysis failed: {str(e)}',
                'concept_coverage': {'covered': [], 'missing': [], 'coverage_percentage': 0.0}
            }
    
    def _analyze_technical_accuracy(self, user_answer: str, expected_answer: str, role: str) -> Dict:
        """Analyze technical accuracy of the answer"""
        try:
            # Extract technical terms and concepts
            user_tech_terms = self._extract_technical_terms(user_answer, role)
            expected_tech_terms = self._extract_technical_terms(expected_answer, role)
            
            # Calculate technical term accuracy
            correct_terms = set(user_tech_terms) & set(expected_tech_terms)
            incorrect_terms = set(user_tech_terms) - set(expected_tech_terms)
            missing_terms = set(expected_tech_terms) - set(user_tech_terms)
            
            # Calculate accuracy metrics
            if len(expected_tech_terms) > 0:
                accuracy_percentage = len(correct_terms) / len(expected_tech_terms) * 100
            else:
                accuracy_percentage = 100 if len(user_tech_terms) == 0 else 50
            
            # Check for technical misconceptions
            misconceptions = self._detect_technical_misconceptions(user_answer, role)
            
            # Assess technical depth
            technical_terms = self._extract_technical_terms(user_answer, role)
            depth_score = self._assess_technical_depth(technical_terms, role)
            
            return {
                'accuracy_percentage': round(accuracy_percentage, 2),
                'correct_terms': list(correct_terms),
                'incorrect_terms': list(incorrect_terms),
                'missing_terms': list(missing_terms),
                'misconceptions': misconceptions,
                'technical_depth': depth_score,
                'technical_terms_used': user_tech_terms,
                'expected_technical_terms': expected_tech_terms
            }
            
        except Exception as e:
            logger.error(f"Technical accuracy analysis failed: {e}")
            return {
                'accuracy_percentage': 0.0,
                'correct_terms': [],
                'incorrect_terms': [],
                'missing_terms': [],
                'misconceptions': [],
                'technical_depth': {'score': 0, 'level': 'unknown'}
            }
    
    def _analyze_completeness(self, user_answer: str, expected_answer: str) -> Dict:
        """Analyze how complete the answer is compared to expected response"""
        try:
            # Split answers into key points/sentences
            user_points = self._extract_key_points(user_answer)
            expected_points = self._extract_key_points(expected_answer)
            
            # Calculate structural completeness
            if len(expected_points) > 0:
                structural_completeness = min(len(user_points) / len(expected_points) * 100, 100)
            else:
                structural_completeness = 100 if len(user_points) > 0 else 0
            
            # Analyze content coverage using semantic similarity
            covered_points = []
            uncovered_points = []
            
            for expected_point in expected_points:
                max_similarity = 0
                best_match = None
                
                for user_point in user_points:
                    similarity = cosine_similarity(
                        self.similarity_model.encode([user_point]),
                        self.similarity_model.encode([expected_point])
                    )[0][0]
                    
                    if similarity > max_similarity:
                        max_similarity = similarity
                        best_match = user_point
                
                if max_similarity > 0.6:  # Threshold for considering a point covered
                    covered_points.append({
                        'expected': expected_point,
                        'user_response': best_match,
                        'similarity': round(float(max_similarity * 100), 2)
                    })
                else:
                    uncovered_points.append(expected_point)
            
            # Calculate content completeness
            if len(expected_points) > 0:
                content_completeness = len(covered_points) / len(expected_points) * 100
            else:
                content_completeness = 100
            
            # Overall completeness score
            overall_completeness = (structural_completeness * 0.3 + content_completeness * 0.7)
            
            # Assess answer depth
            depth_assessment = self._assess_answer_depth(user_answer, expected_answer)
            
            return {
                'overall_completeness': round(overall_completeness, 2),
                'structural_completeness': round(structural_completeness, 2),
                'content_completeness': round(content_completeness, 2),
                'covered_points': covered_points,
                'uncovered_points': uncovered_points,
                'depth_assessment': depth_assessment,
                'user_points_count': len(user_points),
                'expected_points_count': len(expected_points)
            }
            
        except Exception as e:
            logger.error(f"Completeness analysis failed: {e}")
            return {
                'overall_completeness': 0.0,
                'structural_completeness': 0.0,
                'content_completeness': 0.0,
                'covered_points': [],
                'uncovered_points': [],
                'depth_assessment': {'score': 0, 'level': 'unknown'}
            }
    
    def _analyze_advanced_grammar(self, text: str) -> Dict:
        """Advanced grammar analysis using language_tool_python"""
        try:
            # Check if grammar checker is available
            if self.grammar_checker is None:
                # Fallback to basic grammar analysis
                return self._basic_grammar_analysis(text)

            # Check grammar errors
            errors = self.grammar_checker.check(text)
            
            # Categorize errors
            error_categories = {
                'spelling': [],
                'grammar': [],
                'style': [],
                'punctuation': []
            }
            
            for error in errors:
                category = self._categorize_grammar_error(error)
                error_categories[category].append({
                    'message': error.message,
                    'context': error.context,
                    'suggestions': error.replacements[:3],  # Top 3 suggestions
                    'offset': error.offset,
                    'length': error.errorLength
                })
            
            # Calculate grammar score
            total_words = len(text.split())
            total_errors = len(errors)
            
            if total_words > 0:
                error_rate = total_errors / total_words
                grammar_score = max(0, 100 - (error_rate * 200))  # Penalize errors
            else:
                grammar_score = 0
            
            # Grammar quality assessment
            if grammar_score >= 90:
                quality_level = "excellent"
            elif grammar_score >= 75:
                quality_level = "good"
            elif grammar_score >= 60:
                quality_level = "fair"
            else:
                quality_level = "poor"
            
            return {
                'grammar_score': round(grammar_score, 2),
                'quality_level': quality_level,
                'total_errors': total_errors,
                'error_rate': round(error_rate * 100, 2) if total_words > 0 else 0,
                'error_categories': error_categories,
                'word_count': total_words
            }
            
        except Exception as e:
            logger.error(f"Advanced grammar analysis failed: {e}")
            return self._basic_grammar_analysis(text)

    def _basic_grammar_analysis(self, text: str) -> Dict:
        """Basic grammar analysis fallback when LanguageTool is not available"""
        try:
            # Basic text quality metrics
            words = text.split()
            sentences = [s.strip() for s in text.split('.') if s.strip()]

            # Calculate basic scores
            word_count = len(words)
            sentence_count = len(sentences)
            avg_words_per_sentence = word_count / sentence_count if sentence_count > 0 else 0

            # Simple grammar scoring based on text structure
            grammar_score = 70.0  # Base score

            # Adjust for sentence length (too short or too long is bad)
            if 8 <= avg_words_per_sentence <= 20:
                grammar_score += 10
            elif avg_words_per_sentence < 4:
                grammar_score -= 15
            elif avg_words_per_sentence > 30:
                grammar_score -= 10

            # Check for basic punctuation
            if text.count('.') >= sentence_count - 1:
                grammar_score += 5

            # Check for proper capitalization at sentence starts
            proper_caps = sum(1 for s in sentences if s and s[0].isupper())
            cap_ratio = proper_caps / sentence_count if sentence_count > 0 else 0
            grammar_score += cap_ratio * 10

            # Quality level assessment
            if grammar_score >= 85:
                quality_level = "good"
            elif grammar_score >= 70:
                quality_level = "fair"
            else:
                quality_level = "poor"

            return {
                'grammar_score': min(100, max(0, grammar_score)),
                'quality_level': quality_level,
                'total_errors': 0,
                'error_rate': 0.0,
                'error_categories': {
                    'spelling': [],
                    'grammar': [],
                    'style': [],
                    'punctuation': []
                },
                'word_count': word_count,
                'analysis_method': 'basic_fallback',
                'reading_level': {
                    'grade_level': max(1, min(12, avg_words_per_sentence)),
                    'reading_ease': min(100, max(0, 100 - avg_words_per_sentence * 2))
                },
                'improvement_suggestions': ['Advanced grammar checking unavailable (requires Java)']
            }

        except Exception as e:
            logger.error(f"Basic grammar analysis failed: {e}")
            return {
                'grammar_score': 50.0,
                'quality_level': 'unknown',
                'total_errors': 0,
                'error_rate': 0,
                'error_categories': {'spelling': [], 'grammar': [], 'style': [], 'punctuation': []},
                'word_count': len(text.split()) if text else 0,
                'analysis_method': 'error_fallback'
            }
    
    def _analyze_readability(self, text: str) -> Dict:
        """Analyze text readability and complexity"""
        try:
            if not text or len(text.strip()) < 10:
                return {
                    'flesch_ease': 0,
                    'flesch_kincaid_grade': 0,
                    'readability_level': 'unknown',
                    'complexity': 'unknown'
                }
            
            # Calculate readability metrics
            flesch_ease = flesch_reading_ease(text)
            fk_grade = flesch_kincaid_grade(text)
            
            # Determine readability level
            if flesch_ease >= 80:
                readability_level = "very_easy"
            elif flesch_ease >= 65:
                readability_level = "easy"
            elif flesch_ease >= 50:
                readability_level = "moderate"
            elif flesch_ease >= 30:
                readability_level = "difficult"
            else:
                readability_level = "very_difficult"
            
            # Assess complexity for interview context
            if fk_grade <= 8:
                complexity = "basic"
            elif fk_grade <= 12:
                complexity = "intermediate"
            elif fk_grade <= 16:
                complexity = "advanced"
            else:
                complexity = "expert"
            
            return {
                'flesch_ease': round(flesch_ease, 2),
                'flesch_kincaid_grade': round(fk_grade, 2),
                'readability_level': readability_level,
                'complexity': complexity
            }
            
        except Exception as e:
            logger.error(f"Readability analysis failed: {e}")
            return {
                'flesch_ease': 50,
                'flesch_kincaid_grade': 10,
                'readability_level': 'moderate',
                'complexity': 'intermediate'
            }
    
    def _analyze_with_openai(self, user_answer: str, expected_answer: str,
                           question: str, role: str) -> Dict:
        """Advanced AI-powered analysis using OpenAI"""
        if not self.openai_enabled:
            return {'ai_enabled': False, 'message': 'OpenAI API not configured'}
        
        try:
            prompt = f"""
            As an expert technical interviewer for {role} positions, evaluate this interview answer:

            Question: {question}
            Expected Answer: {expected_answer}
            Candidate's Answer: {user_answer}

            Please provide a detailed evaluation in JSON format with the following structure:
            {{
                "content_accuracy": {{
                    "score": 0-100,
                    "explanation": "detailed explanation"
                }},
                "technical_correctness": {{
                    "score": 0-100,
                    "correct_concepts": ["list of correct technical concepts"],
                    "incorrect_concepts": ["list of incorrect concepts"],
                    "missing_concepts": ["list of missing key concepts"]
                }},
                "depth_and_insight": {{
                    "score": 0-100,
                    "shows_deep_understanding": true/false,
                    "provides_examples": true/false,
                    "demonstrates_experience": true/false
                }},
                "communication_clarity": {{
                    "score": 0-100,
                    "structure": "poor/fair/good/excellent",
                    "clarity": "poor/fair/good/excellent"
                }},
                "overall_assessment": {{
                    "score": 0-100,
                    "recommendation": "strong_pass/pass/borderline/fail",
                    "key_strengths": ["strength1", "strength2"],
                    "areas_for_improvement": ["area1", "area2"]
                }},
                "follow_up_questions": ["suggested follow-up question 1", "suggested follow-up question 2"]
            }}
            
            Rate this question for a {role} position.
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert technical interviewer with deep knowledge across all technology roles."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )
            
            # Parse JSON response
            ai_evaluation = json.loads(response.choices[0].message.content)
            ai_evaluation['ai_enabled'] = True
            
            return ai_evaluation
            
        except Exception as e:
            logger.error(f"OpenAI analysis failed: {e}")
            return {
                'ai_enabled': True,
                'error': str(e),
                'message': 'AI analysis failed, falling back to standard evaluation'
            }
    
    def _extract_key_concepts(self, text: str) -> List[str]:
        """Extract key concepts using spaCy NLP"""
        try:
            doc = self.nlp(text)
            
            # Extract important terms (nouns, proper nouns, technical terms)
            concepts = []
            for token in doc:
                if (token.pos_ in ['NOUN', 'PROPN'] and 
                    len(token.text) > 2 and 
                    not token.is_stop and 
                    not token.is_punct):
                    concepts.append(token.lemma_.lower())
            
            # Extract noun phrases
            for chunk in doc.noun_chunks:
                if len(chunk.text) > 3:
                    concepts.append(chunk.text.lower().strip())
            
            return list(set(concepts))
            
        except Exception as e:
            logger.error(f"Concept extraction failed: {e}")
            return []
    
    def _extract_technical_terms(self, text: str, role: str) -> List[str]:
        """Extract technical terms specific to the role"""
        # Define role-specific technical vocabularies
        role_vocabularies = {
            'Frontend Developer': [
                'html', 'css', 'javascript', 'react', 'vue', 'angular', 'dom', 'api',
                'responsive', 'bootstrap', 'sass', 'webpack', 'npm', 'typescript',
                'jsx', 'hooks', 'component', 'state', 'props', 'virtual dom', 'spa'
            ],
            'Backend Developer': [
                'sql', 'nosql', 'database', 'api', 'rest', 'graphql', 'microservices',
                'authentication', 'authorization', 'oauth', 'jwt', 'crud', 'orm',
                'caching', 'redis', 'mongodb', 'postgresql', 'mysql', 'docker'
            ],
            'Data Scientist': [
                'machine learning', 'deep learning', 'neural network', 'algorithm',
                'regression', 'classification', 'clustering', 'pandas', 'numpy',
                'scikit-learn', 'tensorflow', 'pytorch', 'statistics', 'probability'
            ],
            'Full Stack Developer': [
                'frontend', 'backend', 'database', 'api', 'javascript', 'python',
                'react', 'node.js', 'sql', 'git', 'deployment', 'cloud', 'devops'
            ]
        }
        
        # Get vocabulary for the role
        vocabulary = role_vocabularies.get(role, [])
        
        # Extract technical terms from text
        text_lower = text.lower()
        found_terms = []
        
        for term in vocabulary:
            if term in text_lower:
                found_terms.append(term)
        
        # Also extract general technical terms using NLP
        doc = self.nlp(text)
        for ent in doc.ents:
            if ent.label_ in ['ORG', 'PRODUCT', 'LANGUAGE']:  # Organizations, products, languages
                found_terms.append(ent.text.lower())
        
        return list(set(found_terms))
    
    def _calculate_overall_scores(self, semantic_analysis: Dict, technical_analysis: Dict,
                                completeness_analysis: Dict, grammar_analysis: Dict,
                                ai_analysis: Dict) -> Dict:
        """Calculate overall evaluation scores"""
        try:
            # Weight different components based on importance
            weights = {
                'semantic_similarity': 0.25,
                'technical_accuracy': 0.30,
                'completeness': 0.25,
                'grammar_quality': 0.10,
                'ai_evaluation': 0.10 if ai_analysis.get('ai_enabled') else 0.0
            }
            
            # Adjust weights if AI analysis not available
            if not ai_analysis.get('ai_enabled'):
                weights['semantic_similarity'] = 0.30
                weights['technical_accuracy'] = 0.35
                weights['completeness'] = 0.25
                weights['grammar_quality'] = 0.10
            
            # Calculate weighted score
            total_score = 0
            component_scores = {
                'semantic_similarity': semantic_analysis.get('similarity_score', 0),
                'technical_accuracy': technical_analysis.get('accuracy_percentage', 0),
                'completeness': completeness_analysis.get('overall_completeness', 0),
                'grammar_quality': grammar_analysis.get('grammar_score', 0)
            }
            
            if ai_analysis.get('ai_enabled') and 'overall_assessment' in ai_analysis:
                component_scores['ai_evaluation'] = ai_analysis['overall_assessment'].get('score', 0)
            
            for component, score in component_scores.items():
                total_score += score * weights[component]
            
            # Determine overall rating
            if total_score >= 85:
                rating = "excellent"
                recommendation = "strong_pass"
            elif total_score >= 75:
                rating = "good"
                recommendation = "pass"
            elif total_score >= 60:
                rating = "fair"
                recommendation = "borderline"
            else:
                rating = "poor"
                recommendation = "fail"
            
            return {
                'total_score': round(total_score, 2),
                'rating': rating,
                'recommendation': recommendation,
                'component_scores': component_scores,
                'weights_used': weights
            }
            
        except Exception as e:
            logger.error(f"Score calculation failed: {e}")
            return {
                'total_score': 0.0,
                'rating': 'unknown',
                'recommendation': 'review_required',
                'component_scores': {},
                'weights_used': {}
            }
    
    # Additional helper methods would go here...
    # (truncated for brevity, but would include all the remaining helper methods)
    
    def _get_empty_answer_result(self) -> Dict:
        """Return result for empty answers"""
        return {
            'semantic_similarity': {'similarity_score': 0.0, 'similarity_level': 'poor'},
            'technical_accuracy': {'accuracy_percentage': 0.0},
            'completeness': {'overall_completeness': 0.0},
            'grammar_quality': {'grammar_score': 0.0},
            'overall_scores': {'total_score': 0.0, 'rating': 'poor', 'recommendation': 'fail'},
            'recommendations': ['Answer was empty or too short', 'Please provide a complete response'],
            'error': 'Empty answer provided'
        }
    
    def _get_error_result(self, error_message: str) -> Dict:
        """Return result when analysis fails"""
        return {
            'semantic_similarity': {'similarity_score': 0.0, 'similarity_level': 'unknown'},
            'technical_accuracy': {'accuracy_percentage': 0.0},
            'completeness': {'overall_completeness': 0.0},
            'grammar_quality': {'grammar_score': 0.0},
            'overall_scores': {'total_score': 0.0, 'rating': 'unknown', 'recommendation': 'review_required'},
            'recommendations': ['Analysis failed - manual review required'],
            'error': error_message
        }

    def _analyze_concept_coverage(self, user_concepts: List[str], expected_concepts: List[str]) -> Dict:
        """Analyze how well the user's answer covers expected concepts"""
        if not expected_concepts:
            return {
                'covered': user_concepts,
                'missing': [],
                'coverage_percentage': 100.0,
                'extra_concepts': []
            }

        covered = [concept for concept in expected_concepts if concept in user_concepts]
        missing = [concept for concept in expected_concepts if concept not in user_concepts]
        extra = [concept for concept in user_concepts if concept not in expected_concepts]

        coverage_percentage = (len(covered) / len(expected_concepts)) * 100 if expected_concepts else 0.0

        return {
            'covered': covered,
            'missing': missing,
            'coverage_percentage': coverage_percentage,
            'extra_concepts': extra
        }

    def _detect_technical_misconceptions(self, user_answer: str, role: str) -> List[str]:
        """Basic misconception detection"""
        misconceptions = []
        user_answer_lower = user_answer.lower()

        # Basic misconception patterns for different roles
        common_misconceptions = {
            'Frontend Developer': [
                ('virtual dom is the real dom', 'Virtual DOM is not the real DOM'),
                ('react is a framework', 'React is a library, not a framework'),
                ('jquery is modern', 'jQuery is considered legacy technology')
            ],
            'Backend Developer': [
                ('sql injection is not important', 'SQL injection is a critical security concern'),
                ('nosql is always better', 'NoSQL is not always superior to SQL databases')
            ]
        }

        role_misconceptions = common_misconceptions.get(role, [])
        for pattern, correction in role_misconceptions:
            if pattern in user_answer_lower:
                misconceptions.append(correction)

        return misconceptions

    def _extract_key_points(self, text: str) -> List[str]:
        """Extract key points from text"""
        try:
            doc = self.nlp(text)

            # Extract sentences as key points
            sentences = [sent.text.strip() for sent in doc.sents if len(sent.text.strip()) > 10]

            # Extract noun phrases as potential key concepts
            noun_phrases = [chunk.text.lower().strip() for chunk in doc.noun_chunks
                          if len(chunk.text.strip()) > 3]

            # Combine and deduplicate
            key_points = list(set(sentences[:5] + noun_phrases[:10]))  # Limit to prevent explosion

            return key_points

        except Exception as e:
            logger.error(f"Key point extraction failed: {e}")
            # Simple fallback - split by sentences
            sentences = [s.strip() for s in text.split('.') if len(s.strip()) > 10]
            return sentences[:5]

    def _assess_technical_depth(self, technical_terms: List[str], role: str) -> Dict:
        """Assess the technical depth of the answer"""
        role_vocabularies = {
            'Frontend Developer': 50,  # Expected number of technical terms
            'Backend Developer': 60,
            'Full Stack Developer': 70,
            'DevOps Engineer': 55
        }

        expected_terms = role_vocabularies.get(role, 50)
        depth_ratio = len(technical_terms) / expected_terms if expected_terms > 0 else 0
        depth_score = min(100, depth_ratio * 100)

        if depth_score >= 80:
            level = "expert"
        elif depth_score >= 60:
            level = "intermediate"
        elif depth_score >= 40:
            level = "basic"
        else:
            level = "novice"

        return {
            'score': depth_score,
            'level': level,
            'technical_terms_count': len(technical_terms),
            'expected_terms': expected_terms
        }

    def _assess_answer_depth(self, key_points: List[str], expected_points: List[str]) -> Dict:
        """Assess the depth of answer coverage"""
        if not expected_points:
            return {'score': 80, 'level': 'adequate', 'detail_level': 'moderate'}

        coverage_ratio = len(key_points) / len(expected_points) if expected_points else 0
        depth_score = min(100, coverage_ratio * 100)

        if depth_score >= 80:
            level = "comprehensive"
            detail = "detailed"
        elif depth_score >= 60:
            level = "adequate"
            detail = "moderate"
        elif depth_score >= 40:
            level = "basic"
            detail = "limited"
        else:
            level = "insufficient"
            detail = "minimal"

        return {
            'score': depth_score,
            'level': level,
            'detail_level': detail,
            'points_covered': len(key_points),
            'expected_points': len(expected_points)
        }

    def _generate_recommendations(self, semantic_score: float, technical_score: float,
                                 grammar_score: float, completeness_score: float,
                                 role: str = None) -> List[str]:
        """Generate improvement recommendations based on scores"""
        recommendations = []

        if semantic_score < 60:
            recommendations.append("Focus on understanding core concepts and their relationships")

        if technical_score < 60:
            recommendations.append("Study technical terminology and best practices for this role")

        if grammar_score < 70:
            recommendations.append("Improve communication clarity and grammar")

        if completeness_score < 60:
            recommendations.append("Provide more comprehensive answers with examples")

        if not recommendations:
            recommendations.append("Great job! Continue practicing to maintain this level")

        return recommendations

# Convenience function for easy integration
def analyze_interview_answer(user_answer: str, expected_answer: str,
                           question: str, role: str,
                           openai_api_key: Optional[str] = None) -> Dict:
    """
    Comprehensive interview answer analysis

    Args:
        user_answer: Candidate's transcribed answer
        expected_answer: Expected/model answer
        question: Interview question
        role: Job role being interviewed for
        openai_api_key: Optional OpenAI API key for advanced analysis

    Returns:
        Dict containing comprehensive answer evaluation
    """
    # Auto-read OpenAI API key from environment if not provided
    if openai_api_key is None:
        import os
        openai_api_key = os.getenv('OPENAI_API_KEY')
        if openai_api_key:
            logger.info("Using OpenAI API key from environment for answer analysis")
        else:
            logger.warning("No OpenAI API key found in environment - advanced analysis will be disabled")

    analyzer = AnswerAnalyzer(openai_api_key)
    return analyzer.evaluate_answer(user_answer, expected_answer, question, role)

if __name__ == "__main__":
    # Test the analyzer
    test_user_answer = "React uses a virtual DOM to optimize rendering performance. It compares the virtual DOM with the previous version and only updates changed parts."
    test_expected_answer = "The Virtual DOM is a JavaScript representation of the actual DOM. React uses it to optimize rendering by comparing the virtual DOM with the previous version and only updating the parts that changed through a process called reconciliation."
    test_question = "What is the Virtual DOM in React?"
    
    result = analyze_interview_answer(
        test_user_answer, test_expected_answer, 
        test_question, "Frontend Developer", "intermediate"
    )
    
    print(json.dumps(result, indent=2))