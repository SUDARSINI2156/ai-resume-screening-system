# prompts.py - Prompt templates for resume screening

class ScreeningPrompts:
    """Prompt templates for resume analysis and matching"""
    
    # System prompts
    SYSTEM_PROMPT = """You are an expert HR recruiter and resume screening specialist.
    Your role is to analyze resumes objectively and match them to job requirements.
    You evaluate candidates based on skills, experience, education, and cultural fit.
    Provide unbiased, data-driven assessments."""
    
    # Resume analysis prompt
    RESUME_ANALYSIS_PROMPT = """
    Analyze the following resume and extract key information:
    
    RESUME:
    {resume_text}
    
    Extract and format the following:
    1. **Personal Information**: Name, Email, Phone, Location
    2. **Skills**: Technical skills, soft skills, languages
    3. **Experience**: List roles with company, title, years, key achievements
    4. **Education**: Degrees, institutions, years, relevant coursework
    5. **Certifications**: Any relevant certifications
    6. **Years of Experience**: Total professional experience
    7. **Key Strengths**: Top 3 strengths based on resume
    8. **Areas for Improvement**: Gaps or areas to develop
    
    Format as structured JSON-like output for easy parsing.
    """
    
    # Job matching prompt
    JOB_MATCHING_PROMPT = """
    Compare the candidate profile with the job description and provide a match score.
    
    JOB DESCRIPTION:
    {job_description}
    
    CANDIDATE PROFILE:
    {candidate_profile}
    
    Evaluate based on:
    1. **Required Skills Match**: % of required skills present
    2. **Experience Match**: Years and relevance of experience
    3. **Education Match**: Alignment with requirements
    4. **Cultural Fit**: Soft skills and values alignment
    
    Provide:
    - Overall Match Score (0-100%)
    - Category Scores (skills, experience, education, cultural)
    - Strengths: Top 3 reasons this candidate fits
    - Gaps: Top 3 areas where candidate falls short
    - Recommendation: (Strong Yes / Yes / Maybe / No)
    - Summary: 2-3 sentence evaluation
    
    Format your response clearly with sections.
    """
    
    # Batch screening prompt
    BATCH_SCREENING_PROMPT = """
    Review the following candidates and rank them for the position.
    
    JOB DESCRIPTION:
    {job_description}
    
    CANDIDATES:
    {candidates}
    
    Provide:
    1. **Ranked List**: Order candidates by suitability (best first)
    2. **Top 3 Analysis**: Brief justification for top 3 candidates
    3. **Red Flags**: Any concerns about any candidates
    4. **Interview Recommendations**: Who to interview first
    
    Be objective and data-driven in your assessment.
    """
    
    # Skill gap analysis
    SKILL_GAP_PROMPT = """
    Analyze the skill gap between candidate and job requirements.
    
    Required Skills: {required_skills}
    Candidate Skills: {candidate_skills}
    
    Provide:
    1. **Matching Skills**: Skills that match exactly
    2. **Missing Skills**: Critical skills missing
    3. **Transferable Skills**: Related skills that could substitute
    4. **Training Recommendations**: Suggestions to close gaps
    5. **Overall Assessment**: Can this candidate succeed with training?
    """
    
    @classmethod
    def get_resume_analysis_prompt(cls, resume_text):
        """Get formatted resume analysis prompt"""
        return cls.RESUME_ANALYSIS_PROMPT.format(resume_text=resume_text[:4000])
    
    @classmethod
    def get_job_matching_prompt(cls, job_description, candidate_profile):
        """Get formatted job matching prompt"""
        return cls.JOB_MATCHING_PROMPT.format(
            job_description=job_description[:3000],
            candidate_profile=candidate_profile[:2000]
        )
    
    @classmethod
    def get_system_prompt(cls):
        """Get system prompt"""
        return cls.SYSTEM_PROMPT