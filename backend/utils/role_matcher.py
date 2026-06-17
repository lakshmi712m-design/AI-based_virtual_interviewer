"""
Role matching utility to suggest job roles based on skills and experience
"""

import re
from collections import Counter

# Define role categories with their associated skills
ROLE_SKILLS_MAP = {
    'Frontend Developer': {
        'required': ['html', 'css', 'javascript'],
        'preferred': ['react', 'angular', 'vue', 'typescript', 'sass', 'webpack', 'bootstrap'],
        'experience_range': (0, 10)
    },
    'Backend Developer': {
        'required': ['python', 'java', 'nodejs', 'php', 'c#'],
        'preferred': ['django', 'flask', 'spring', 'express', 'laravel', 'asp.net', 'rest api'],
        'experience_range': (0, 10)
    },
    'Full Stack Developer': {
        'required': ['html', 'css', 'javascript'],
        'preferred': ['react', 'angular', 'vue', 'nodejs', 'python', 'java', 'django', 'flask'],
        'experience_range': (1, 10)
    },
    'Data Scientist': {
        'required': ['python', 'r', 'sql'],
        'preferred': ['pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'matplotlib', 'jupyter'],
        'experience_range': (0, 10)
    },
    'Data Analyst': {
        'required': ['excel'],  # Most basic requirement
        'preferred': ['sql', 'python', 'r', 'tableau', 'power bi', 'pandas', 'numpy', 'data analysis', 
                     'data visualization', 'dashboards', 'reporting', 'pivot tables', 'charts'],
        'experience_range': (0, 8)
    },
    'DevOps Engineer': {
        'required': ['linux', 'docker', 'git'],
        'preferred': ['kubernetes', 'aws', 'azure', 'jenkins', 'terraform', 'ansible', 'ci/cd'],
        'experience_range': (1, 10)
    },
    'Mobile Developer': {
        'required': ['android', 'ios', 'react native', 'flutter'],
        'preferred': ['swift', 'kotlin', 'java', 'typescript', 'xamarin'],
        'experience_range': (0, 8)
    },
    'QA Engineer': {
        'required': ['testing', 'selenium'],
        'preferred': ['java', 'python', 'javascript', 'cypress', 'junit', 'testng', 'automation'],
        'experience_range': (0, 8)
    },
    'Software Architect': {
        'required': ['java', 'python', 'c#', 'design patterns'],
        'preferred': ['microservices', 'rest api', 'system design', 'cloud', 'docker', 'kubernetes'],
        'experience_range': (5, 15)
    },
    'Machine Learning Engineer': {
        'required': ['python', 'machine learning'],
        'preferred': ['tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy', 'docker', 'aws'],
        'experience_range': (2, 10)
    },
    'Cloud Engineer': {
        'required': ['aws', 'azure', 'gcp'],
        'preferred': ['docker', 'kubernetes', 'terraform', 'linux', 'python', 'bash'],
        'experience_range': (1, 10)
    },
    'Product Manager': {
        'required': ['agile', 'scrum'],
        'preferred': ['jira', 'confluence', 'product management', 'user research', 'analytics'],
        'experience_range': (2, 15)
    },
    'Business Analyst': {
        'required': ['excel'],  # Most basic requirement
        'preferred': ['sql', 'tableau', 'power bi', 'jira', 'confluence', 'agile', 'scrum', 
                     'business analysis', 'financial analysis', 'data analysis', 'reporting',
                     'project management', 'risk management', 'mba', 'finance'],
        'experience_range': (0, 10)
    },
    'Financial Analyst': {
        'required': ['excel', 'finance'],
        'preferred': ['financial analysis', 'investment banking', 'budgets', 'cash flows',
                     'financial reports', 'risk management', 'audit', 'mba', 'tally'],
        'experience_range': (0, 8)
    },
    'Cybersecurity Analyst': {
        'required': ['cybersecurity', 'security'],
        'preferred': ['penetration testing', 'incident response', 'risk assessment', 'compliance'],
        'experience_range': (1, 10)
    },
    'Database Administrator': {
        'required': ['mysql', 'postgresql', 'oracle', 'sql server'],
        'preferred': ['database optimization', 'backup', 'recovery', 'performance tuning'],
        'experience_range': (1, 12)
    },
    'Sales Representative': {
        'required': ['sales', 'communication'],
        'preferred': ['crm', 'salesforce', 'lead generation', 'customer relationship management',
                     'negotiation', 'b2b sales', 'b2c sales', 'cold calling', 'prospecting',
                     'account management', 'business development'],
        'experience_range': (0, 10)
    },
    'Sales Manager': {
        'required': ['sales', 'management'],
        'preferred': ['team leadership', 'sales strategy', 'crm', 'salesforce', 'account management',
                     'business development', 'partnerships', 'negotiation', 'revenue growth'],
        'experience_range': (2, 15)
    },
    'Marketing Specialist': {
        'required': ['marketing'],
        'preferred': ['digital marketing', 'social media marketing', 'content marketing',
                     'email marketing', 'seo', 'sem', 'google ads', 'facebook ads',
                     'campaign management', 'brand management', 'market research'],
        'experience_range': (0, 8)
    },
    'Digital Marketing Manager': {
        'required': ['marketing', 'digital marketing'],
        'preferred': ['seo', 'sem', 'google ads', 'facebook ads', 'social media marketing',
                     'content marketing', 'email marketing', 'conversion optimization',
                     'analytics', 'campaign management', 'lead generation'],
        'experience_range': (1, 10)
    },
    'Business Development Manager': {
        'required': ['business development', 'sales'],
        'preferred': ['partnerships', 'negotiation', 'market research', 'strategic planning',
                     'customer acquisition', 'crm', 'account management', 'mba'],
        'experience_range': (2, 12)
    },
    'Account Manager': {
        'required': ['account management', 'customer relationship management'],
        'preferred': ['sales', 'crm', 'salesforce', 'negotiation', 'business development',
                     'client relations', 'project management', 'communication'],
        'experience_range': (1, 10)
    }
}

def normalize_skill(skill):
    """Normalize skill name for matching"""
    return skill.lower().strip()

def calculate_role_match_score(user_skills, experience_years, role_name, role_config):
    """
    Calculate match score for a specific role
    Returns score between 0 and 100
    """
    normalized_user_skills = [normalize_skill(skill) for skill in user_skills]
    
    # Check required skills
    required_skills = [normalize_skill(skill) for skill in role_config['required']]
    required_matches = sum(1 for skill in required_skills 
                          if any(req_skill in user_skill for req_skill in [skill] 
                                for user_skill in normalized_user_skills))
    
    # Check preferred skills
    preferred_skills = [normalize_skill(skill) for skill in role_config['preferred']]
    preferred_matches = sum(1 for skill in preferred_skills 
                           if any(pref_skill in user_skill for pref_skill in [skill] 
                                 for user_skill in normalized_user_skills))
    
    # Calculate skill match score (0-80 points)
    if len(required_skills) > 0:
        required_score = (required_matches / len(required_skills)) * 60
    else:
        required_score = 60  # If no required skills, assume basic match
    
    if len(preferred_skills) > 0:
        preferred_score = (preferred_matches / len(preferred_skills)) * 20
    else:
        preferred_score = 0
    
    skill_score = required_score + preferred_score
    
    # Calculate experience match score (0-20 points)
    min_exp, max_exp = role_config['experience_range']
    
    if min_exp <= experience_years <= max_exp:
        experience_score = 20
    elif experience_years < min_exp:
        # Penalize for insufficient experience
        experience_score = max(0, 20 - (min_exp - experience_years) * 5)
    else:
        # Slight bonus for more experience, but cap it
        experience_score = min(20, 20 + (experience_years - max_exp) * 2)
    
    total_score = min(100, skill_score + experience_score)
    
    return {
        'score': round(total_score, 1),
        'required_matches': required_matches,
        'required_total': len(required_skills),
        'preferred_matches': preferred_matches,
        'preferred_total': len(preferred_skills),
        'experience_fit': min_exp <= experience_years <= max_exp
    }

def suggest_roles(user_skills, experience_years, top_n=5):
    """
    Suggest job roles based on user skills and experience
    Returns list of suggested roles with match scores
    """
    if not user_skills:
        return []
    
    role_matches = []
    
    for role_name, role_config in ROLE_SKILLS_MAP.items():
        match_result = calculate_role_match_score(
            user_skills, experience_years, role_name, role_config
        )
        
        role_matches.append({
            'role_name': role_name,
            'match_score': match_result['score'],
            'required_skills_matched': f"{match_result['required_matches']}/{match_result['required_total']}",
            'preferred_skills_matched': f"{match_result['preferred_matches']}/{match_result['preferred_total']}",
            'experience_fit': match_result['experience_fit'],
            'experience_range': f"{role_config['experience_range'][0]}-{role_config['experience_range'][1]} years",
            'description': get_role_description(role_name)
        })
    
    # Sort by match score (descending) and return top N
    role_matches.sort(key=lambda x: x['match_score'], reverse=True)
    
    # Filter out roles with very low scores (< 30)
    relevant_matches = [match for match in role_matches if match['match_score'] >= 30]
    
    return relevant_matches[:top_n]

def get_role_description(role_name):
    """Get a brief description for each role"""
    descriptions = {
        'Frontend Developer': 'Builds user interfaces and client-side applications using HTML, CSS, and JavaScript frameworks.',
        'Backend Developer': 'Develops server-side logic, databases, and APIs that power web applications.',
        'Full Stack Developer': 'Works on both frontend and backend development, handling end-to-end application development.',
        'Data Scientist': 'Analyzes complex data to extract insights and build predictive models using statistical methods.',
        'Data Analyst': 'Interprets data and creates reports to help businesses make informed decisions.',
        'DevOps Engineer': 'Manages infrastructure, deployment pipelines, and ensures smooth software delivery.',
        'Mobile Developer': 'Creates applications for mobile devices using native or cross-platform technologies.',
        'QA Engineer': 'Tests software applications to ensure quality and identifies bugs before release.',
        'Software Architect': 'Designs high-level software structure and makes technical decisions for large systems.',
        'Machine Learning Engineer': 'Implements and deploys machine learning models in production environments.',
        'Cloud Engineer': 'Manages cloud infrastructure and services for scalable applications.',
        'Product Manager': 'Defines product strategy and coordinates development teams to deliver user-focused solutions.',
        'Business Analyst': 'Analyzes business processes and requirements to improve efficiency and drive decisions.',
        'Financial Analyst': 'Analyzes financial data, creates reports, and provides insights for investment and business decisions.',
        'Cybersecurity Analyst': 'Protects systems and data from security threats and ensures compliance.',
        'Database Administrator': 'Manages and maintains database systems for optimal performance and security.',
        'Sales Representative': 'Builds relationships with potential customers and closes deals to drive revenue growth.',
        'Sales Manager': 'Leads sales teams, develops sales strategies, and manages client relationships to achieve targets.',
        'Marketing Specialist': 'Creates and executes marketing campaigns to promote products and increase brand awareness.',
        'Digital Marketing Manager': 'Manages online marketing strategies including SEO, social media, and digital advertising campaigns.',
        'Business Development Manager': 'Identifies new business opportunities, builds partnerships, and drives company growth.',
        'Account Manager': 'Maintains and grows relationships with existing clients to ensure satisfaction and retention.'
    }
    
    return descriptions.get(role_name, 'Professional role in technology and software development.')

def get_skill_recommendations(role_name):
    """Get skill recommendations for a specific role"""
    if role_name not in ROLE_SKILLS_MAP:
        return []
    
    role_config = ROLE_SKILLS_MAP[role_name]
    all_skills = role_config['required'] + role_config['preferred']
    
    return {
        'required_skills': role_config['required'],
        'preferred_skills': role_config['preferred'][:10],  # Limit to top 10 preferred
        'experience_range': role_config['experience_range']
    }

def analyze_skill_gaps(user_skills, target_role):
    """Analyze what skills are missing for a target role"""
    if target_role not in ROLE_SKILLS_MAP:
        return None
    
    role_config = ROLE_SKILLS_MAP[target_role]
    normalized_user_skills = [normalize_skill(skill) for skill in user_skills]
    
    # Find missing required skills
    missing_required = []
    for skill in role_config['required']:
        if not any(normalize_skill(skill) in user_skill for user_skill in normalized_user_skills):
            missing_required.append(skill)
    
    # Find missing preferred skills
    missing_preferred = []
    for skill in role_config['preferred']:
        if not any(normalize_skill(skill) in user_skill for user_skill in normalized_user_skills):
            missing_preferred.append(skill)
    
    return {
        'missing_required': missing_required,
        'missing_preferred': missing_preferred[:10],  # Limit to top 10
        'total_missing': len(missing_required) + len(missing_preferred)
    }