import re
from collections import Counter


class ATSChecker:
    """ATS compatibility checker and suggestion generator"""
    
    def __init__(self, analysis_results, job_description=None):
        self.analysis = analysis_results
        self.job_description = job_description
        self.jd_keywords = []
        
        if job_description:
            self.jd_keywords = self._extract_jd_keywords()
            
    def _extract_jd_keywords(self):
        """Extract keywords from job description"""
        if not self.job_description:
            return []
            
        # Simple keyword extraction
        words = re.findall(r'\b\w+\b', self.job_description.lower())
        
        # Common stopwords
        stopwords = set(['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                        'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
                        'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
                        'would', 'should', 'could', 'may', 'might', 'must', 'can'])
        
        filtered_words = [w for w in words if w not in stopwords and len(w) > 3]
        
        # Get top keywords
        word_freq = Counter(filtered_words)
        return [word for word, count in word_freq.most_common(30)]
        
    def calculate_contact_score(self):
        """Score based on contact information"""
        score = 0
        
        if self.analysis['email']:
            score += 50
        if self.analysis['phone']:
            score += 50
            
        return min(score, 100)
        
    def calculate_skills_score(self):
        """Score based on skills presence"""
        skills = self.analysis['skills']
        
        if not skills:
            return 0
            
        # Base score for having skills
        score = 50
        
        # Additional score for number of skills
        skill_count = len(skills)
        if skill_count >= 10:
            score += 50
        elif skill_count >= 5:
            score += 30
        else:
            score += 20
            
        return min(score, 100)
        
    def calculate_experience_score(self):
        """Score based on experience section"""
        sections = [s.lower() for s in self.analysis['sections']]
        text_lower = self.analysis['cleaned_text'].lower()
        
        score = 0
        
        # Check for experience section
        experience_keywords = ['experience', 'work experience', 'employment', 'work history']
        if any(keyword in sections for keyword in experience_keywords):
            score += 50
            
        # Check for action verbs (indicates achievements)
        action_verbs = [
            'achieved', 'improved', 'developed', 'created', 'managed', 'led',
            'designed', 'implemented', 'increased', 'decreased', 'reduced',
            'built', 'established', 'launched', 'delivered', 'coordinated'
        ]
        
        found_verbs = sum(1 for verb in action_verbs if verb in text_lower)
        score += min(found_verbs * 5, 50)
        
        return min(score, 100)
        
    def calculate_education_score(self):
        """Score based on education section"""
        sections = [s.lower() for s in self.analysis['sections']]
        text_lower = self.analysis['cleaned_text'].lower()
        
        score = 0
        
        # Check for education section
        if 'education' in sections:
            score += 60
            
        # Check for degree keywords
        degree_keywords = [
            'bachelor', 'master', 'phd', 'doctorate', 'mba', 'degree',
            'b.sc', 'm.sc', 'b.tech', 'm.tech', 'be', 'me'
        ]
        
        if any(keyword in text_lower for keyword in degree_keywords):
            score += 40
            
        return min(score, 100)
        
    def calculate_keyword_score(self):
        """Score based on keyword matching with job description"""
        if not self.jd_keywords:
            return 70  # Default score if no JD provided
            
        resume_text = self.analysis['cleaned_text'].lower()
        
        matched_keywords = sum(1 for keyword in self.jd_keywords if keyword in resume_text)
        total_keywords = len(self.jd_keywords)
        
        if total_keywords == 0:
            return 70
            
        match_percentage = (matched_keywords / total_keywords) * 100
        return int(match_percentage)
        
    def calculate_format_score(self):
        """Score based on formatting"""
        score = 100
        
        issues = self.analysis['formatting_issues']
        
        # Deduct points for each issue
        score -= len(issues) * 15
        
        # Check for good length
        word_count = self.analysis['statistics']['word_count']
        if word_count < 200:
            score -= 30
        elif word_count > 1000:
            score -= 20
            
        return max(score, 0)
        
    def calculate_ats_score(self):
        """Calculate overall ATS score"""
        scores = {
            'contact_score': self.calculate_contact_score(),
            'skills_score': self.calculate_skills_score(),
            'experience_score': self.calculate_experience_score(),
            'education_score': self.calculate_education_score(),
            'keyword_score': self.calculate_keyword_score(),
            'format_score': self.calculate_format_score()
        }
        
        # Calculate weighted average
        weights = {
            'contact_score': 0.15,
            'skills_score': 0.25,
            'experience_score': 0.25,
            'education_score': 0.15,
            'keyword_score': 0.10,
            'format_score': 0.10
        }
        
        total_score = sum(scores[key] * weights[key] for key in scores)
        
        scores['total_score'] = int(total_score)
        return scores
        
    def get_suggestions(self):
        """Generate improvement suggestions"""
        suggestions = []
        
        # Contact information suggestions
        if not self.analysis['email']:
            suggestions.append({
                'category': 'Contact Information',
                'priority': 'high',
                'message': 'Add a professional email address to your resume'
            })
            
        if not self.analysis['phone']:
            suggestions.append({
                'category': 'Contact Information',
                'priority': 'high',
                'message': 'Include a phone number for contact'
            })
            
        if not self.analysis['urls']:
            suggestions.append({
                'category': 'Contact Information',
                'priority': 'medium',
                'message': 'Consider adding LinkedIn profile or professional portfolio URL'
            })
            
        # Skills suggestions
        if len(self.analysis['skills']) < 5:
            suggestions.append({
                'category': 'Skills',
                'priority': 'high',
                'message': 'Add more technical skills relevant to your field. Include tools, technologies, and methodologies you are proficient in.'
            })
            
        # Section suggestions
        sections = [s.lower() for s in self.analysis['sections']]
        
        if 'summary' not in sections and 'objective' not in sections:
            suggestions.append({
                'category': 'Structure',
                'priority': 'medium',
                'message': 'Add a professional summary or objective section at the beginning'
            })
            
        if 'experience' not in sections:
            suggestions.append({
                'category': 'Structure',
                'priority': 'high',
                'message': 'Include a clear "Experience" or "Work Experience" section'
            })
            
        if 'education' not in sections:
            suggestions.append({
                'category': 'Structure',
                'priority': 'high',
                'message': 'Add an "Education" section with your academic qualifications'
            })
            
        # Word count suggestions
        word_count = self.analysis['statistics']['word_count']
        if word_count < 200:
            suggestions.append({
                'category': 'Content',
                'priority': 'high',
                'message': 'Your resume is too short. Add more details about your experience and achievements (aim for 400-800 words)'
            })
        elif word_count > 1000:
            suggestions.append({
                'category': 'Content',
                'priority': 'medium',
                'message': 'Your resume might be too long. Focus on the most relevant experiences and achievements'
            })
            
        # Formatting suggestions
        for issue in self.analysis['formatting_issues']:
            suggestions.append({
                'category': 'Formatting',
                'priority': 'medium',
                'message': issue
            })
            
        # Keyword matching suggestions
        if self.jd_keywords:
            resume_text = self.analysis['cleaned_text'].lower()
            missing_keywords = [kw for kw in self.jd_keywords[:10] if kw not in resume_text]
            
            if missing_keywords:
                suggestions.append({
                    'category': 'Keywords',
                    'priority': 'high',
                    'message': f'Consider including these job-relevant keywords: {", ".join(missing_keywords[:5])}'
                })
                
        # Action verbs suggestion
        text_lower = self.analysis['cleaned_text'].lower()
        action_verbs = ['achieved', 'improved', 'developed', 'created', 'managed', 'led']
        found_verbs = sum(1 for verb in action_verbs if verb in text_lower)
        
        if found_verbs < 3:
            suggestions.append({
                'category': 'Content',
                'priority': 'medium',
                'message': 'Use more action verbs (e.g., achieved, improved, developed, managed) to describe your accomplishments'
            })
            
        # Quantification suggestion
        numbers = re.findall(r'\b\d+%|\b\d+\s*(?:percent|million|thousand|years?|months?)\b', text_lower)
        if len(numbers) < 3:
            suggestions.append({
                'category': 'Content',
                'priority': 'medium',
                'message': 'Quantify your achievements with numbers, percentages, or metrics where possible'
            })
            
        return suggestions


# Test function
if __name__ == "__main__":
    print("ATS Checker Module")
    print("This module is meant to be imported by main.py")