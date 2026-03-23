# job_matcher.py - Match candidates to job descriptions

import json
import subprocess
from typing import Dict, List, Optional
from datetime import datetime
from prompts import ScreeningPrompts

class JobMatcher:
    """Match candidates to job descriptions using AI"""
    
    def __init__(self, model: str = "llama2"):
        self.model = model
        self.results = []
        
    def analyze_resume(self, resume_text: str) -> Dict:
        """Analyze resume and extract structured information"""
        
        prompt = ScreeningPrompts.get_resume_analysis_prompt(resume_text)
        
        try:
            result = subprocess.run(
                ["ollama", "run", self.model, prompt],
                capture_output=True,
                text=True,
                timeout=90
            )
            
            if result.returncode != 0:
                return {"error": result.stderr}
            
            return {"analysis": result.stdout.strip()}
            
        except Exception as e:
            return {"error": str(e)}
    
    def match_candidate(self, job_description: str, candidate_profile: Dict) -> Dict:
        """Match a single candidate to job description"""
        
        # Prepare candidate profile text
        profile_text = f"""
        Name: {candidate_profile.get('name', 'Unknown')}
        Email: {candidate_profile.get('email', 'Unknown')}
        
        Resume Text:
        {candidate_profile.get('text', '')[:2000]}
        """
        
        prompt = ScreeningPrompts.get_job_matching_prompt(job_description, profile_text)
        
        try:
            result = subprocess.run(
                ["ollama", "run", self.model, prompt],
                capture_output=True,
                text=True,
                timeout=90
            )
            
            if result.returncode != 0:
                return {"error": result.stderr, "candidate": candidate_profile.get('name')}
            
            # Parse match score from response
            score = self._extract_score(result.stdout)
            
            return {
                "candidate_name": candidate_profile.get('name', 'Unknown'),
                "candidate_email": candidate_profile.get('email'),
                "match_score": score,
                "analysis": result.stdout.strip(),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "error": str(e),
                "candidate_name": candidate_profile.get('name', 'Unknown'),
                "match_score": 0
            }
    
    def batch_match(self, job_description: str, candidates: List[Dict]) -> List[Dict]:
        """Match multiple candidates to job description"""
        
        print(f"\n🔍 Screening {len(candidates)} candidates...")
        print("-" * 50)
        
        results = []
        for i, candidate in enumerate(candidates, 1):
            print(f"\n[{i}/{len(candidates)}] Screening: {candidate.get('name', 'Unknown')}")
            result = self.match_candidate(job_description, candidate)
            results.append(result)
            print(f"   Score: {result.get('match_score', 'N/A')}")
        
        # Sort by match score
        results.sort(key=lambda x: x.get('match_score', 0), reverse=True)
        
        return results
    
    def _extract_score(self, analysis: str) -> int:
        """Extract match score from analysis text"""
        # Look for percentage patterns
        import re
        
        # Look for "Overall Match Score: XX%" pattern
        pattern1 = r'Overall Match Score[:\s]*(\d+)%'
        match = re.search(pattern1, analysis, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        # Look for "Score: XX%" pattern
        pattern2 = r'Score[:\s]*(\d+)%'
        match = re.search(pattern2, analysis, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        # Look for numbers near "match"
        pattern3 = r'(\d+)%\s*match'
        match = re.search(pattern3, analysis, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        # Default if not found
        return 50
    
    def generate_shortlist(self, results: List[Dict], threshold: int = 70) -> List[Dict]:
        """Generate shortlist based on threshold score"""
        
        shortlisted = [r for r in results if r.get('match_score', 0) >= threshold]
        
        print("\n" + "=" * 60)
        print(f"📋 SHORTLIST REPORT")
        print("=" * 60)
        print(f"Total Candidates: {len(results)}")
        print(f"Shortlisted: {len(shortlisted)} (≥ {threshold}%)")
        print(f"Rejected: {len(results) - len(shortlisted)}")
        print("-" * 60)
        
        if shortlisted:
            print("\n🏆 Top Candidates:")
            for i, candidate in enumerate(shortlisted[:5], 1):
                print(f"{i}. {candidate['candidate_name']} - {candidate.get('match_score', 0)}% match")
        else:
            print("\n⚠️ No candidates met the threshold. Consider lowering the threshold.")
        
        return shortlisted
    
    def save_results(self, results: List[Dict], output_file: str = "data/results/screening_results.json"):
        """Save screening results to file"""
        
        import os
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Results saved to: {output_file}")
        
        # Also save as CSV for easy viewing
        csv_file = output_file.replace('.json', '.csv')
        self._save_as_csv(results, csv_file)
    
    def _save_as_csv(self, results: List[Dict], csv_file: str):
        """Save results as CSV"""
        import csv
        
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Candidate Name', 'Match Score', 'Recommendation', 'Analysis Summary'])
            
            for r in results:
                # Extract recommendation from analysis
                analysis = r.get('analysis', '')
                recommendation = "No"
                if "Strong Yes" in analysis:
                    recommendation = "Strong Yes"
                elif "Yes" in analysis:
                    recommendation = "Yes"
                elif "Maybe" in analysis:
                    recommendation = "Maybe"
                
                writer.writerow([
                    r.get('candidate_name', 'Unknown'),
                    r.get('match_score', 0),
                    recommendation,
                    analysis[:200]
                ])
        
        print(f"💾 CSV saved to: {csv_file}")