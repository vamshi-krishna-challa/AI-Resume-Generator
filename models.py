"""
DATA MODELS MODULE
==================
This module defines all the data structures used throughout the application.
It ensures type safety and validates all incoming/outgoing data.

Why Models Matter:
- Type safety: Python knows what data type to expect
- Validation: Automatic checking that required fields exist
- Documentation: Self-documenting API (shows what's expected)
- Error Messages: Clear feedback if data is invalid
"""

from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime


# ============================================================================
# INPUT MODELS (What the user sends to the API)
# ============================================================================

class ExperienceInput(BaseModel):
    """Represents a single job/work experience"""
    title: str = Field(..., description="Job title")
    company: str = Field(..., description="Company name")
    duration_years: float = Field(..., description="How many years in this role")
    key_achievements: List[str] = Field(..., description="Main accomplishments")
    technologies_used: List[str] = Field(..., description="Tech stack used")


class EducationInput(BaseModel):
    """Represents educational background"""
    degree: str = Field(..., description="Degree name (e.g., Bachelor's)")
    field: str = Field(..., description="Field of study")
    institution: str = Field(..., description="School/University name")
    graduation_year: int = Field(..., description="When did you graduate")
    gpa: Optional[float] = Field(None, description="GPA (optional)")


class CertificationInput(BaseModel):
    """Represents professional certifications"""
    name: str = Field(..., description="Certification name")
    issuer: str = Field(..., description="Who issued it")
    date_obtained: str = Field(..., description="When obtained")


class UserProfileInput(BaseModel):
    """
    Main input model - All user information
    This is what the user sends when creating a resume
    """
    name: str = Field(..., description="Full name")
    email: EmailStr = Field(..., description="Email address")
    phone: str = Field(..., description="Phone number")
    
    # Professional info
    current_role: str = Field(..., description="Current job title")
    summary: str = Field(..., description="Brief professional summary")
    
    # Experience and education
    experiences: List[ExperienceInput] = Field(..., description="Work history")
    education: List[EducationInput] = Field(..., description="Educational background")
    certifications: Optional[List[CertificationInput]] = Field(None, description="Professional certs")
    
    # Skills and interests
    skills: List[str] = Field(..., description="Professional skills")
    target_role: str = Field(..., description="What role are you targeting")
    target_industry: str = Field(..., description="What industry")


# ============================================================================
# AGENT OUTPUT MODELS (What each agent produces)
# ============================================================================

class ProfileAnalysisOutput(BaseModel):
    """Output from Profile Analyzer Agent"""
    candidate_level: str = Field(..., description="Junior/Mid/Senior")
    primary_domain: str = Field(..., description="Main expertise area")
    years_experience: float = Field(..., description="Total years of experience")
    key_strengths: List[str] = Field(..., description="Top 3-5 strengths identified")
    experience_score: float = Field(..., description="Score 0-100 based on experience")


class ATSOptimizationOutput(BaseModel):
    """Output from ATS Optimization Agent"""
    missing_keywords: List[str] = Field(..., description="Important keywords not in resume")
    ats_score: int = Field(..., description="How well optimized for ATS systems (0-100)")
    formatting_suggestions: List[str] = Field(..., description="How to format better")
    keyword_recommendations: List[str] = Field(..., description="Keywords to add")
    industry_alignment_score: int = Field(..., description="How well aligned with target role")


class ResumeWriterOutput(BaseModel):
    """Output from Resume Writer Agent"""
    professional_summary: str = Field(..., description="Opening paragraph")
    experience_bullets: Dict[str, List[str]] = Field(..., description="Bullets per job")
    skills_section: List[str] = Field(..., description="Organized skills list")
    projects: List[Dict[str, str]] = Field(..., description="Key projects with descriptions")


class ReviewerOutput(BaseModel):
    """Output from Reviewer Agent"""
    grammar_issues: List[str] = Field(default=[], description="Grammar/spelling problems found")
    consistency_issues: List[str] = Field(default=[], description="Inconsistencies in formatting")
    professionalism_score: int = Field(..., description="0-100 professionalism rating")
    final_feedback: List[str] = Field(..., description="Final recommendations")
    is_ready: bool = Field(..., description="Is resume production-ready")


# ============================================================================
# FINAL RESPONSE MODEL (What the API returns)
# ============================================================================

class ResumeGenerationResponse(BaseModel):
    """
    Final response sent to the user
    Contains all agent outputs combined into one structured response
    """
    # Status info
    request_id: str = Field(..., description="Unique ID for tracking")
    timestamp: datetime = Field(..., description="When generated")
    status: str = Field(..., description="success/error")
    
    # User info (echoed back)
    user_name: str = Field(..., description="User's name")
    target_role: str = Field(..., description="Target role")
    
    # Agent outputs
    profile_analysis: ProfileAnalysisOutput = Field(..., description="Agent 1 output")
    ats_optimization: ATSOptimizationOutput = Field(..., description="Agent 2 output")
    resume_content: ResumeWriterOutput = Field(..., description="Agent 3 output")
    review: ReviewerOutput = Field(..., description="Agent 4 output")
    
    # Overall scores
    overall_quality_score: float = Field(..., description="0-100 overall rating")
    recommendations_for_user: List[str] = Field(..., description="Action items for user")
    
    # Raw resume text (optional)
    resume_text: Optional[str] = Field(None, description="Formatted text version")


# ============================================================================
# ERROR RESPONSE MODEL
# ============================================================================

class ErrorResponse(BaseModel):
    """
    Standardized error response
    All errors return in this format for consistency
    """
    error: str = Field(..., description="Error message")
    error_code: str = Field(..., description="Error code for debugging")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional details")
    timestamp: datetime = Field(..., description="When error occurred")


# ============================================================================
# AUTHENTICATION MODELS
# ============================================================================

class TokenRequest(BaseModel):
    """Request to get an authentication token"""
    api_key: str = Field(..., description="Your API key")


class TokenResponse(BaseModel):
    """Response with authentication token"""
    token: str = Field(..., description="JWT token for requests")
    expires_in: int = Field(..., description="Token expiration in seconds")
