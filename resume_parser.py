# resume_parser.py - Parse resumes from different formats

import os
import re
from typing import Dict, List, Optional
import PyPDF2
from docx import Document

class ResumeParser:
    """Parse resumes from PDF, DOCX, and TXT formats"""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.txt']
    
    def parse_resume(self, file_path: str) -> Dict:
        """Parse resume and extract text"""
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Resume not found: {file_path}")
        
        # Get file extension
        _, ext = os.path.splitext(file_path)
        ext = ext.lower()
        
        # Parse based on format
        if ext == '.pdf':
            text = self._parse_pdf(file_path)
        elif ext == '.docx':
            text = self._parse_docx(file_path)
        elif ext == '.txt':
            text = self._parse_txt(file_path)
        else:
            raise ValueError(f"Unsupported format: {ext}")
        
        # Extract basic information
        result = {
            "file_name": os.path.basename(file_path),
            "file_path": file_path,
            "text": text,
            "name": self._extract_name(text),
            "email": self._extract_email(text),
            "phone": self._extract_phone(text)
        }
        
        return result
    
    def _parse_pdf(self, file_path: str) -> str:
        """Parse PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"Error parsing PDF {file_path}: {e}")
            return ""
        
        return text.strip()
    
    def _parse_docx(self, file_path: str) -> str:
        """Parse DOCX file"""
        text = ""
        try:
            doc = Document(file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            print(f"Error parsing DOCX {file_path}: {e}")
            return ""
        
        return text.strip()
    
    def _parse_txt(self, file_path: str) -> str:
        """Parse TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read().strip()
        except Exception as e:
            print(f"Error parsing TXT {file_path}: {e}")
            return ""
    
    def _extract_name(self, text: str) -> Optional[str]:
        """Extract name from resume text"""
        # Simple name extraction (first few lines often contain name)
        lines = text.split('\n')
        for line in lines[:10]:
            line = line.strip()
            # Name is usually at the top, all caps or title case
            if line and len(line.split()) <= 4 and not any(x in line.lower() for x in ['email', 'phone', 'resume', 'cv']):
                return line
        return "Unknown"
    
    def _extract_email(self, text: str) -> Optional[str]:
        """Extract email from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        match = re.search(email_pattern, text)
        return match.group(0) if match else None
    
    def _extract_phone(self, text: str) -> Optional[str]:
        """Extract phone number from text"""
        phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
        match = re.search(phone_pattern, text)
        return match.group(0) if match else None
    
    def parse_multiple_resumes(self, directory: str) -> List[Dict]:
        """Parse all resumes in a directory"""
        resumes = []
        
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"📁 Created resumes directory: {directory}")
            print("   Please add resumes (.pdf, .docx, .txt) and run again.")
            return resumes
        
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            if any(filename.endswith(fmt) for fmt in self.supported_formats):
                print(f"📄 Parsing: {filename}")
                try:
                    resume = self.parse_resume(file_path)
                    resumes.append(resume)
                    print(f"   ✅ Extracted: {resume['name']} | {resume['email']}")
                except Exception as e:
                    print(f"   ❌ Error: {e}")
        
        print(f"\n📊 Total resumes parsed: {len(resumes)}")
        return resumes

# Test function
if __name__ == "__main__":
    parser = ResumeParser()
    resumes = parser.parse_multiple_resumes("data/resumes")
    for r in resumes:
        print(f"\n--- {r['name']} ---")
        print(f"Email: {r['email']}")
        print(f"Phone: {r['phone']}")