"""
AGENTS MODULE - OLLAMA VERSION (FINAL FIX)
================================
Four specialized AI agents using Ollama (local AI models).
NO API KEYS NEEDED - Runs completely locally!
Uses: llama3:latest
FIXED: ResumeWriterAgent skills_section handling
"""

import json
import logging
import requests
from typing import Dict, Any, List

from models import (
    UserProfileInput,
    ProfileAnalysisOutput,
    ATSOptimizationOutput,
    ResumeWriterOutput,
    ReviewerOutput
)

logger = logging.getLogger(__name__)

# Ollama configuration
OLLAMA_API_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3:latest"

def call_ollama(prompt: str, max_tokens: int = 1000) -> str:
    """
    Call Ollama local AI model
    
    Args:
        prompt: The prompt to send to the model
        max_tokens: Maximum tokens in response
        
    Returns:
        The model's response as a string
    """
    try:
        response = requests.post(
            OLLAMA_API_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "num_predict": max_tokens,
            },
            timeout=180
        )
        
        if response.status_code == 200:
            result = response.json()
            return result.get("response", "")
        else:
            raise Exception(f"Ollama API error: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        raise Exception(
            "Cannot connect to Ollama. Make sure:\n"
            "1. Ollama is installed (ollama.ai)\n"
            "2. Run 'ollama serve' in a terminal\n"
            "3. Check that 'llama3:latest' is installed (ollama list)"
        )


# ============================================================================
# AGENT 1: PROFILE ANALYZER
# ============================================================================

class ProfileAnalyzerAgent:
    """
    AGENT 1: Profile Analyzer
    
    Analyzes user's professional profile and background.
    """
    
    @staticmethod
    def analyze(profile: UserProfileInput) -> ProfileAnalysisOutput:
        """Analyze user profile using local Ollama model"""
        
        profile_context = f"""
        User Profile:
        - Name: {profile.name}
        - Current Role: {profile.current_role}
        - Target Role: {profile.target_role}
        - Target Industry: {profile.target_industry}
        
        Experience:
        {json.dumps([exp.model_dump() for exp in profile.experiences], indent=2)}
        
        Skills: {', '.join(profile.skills)}
        
        Education:
        {json.dumps([edu.model_dump() for edu in profile.education], indent=2)}
        """
        
        prompt = f"""Analyze this professional profile and provide ONLY a JSON response (no other text):

{profile_context}

Respond with ONLY this JSON format, no markdown or explanation:
{{
    "candidate_level": "Junior/Mid/Senior",
    "primary_domain": "expertise area",
    "years_experience": 5.0,
    "key_strengths": ["strength1", "strength2", "strength3"],
    "experience_score": 75
}}"""
        
        try:
            response_text = call_ollama(prompt, max_tokens=500)
            
            try:
                analysis_data = json.loads(response_text)
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    analysis_data = json.loads(json_match.group())
                else:
                    analysis_data = {
                        "candidate_level": "Mid",
                        "primary_domain": profile.current_role,
                        "years_experience": sum(e.duration_years for e in profile.experiences),
                        "key_strengths": profile.skills[:3],
                        "experience_score": 75
                    }
            
            logger.info(f"Profile analyzed: {profile.name} - Level: {analysis_data.get('candidate_level', 'Mid')}")
            
            return ProfileAnalysisOutput(**analysis_data)
            
        except Exception as e:
            logger.error(f"Profile analysis error: {str(e)}")
            raise


# ============================================================================
# AGENT 2: ATS OPTIMIZER
# ============================================================================

class ATSOptimizationAgent:
    """
    AGENT 2: ATS Optimization Agent
    
    Optimizes resume for Applicant Tracking Systems.
    """
    
    @staticmethod
    def optimize(profile: UserProfileInput, target_role: str) -> ATSOptimizationOutput:
        """Analyze resume for ATS optimization"""
        
        current_keywords = set(profile.skills)
        for exp in profile.experiences:
            current_keywords.update(exp.technologies_used)
        
        content = f"""
        Current Resume Keywords: {', '.join(current_keywords)}
        Target Role: {target_role}
        Target Industry: {profile.target_industry}
        Skills Listed: {', '.join(profile.skills)}
        Technologies Used: {', '.join(set(tech for exp in profile.experiences for tech in exp.technologies_used))}
        """
        
        prompt = f"""You are an ATS optimization expert. Analyze this resume and provide ONLY JSON (no other text):

{content}

Respond with ONLY this JSON format:
{{
    "missing_keywords": ["keyword1", "keyword2"],
    "ats_score": 80,
    "formatting_suggestions": ["suggestion1", "suggestion2"],
    "keyword_recommendations": ["recommend1", "recommend2"],
    "industry_alignment_score": 85
}}"""
        
        try:
            response_text = call_ollama(prompt, max_tokens=800)
            
            try:
                optimization_data = json.loads(response_text)
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    optimization_data = json.loads(json_match.group())
                else:
                    optimization_data = {
                        "missing_keywords": ["Leadership", "Project Management"],
                        "ats_score": 75,
                        "formatting_suggestions": ["Use standard section headers"],
                        "keyword_recommendations": ["Team Management", "Strategic Planning"],
                        "industry_alignment_score": 80
                    }
            
            logger.info(f"ATS optimization complete: Score {optimization_data.get('ats_score', 75)}/100")
            
            return ATSOptimizationOutput(**optimization_data)
            
        except Exception as e:
            logger.error(f"ATS optimization error: {str(e)}")
            raise


# ============================================================================
# AGENT 3: RESUME WRITER (FIXED)
# ============================================================================

class ResumeWriterAgent:
    """
    AGENT 3: Resume Writer Agent
    
    Generates professional resume content.
    FIXED: Handles skills_section conversion properly
    """
    
    @staticmethod
    def write(profile: UserProfileInput, analysis: ProfileAnalysisOutput) -> ResumeWriterOutput:
        """Generate professional resume content"""
        
        context = f"""
        User: {profile.name}
        Career Level: {analysis.candidate_level}
        Primary Domain: {analysis.primary_domain}
        Target Role: {profile.target_role}
        
        Summary: {profile.summary}
        
        Experience:
        {json.dumps([exp.model_dump() for exp in profile.experiences], indent=2)}
        
        Skills: {', '.join(profile.skills)}
        """
        
        prompt = f"""Write professional resume content for a {analysis.candidate_level} professional. Respond with ONLY JSON:

{context}

Respond with ONLY this JSON format:
{{
    "professional_summary": "2-3 sentence summary",
    "experience_bullets": {{"Job Title": ["bullet1", "bullet2"]}},
    "skills_section": ["skill1", "skill2", "skill3"],
    "projects": [{{"name": "project", "description": "desc", "impact": "impact"}}]
}}"""
        
        try:
            response_text = call_ollama(prompt, max_tokens=1200)
            
            try:
                resume_data = json.loads(response_text)
                
                # FIXED: Convert skills_section items to strings
                if "skills_section" in resume_data:
                    if isinstance(resume_data["skills_section"], list):
                        resume_data["skills_section"] = [
                            str(item) if isinstance(item, dict) else str(item)
                            for item in resume_data["skills_section"]
                        ]
                    else:
                        resume_data["skills_section"] = []
                        
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    resume_data = json.loads(json_match.group())
                    # Apply fix to parsed data too
                    if "skills_section" in resume_data:
                        resume_data["skills_section"] = [
                            str(item) if isinstance(item, dict) else str(item)
                            for item in resume_data.get("skills_section", [])
                        ]
                else:
                    resume_data = {
                        "professional_summary": "Results-driven professional with expertise in the field.",
                        "experience_bullets": {profile.current_role: ["Achieved results", "Led initiatives"]},
                        "skills_section": [f"Technical: {', '.join(profile.skills[:3])}"],
                        "projects": [{"name": "Project", "description": "Key project", "impact": "High impact"}]
                    }
            
            logger.info(f"Resume content written for {profile.name}")
            
            return ResumeWriterOutput(**resume_data)
            
        except Exception as e:
            logger.error(f"Resume writing error: {str(e)}")
            raise


# ============================================================================
# AGENT 4: REVIEWER (FIXED)
# ============================================================================

class ReviewerAgent:
    """
    AGENT 4: Reviewer Agent (Quality Assurance)
    
    Validates and provides feedback on generated resume.
    FIXED: Handles dict/string conversions properly
    """
    
    @staticmethod
    def review(
        profile: UserProfileInput,
        resume_content: ResumeWriterOutput,
        ats_score: int
    ) -> ReviewerOutput:
        """Review resume quality"""
        
        content_text = f"""
        Professional Summary:
        {resume_content.professional_summary}
        
        Experience Bullets:
        {json.dumps(resume_content.experience_bullets, indent=2)}
        
        Skills:
        {', '.join(resume_content.skills_section)}
        """
        
        prompt = f"""Review this resume content for quality. Respond with ONLY JSON:

{content_text}

Respond with ONLY this JSON format:
{{
    "grammar_issues": [],
    "consistency_issues": [],
    "professionalism_score": 85,
    "final_feedback": ["Resume looks professional", "Well structured"],
    "is_ready": true
}}"""
        
        try:
            response_text = call_ollama(prompt, max_tokens=800)
            
            try:
                review_data = json.loads(response_text)
                
                # FIXED: Convert any dict items to strings
                if "consistency_issues" in review_data:
                    if isinstance(review_data["consistency_issues"], list):
                        review_data["consistency_issues"] = [
                            str(item) if isinstance(item, dict) else str(item)
                            for item in review_data["consistency_issues"]
                        ]
                    else:
                        review_data["consistency_issues"] = []
                
                if "grammar_issues" in review_data:
                    if isinstance(review_data["grammar_issues"], list):
                        review_data["grammar_issues"] = [
                            str(item) if isinstance(item, dict) else str(item)
                            for item in review_data["grammar_issues"]
                        ]
                    else:
                        review_data["grammar_issues"] = []
                        
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    review_data = json.loads(json_match.group())
                    # Apply fixes to parsed data too
                    if "consistency_issues" in review_data:
                        review_data["consistency_issues"] = [
                            str(item) if isinstance(item, dict) else str(item)
                            for item in review_data.get("consistency_issues", [])
                        ]
                    if "grammar_issues" in review_data:
                        review_data["grammar_issues"] = [
                            str(item) if isinstance(item, dict) else str(item)
                            for item in review_data.get("grammar_issues", [])
                        ]
                else:
                    review_data = {
                        "grammar_issues": [],
                        "consistency_issues": [],
                        "professionalism_score": 85,
                        "final_feedback": ["Resume looks good"],
                        "is_ready": True
                    }
            
            logger.info(f"Resume review complete - Ready: {review_data.get('is_ready', True)}")
            
            return ReviewerOutput(**review_data)
            
        except Exception as e:
            logger.error(f"Resume review error: {str(e)}")
            raise
