# resume_screener.py - Main resume screening application

import os
import subprocess
from datetime import datetime
from resume_parser import ResumeParser
from job_matcher import JobMatcher

class ResumeScreener:
    """Main resume screening system"""
    
    def __init__(self, model: str = "llama2"):
        self.model = model
        self.parser = ResumeParser()
        self.matcher = JobMatcher(model)
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create directories
        os.makedirs("data/resumes", exist_ok=True)
        os.makedirs("data/results", exist_ok=True)
        
        print(f"✅ Resume Screener initialized")
        print(f"📁 Session ID: {self.session_id}")
        print(f"🤖 Model: {self.model}")
    
    def load_job_description(self, file_path: str) -> str:
        """Load job description from file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            print(f"⚠️ Job description file not found: {file_path}")
            return self._create_sample_job_description()
    
    def _create_sample_job_description(self) -> str:
        """Create sample job description for testing"""
        sample_jd = """
        JOB TITLE: Senior Python Developer
        
        JOB SUMMARY:
        We are seeking an experienced Python Developer to join our growing engineering team.
        
        KEY RESPONSIBILITIES:
        - Design and develop scalable Python applications
        - Implement RESTful APIs using FastAPI or Django
        - Write clean, maintainable, and testable code
        - Collaborate with cross-functional teams
        - Mentor junior developers
        
        REQUIRED SKILLS:
        - 5+ years Python development experience
        - Strong knowledge of Django or FastAPI
        - Experience with SQL databases (PostgreSQL, MySQL)
        - Understanding of Docker and containerization
        - Git version control
        - Unit testing (pytest, unittest)
        
        PREFERRED SKILLS:
        - Cloud platforms (AWS, GCP, Azure)
        - Microservices architecture
        - Redis, Celery
        - CI/CD pipelines
        
        EDUCATION:
        - Bachelor's degree in Computer Science or equivalent experience
        
        SOFT SKILLS:
        - Strong problem-solving abilities
        - Excellent communication skills
        - Team player mentality
        """
        
        # Save sample
        with open("data/job_description.txt", 'w', encoding='utf-8') as f:
            f.write(sample_jd)
        
        print("✅ Created sample job description: data/job_description.txt")
        return sample_jd
    
    def run_screening(self, job_file: Optional[str] = None):
        """Run the screening process"""
        
        print("\n" + "=" * 70)
        print("  📋 Resume Screening System")
        print("  AI-Powered Candidate Matching")
        print("=" * 70)
        
        # Load job description
        if job_file and os.path.exists(job_file):
            job_description = self.load_job_description(job_file)
        else:
            job_description = self.load_job_description("data/job_description.txt")
        
        print(f"\n📝 Job Description Loaded")
        print(f"   Preview: {job_description[:200]}...")
        
        # Parse resumes
        print(f"\n📄 Parsing Resumes...")
        resumes = self.parser.parse_multiple_resumes("data/resumes")
        
        if not resumes:
            print("\n❌ No resumes found! Please add resumes to the 'data/resumes' folder.")
            print("   Supported formats: .pdf, .docx, .txt")
            return
        
        # Ask for screening mode
        print("\n" + "-" * 50)
        print("Screening Options:")
        print("  1. Quick Screening (All candidates)")
        print("  2. Deep Analysis (Detailed evaluation)")
        print("  3. Batch Ranking (Rank all candidates)")
        print("-" * 50)
        
        mode = input("\nSelect mode (1-3): ").strip()
        
        if mode == "1":
            # Quick screening - just match scores
            results = self.matcher.batch_match(job_description, resumes)
            
        elif mode == "2":
            # Deep analysis - detailed analysis for each
            results = []
            for i, resume in enumerate(resumes, 1):
                print(f"\n🔍 Deep analysis {i}/{len(resumes)}: {resume['name']}")
                analysis = self.matcher.analyze_resume(resume['text'])
                if "error" not in analysis:
                    match = self.matcher.match_candidate(job_description, resume)
                    results.append(match)
            
        else:
            # Batch ranking
            results = self.matcher.batch_match(job_description, resumes)
        
        # Filter results
        valid_results = [r for r in results if "error" not in r]
        
        # Generate shortlist
        threshold = input("\nShortlist threshold (70-90%): ").strip()
        threshold = int(threshold) if threshold.isdigit() else 70
        
        shortlist = self.matcher.generate_shortlist(valid_results, threshold)
        
        # Save results
        self.matcher.save_results(valid_results, f"data/results/screening_{self.session_id}.json")
        
        # Display top candidates
        if shortlist:
            print("\n🏆 TOP RECOMMENDATIONS FOR INTERVIEW:")
            print("=" * 60)
            for i, candidate in enumerate(shortlist[:3], 1):
                print(f"\n{i}. {candidate['candidate_name']}")
                print(f"   Match Score: {candidate.get('match_score', 0)}%")
                # Extract and show recommendation
                analysis = candidate.get('analysis', '')
                if "Strong Yes" in analysis:
                    print("   Recommendation: ⭐ STRONG YES")
                elif "Yes" in analysis:
                    print("   Recommendation: ✅ YES")
                elif "Maybe" in analysis:
                    print("   Recommendation: 🤔 MAYBE")
                print(f"   Preview: {analysis[:150]}...")
        
        print("\n" + "=" * 70)
        print("✅ Screening Complete!")
        print(f"📁 Results saved in: data/results/")
        print("=" * 70)

def main():
    """Main entry point"""
    
    # Check Ollama
    try:
        subprocess.run(["ollama", "--version"], capture_output=True, check=True)
        print("✅ Ollama is installed")
    except:
        print("❌ Ollama not found! Please install Ollama first.")
        return
    
    # Choose model
    print("\nAvailable models: llama2, mistral, phi, gemma")
    model = input("Choose model [llama2]: ").strip()
    if not model:
        model = "llama2"
    
    # Initialize screener
    screener = ResumeScreener(model=model)
    
    # Check for job description file
    job_file = None
    if os.path.exists("data/job_description.txt"):
        print(f"\n📋 Found job description: data/job_description.txt")
        use_existing = input("Use existing job description? (y/n): ").strip().lower()
        if use_existing != 'y':
            job_file = input("Enter path to job description file: ").strip()
    
    # Run screening
    screener.run_screening(job_file)

if __name__ == "__main__":
    main()