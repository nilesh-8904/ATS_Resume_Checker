import os
import re
from typing import Union, List, Dict
from PyPDF2 import PdfReader
from docx import Document
import textstat

class FileParser:
    """Extract and preprocess text from PDF/DOCX files"""
    
    def __init__(self):
        self.supported_extensions = {'.pdf', '.docx', '.txt'}
    
    def extract_text(self, file_path: str) -> str:
        """Extract text from supported file formats"""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.pdf':
            return self._extract_from_pdf(file_path)
        elif ext == '.docx':
            return self._extract_from_docx(file_path)
        elif ext == '.txt':
            return self._extract_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file format: {ext}")
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF with advanced handling"""
        text = ""
        try:
            reader = PdfReader(file_path)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        except Exception as e:
            raise Exception(f"PDF extraction error: {str(e)}")
        return self._clean_text(text)
    
    def _extract_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX"""
        try:
            doc = Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + " "
            return self._clean_text(text)
        except Exception as e:
            raise Exception(f"DOCX extraction error: {str(e)}")
    
    def _extract_from_txt(self, file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return self._clean_text(f.read())
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='latin-1') as f:
                return self._clean_text(f.read())
    
    def _clean_text(self, text: str) -> str:
        """Clean extracted text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep letters, numbers, and basic punctuation
        text = re.sub(r'[^\w\s.,!?;:()\-@#]', '', text)
        return text.strip()
    
    def get_file_stats(self, text: str) -> Dict:
        """Get file statistics"""
        return {
            'word_count': len(text.split()),
            'char_count': len(text),
            'sentence_count': textstat.sentence_count(text),
            'paragraph_count': len([p for p in text.split('\n') if p.strip()]),
            'reading_time_minutes': round(textstat.reading_time(text) / 60, 1),
            'reading_level': textstat.flesch_reading_ease(text)
        }