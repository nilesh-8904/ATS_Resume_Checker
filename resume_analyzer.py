import re
import os
from collections import Counter
from pathlib import Path
import string

# PDF and DOCX support
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    from docx import Document
except ImportError:
    Document = None

try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize, sent_tokenize
    
    # Download required NLTK data
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt', quiet=True)
    
    try:
        nltk.data.find('corpora/stopwords')
    except LookupError:
        nltk.download('stopwords', quiet=True)
        
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False


class ResumeAnalyzer:
    """Advanced resume analyzer for text extraction and analysis"""
    
    def __init__(self, file_path):
        self.file_path = file_path
        self.text = ""
        self.file_extension = Path(file_path).suffix.lower()
        
        # Common resume sections
        self.section_keywords = [
            'summary', 'objective', 'experience', 'work experience',
            'employment', 'education', 'skills', 'technical skills',
            'projects', 'certifications', 'achievements', 'awards',
            'publications', 'languages', 'interests', 'references',
            'professional experience', 'work history', 'career summary'
        ]
        
        # Technical skills keywords
        self.tech_skills = [
            'python', 'java', 'javascript', 'c++', 'c#', 'ruby', 'php',
            'html', 'css', 'react', 'angular', 'vue', 'node.js', 'django',
            'flask', 'spring', 'sql', 'mysql', 'postgresql', 'mongodb',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'git', 'agile',
            'scrum', 'machine learning', 'data analysis', 'tensorflow',
            'pytorch', 'pandas', 'numpy', 'scikit-learn', 'tableau', 'powerbi'
        ]
        
    def extract_text(self):
        """Extract text from resume file"""
        if self.file_extension == '.pdf':
            return self._extract_from_pdf()
        elif self.file_extension in ['.docx', '.doc']:
            return self._extract_from_docx()
        else:
            raise ValueError(f"Unsupported file format: {self.file_extension}")
            
    def _extract_from_pdf(self):
        """Extract text from PDF file"""
        if PyPDF2 is None:
            raise ImportError("PyPDF2 is required for PDF support. Install: pip install PyPDF2")
            
        text = ""
        try:
            with open(self.file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            raise Exception(f"Error reading PDF: {str(e)}")
            
        return text
        
    def _extract_from_docx(self):
        """Extract text from DOCX file"""
        if Document is None:
            raise ImportError("python-docx is required for DOCX support. Install: pip install python-docx")
            
        text = ""
        try:
            doc = Document(self.file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            raise Exception(f"Error reading DOCX: {str(e)}")
            
        return text
        
    def clean_text(self, text):
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep important punctuation
        text = re.sub(r'[^\w\s.,;:!?@-]', '', text)
        return text.strip()
        
    def extract_email(self, text):
        """Extract email addresses"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return emails
        
    def extract_phone(self, text):
        """Extract phone numbers"""
        phone_patterns = [
            r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',  # 123-456-7890
            r'\b\(\d{3}\)\s*\d{3}[-.]?\d{4}\b',  # (123) 456-7890
            r'\b\d{10}\b',  # 1234567890
            r'\+\d{1,3}[-.]?\d{3,4}[-.]?\d{3,4}[-.]?\d{4}\b'  # +1-123-456-7890
        ]
        
        phones = []
        for pattern in phone_patterns:
            phones.extend(re.findall(pattern, text))
        return phones
        
    def extract_urls(self, text):
        """Extract URLs (LinkedIn, GitHub, etc.)"""
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        urls = re.findall(url_pattern, text)
        
        # Also check for common patterns
        linkedin_pattern = r'linkedin\.com/in/[\w-]+'
        github_pattern = r'github\.com/[\w-]+'
        
        urls.extend(re.findall(linkedin_pattern, text, re.IGNORECASE))
        urls.extend(re.findall(github_pattern, text, re.IGNORECASE))
        
        return list(set(urls))
        
    def extract_sections(self, text):
        """Identify resume sections"""
        found_sections = []
        text_lower = text.lower()
        
        for section in self.section_keywords:
            # Look for section as standalone word or at line start
            pattern = r'\b' + re.escape(section) + r'\b'
            if re.search(pattern, text_lower):
                found_sections.append(section.title())
                
        return list(set(found_sections))
        
    def get_word_frequency(self, text, top_n=50):
        """Calculate word frequency (excluding stopwords)"""
        # Tokenize
        if NLTK_AVAILABLE:
            words = word_tokenize(text.lower())
            stop_words = set(stopwords.words('english'))
        else:
            # Simple tokenization if NLTK not available
            words = text.lower().split()
            stop_words = set(['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
                            'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
                            'would', 'should', 'could', 'may', 'might', 'must', 'can', 'this',
                            'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'])
        
        # Remove stopwords and punctuation
        filtered_words = [
            word for word in words 
            if word not in stop_words 
            and word not in string.punctuation
            and len(word) > 2
            and word.isalpha()
        ]
        
        # Calculate frequency
        word_freq = Counter(filtered_words)
        return dict(word_freq.most_common(top_n))
        
    def extract_skills(self, text):
        """Extract technical skills"""
        text_lower = text.lower()
        found_skills = []
        
        for skill in self.tech_skills:
            if skill.lower() in text_lower:
                found_skills.append(skill)
                
        return found_skills
        
    def get_statistics(self, text):
        """Calculate text statistics"""
        # Word count
        words = text.split()
        word_count = len(words)
        
        # Character count
        char_count = len(text)
        
        # Sentence count
        if NLTK_AVAILABLE:
            sentences = sent_tokenize(text)
            sentence_count = len(sentences)
        else:
            # Simple sentence counting
            sentence_count = text.count('.') + text.count('!') + text.count('?')
            
        # Average word length
        avg_word_length = sum(len(word) for word in words) / word_count if word_count > 0 else 0
        
        # Unique words
        unique_words = len(set(word.lower() for word in words if word.isalpha()))
        
        return {
            'word_count': word_count,
            'char_count': char_count,
            'sentence_count': sentence_count,
            'avg_word_length': round(avg_word_length, 2),
            'unique_words': unique_words
        }
        
    def check_formatting_issues(self, text):
        """Check for common formatting issues"""
        issues = []
        
        # Check for excessive capitalization
        words = text.split()
        capital_words = [w for w in words if w.isupper() and len(w) > 1]
        if len(capital_words) > len(words) * 0.1:
            issues.append("Excessive use of capital letters")
            
        # Check for very long lines (might indicate formatting issues)
        lines = text.split('\n')
        long_lines = [line for line in lines if len(line) > 200]
        if len(long_lines) > 5:
            issues.append("Some lines are too long (possible formatting issue)")
            
        # Check for special characters
        special_chars = re.findall(r'[^\w\s.,;:!?@()\-\'/"]', text)
        if len(special_chars) > 20:
            issues.append("Contains unusual special characters")
            
        return issues
        
    def analyze(self):
        """Perform complete analysis"""
        # Extract text
        self.text = self.extract_text()
        cleaned_text = self.clean_text(self.text)
        
        # Perform all analyses
        analysis_result = {
            'raw_text': self.text,
            'cleaned_text': cleaned_text,
            'email': self.extract_email(self.text),
            'phone': self.extract_phone(self.text),
            'urls': self.extract_urls(self.text),
            'sections': self.extract_sections(self.text),
            'word_frequency': self.get_word_frequency(cleaned_text),
            'skills': self.extract_skills(cleaned_text),
            'statistics': self.get_statistics(cleaned_text),
            'formatting_issues': self.check_formatting_issues(self.text)
        }
        
        return analysis_result


# Test function
if __name__ == "__main__":
    # Example usage
    print("Resume Analyzer Module")
    print("This module is meant to be imported by main.py")