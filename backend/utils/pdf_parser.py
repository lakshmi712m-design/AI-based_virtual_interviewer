import PyPDF2
import re
import os

# Try to import alternative PDF libraries
try:
    import fitz  # PyMuPDF
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False

try:
    import pdfplumber
    HAS_PDFPLUMBER = True
except ImportError:
    HAS_PDFPLUMBER = False

def extract_text_from_pdf(file_path):
    """
    Extract text from PDF file using multiple methods for better reliability
    """
    print(f"Attempting to extract text from: {file_path}")
    
    # Method 1: Try PyMuPDF if available (usually best)
    if HAS_PYMUPDF:
        try:
            print("Trying PyMuPDF...")
            doc = fitz.open(file_path)
            text = ""
            for page_num in range(doc.page_count):
                page = doc.load_page(page_num)
                page_text = page.get_text()
                if page_text:
                    text += page_text + "\n"
                    print(f"PyMuPDF Page {page_num + 1}: {len(page_text)} chars")
            doc.close()
            
            if text.strip():
                print(f"PyMuPDF SUCCESS: {len(text)} total characters")
                print(f"First 300 chars: {text[:300]}")
                return clean_text(text)
        except Exception as e:
            print(f"PyMuPDF failed: {e}")
    
    # Method 2: Try pdfplumber if available
    if HAS_PDFPLUMBER:
        try:
            print("Trying pdfplumber...")
            text = ""
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                        print(f"pdfplumber Page {page_num + 1}: {len(page_text)} chars")
            
            if text.strip():
                print(f"pdfplumber SUCCESS: {len(text)} total characters")
                print(f"First 300 chars: {text[:300]}")
                return clean_text(text)
        except Exception as e:
            print(f"pdfplumber failed: {e}")
    
    # Method 3: Fallback to PyPDF2
    try:
        print("Trying PyPDF2...")
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                        print(f"PyPDF2 Page {page_num + 1}: {len(page_text)} chars")
                except Exception as e:
                    print(f"Error extracting page {page_num}: {e}")
                    continue
                    
        if text.strip():
            print(f"PyPDF2 SUCCESS: {len(text)} total characters")
            print(f"First 300 chars: {text[:300]}")
            return clean_text(text)
        else:
            print("PyPDF2: No text extracted")
            
    except Exception as e:
        print(f"PyPDF2 failed: {e}")
    
    print("ALL PDF EXTRACTION METHODS FAILED!")
    return ""

def clean_text(text):
    """
    Clean and normalize extracted text from PDF
    """
    if not text:
        return ""
    
    # First, fix common PDF extraction issues
    # Replace weird characters that might appear
    text = text.replace('\x00', '').replace('\uf0b7', '•').replace('\u2022', '•')
    
    # Fix spacing around bullets and special characters
    text = re.sub(r'([•·▪▫])\s*', r'\1 ', text)
    
    # Preserve line breaks for sections but normalize spacing
    text = re.sub(r'\n\s*\n', '\n', text)  # Remove empty lines
    text = re.sub(r'[ \t]+', ' ', text)    # Normalize spaces and tabs
    
    # Keep important characters for resume parsing
    # Remove only truly problematic characters
    text = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)\[\]@\+\|\#\&\%\$\/\•·▪▫\n]', '', text)
    
    # Clean up multiple spaces but preserve some structure
    text = re.sub(r' +', ' ', text)
    
    return text.strip()

def extract_skills_from_text(text):
    """
    Extract skills from resume text with better context awareness
    """
    if not text:
        return []
    
    text_lower = text.lower()
    found_skills = []
    
    # Define skill patterns with more specific matching
    skill_patterns = {
        # Technical Skills - require specific context
        'Python': [r'\bpython\b(?:\s+\(pandas[,\s]*numpy\))?', r'\bpython\s*-\s*pandas[,\s]*numpy', r'\bpython\s+programming'],
        'SQL': [r'\bsql\b(?:\s*\([^)]*\))?', r'\bsql\s+queries', r'\bsql\s+database'],
        'Power BI': [r'\bpower\s*bi\b', r'\bpowerbi\b'],
        'Excel': [r'\bexcel\b(?:\s*\([^)]*\))?', r'\bmicrosoft\s+excel', r'\bms\s+excel'],
        'Pandas': [r'\bpandas\b'],
        'NumPy': [r'\bnumpy\b'],
        'Tableau': [r'\btableau\b'],
        'R': [r'\br\s+studio\b', r'\br\s+programming\b', r'\br\s+language\b'],
        
        # Business & Finance Skills
        'MBA': [r'\bmba\b', r'\bmaster\s+of\s+business\s+administration\b'],
        'Business Administration': [r'\bbusiness\s+administration\b'],
        'Finance': [r'\bfinance\b(?:\s+and\s+\w+)?'],
        'Financial Analysis': [r'\bfinancial\s+analysis\b', r'\bfinancial\s+analyst\b'],
        'Business Analysis': [r'\bbusiness\s+analysis\b', r'\bbusiness\s+analyst\b'],
        'Data Analysis': [r'\bdata\s+analysis\b', r'\bdata\s+analyst\b'],
        'Project Management': [r'\bproject\s+management\b'],
        'Risk Management': [r'\brisk\s+management\b'],
        'Cash Management': [r'\bcash\s+management\b'],
        'Audit': [r'\baudit\b(?:ing)?'],
        'Investment Banking': [r'\binvestment\s+banking\b'],
        'KPMG': [r'\bkpmg\b'],
        
        # Office Tools
        'MS Office': [r'\bms\s+office\b', r'\bmicrosoft\s+office\b'],
        'Word': [r'\bword\b(?:\s*,|\s+and|\s*$)', r'\bmicrosoft\s+word\b', r'\bms\s+word\b'],
        'PowerPoint': [r'\bpowerpoint\b', r'\bmicrosoft\s+powerpoint\b'],
        'Tally': [r'\btally\b'],
        
        # Data & Analytics
        'Data Visualization': [r'\bdata\s+visualization\b'],
        'Dashboards': [r'\bdashboards?\b', r'\binteractive\s+dashboard'],
        'Reporting': [r'\breporting\b(?:\s+and\s+\w+)?'],
        'Pivot Tables': [r'\bpivot\s+tables?\b'],
        'Charts': [r'\bcharts?\b(?:\s*,|\s+and|\s*$)'],
        
        # Soft Skills
        'Communication': [r'\bcommunication\b(?:\s+skills)?'],
        'Analytical': [r'\banalytical\b(?:\s+skills)?', r'\banalysis\b'],
        'Problem Solving': [r'\bproblem\s+solving\b'],
        'Time Management': [r'\btime\s+management\b'],
        'Team Work': [r'\bteam\s+work\b', r'\bteamwork\b', r'\bpart\s+of\s+a?\s+team\b'],
        'Leadership': [r'\bleadership\b(?:\s+skills)?'],
        'Organizational': [r'\borganizational\b(?:\s+skills)?'],
        
        # Sales & Marketing
        'Sales': [r'\bsales\b(?:\s+and\s+\w+)?'],
        'Marketing': [r'\bmarketing\b(?:\s+and\s+\w+)?'],
        'Digital Marketing': [r'\bdigital\s+marketing\b'],
        'CRM': [r'\bcrm\b', r'\bcustomer\s+relationship\s+management\b'],
        'Lead Generation': [r'\blead\s+generation\b'],
        'Business Development': [r'\bbusiness\s+development\b'],
        
        # Certifications & Education
        'Coursera': [r'\bcoursera\b'],
        'Certification': [r'\bcertification\b', r'\bcertified\b']
    }
    
    # Look for each skill pattern
    for skill_name, patterns in skill_patterns.items():
        for pattern in patterns:
            if re.search(pattern, text_lower):
                found_skills.append(skill_name)
                break  # Found this skill, move to next
    
    # Remove duplicates while preserving order
    seen = set()
    unique_skills = []
    for skill in found_skills:
        if skill not in seen:
            seen.add(skill)
            unique_skills.append(skill)
    
    return unique_skills

def extract_contact_info(text):
    """
    Extract contact information from resume text
    """
    contact_info = {}
    
    if not text:
        return contact_info
    
    # Email pattern
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, text)
    if emails:
        contact_info['email'] = emails[0]
    
    # Phone pattern
    phone_pattern = r'(\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})'
    phones = re.findall(phone_pattern, text)
    if phones:
        # Format phone number
        phone = phones[0]
        formatted_phone = f"({phone[1]}) {phone[2]}-{phone[3]}"
        contact_info['phone'] = formatted_phone
    
    # LinkedIn pattern
    linkedin_pattern = r'linkedin\.com/in/[\w-]+'
    linkedin = re.search(linkedin_pattern, text.lower())
    if linkedin:
        contact_info['linkedin'] = linkedin.group()
    
    return contact_info

def extract_education(text):
    """
    Extract education information from resume text
    """
    education = []
    
    if not text:
        return education
    
    # Common degree patterns
    degree_patterns = [
        r'bachelor[\'s]?\s+(?:of\s+)?(?:science|arts|engineering|technology)',
        r'master[\'s]?\s+(?:of\s+)?(?:science|arts|engineering|technology|business)',
        r'phd|doctorate|doctoral',
        r'associate[\'s]?\s+degree',
        r'b\.?s\.?|b\.?a\.?|m\.?s\.?|m\.?a\.?|m\.?b\.?a\.?|ph\.?d\.?'
    ]
    
    text_lower = text.lower()
    
    for pattern in degree_patterns:
        matches = re.finditer(pattern, text_lower)
        for match in matches:
            # Extract surrounding context
            start = max(0, match.start() - 50)
            end = min(len(text), match.end() + 100)
            context = text[start:end].strip()
            education.append(context)
    
    return education[:3]  # Return max 3 education entries

def extract_work_experience(text):
    """
    Extract work experience information from resume text
    """
    experience = []
    
    if not text:
        return experience
    
    # Common job title patterns
    job_patterns = [
        r'software\s+(?:engineer|developer|architect)',
        r'senior\s+(?:engineer|developer|architect)',
        r'lead\s+(?:engineer|developer|architect)',
        r'principal\s+(?:engineer|developer|architect)',
        r'data\s+(?:scientist|analyst|engineer)',
        r'product\s+manager',
        r'project\s+manager',
        r'technical\s+lead',
        r'full\s+stack\s+developer',
        r'frontend\s+developer',
        r'backend\s+developer',
        r'devops\s+engineer',
        r'qa\s+engineer',
        r'business\s+analyst'
    ]
    
    text_lower = text.lower()
    
    for pattern in job_patterns:
        matches = re.finditer(pattern, text_lower)
        for match in matches:
            # Extract surrounding context
            start = max(0, match.start() - 20)
            end = min(len(text), match.end() + 150)
            context = text[start:end].strip()
            experience.append(context)
    
    return experience[:5]  # Return max 5 experience entries