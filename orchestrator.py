"""
ORCHESTRATOR MODULE
===================
Coordinates all four AI agents in a workflow.

The orchestrator is the "conductor" that:
1. Takes user input
2. Runs agents in the right order
3. Passes output from one agent to the next
4. Handles errors gracefully
5. Combines all results into final output

Why an Orchestrator?
- Manages complexity: Coordinates 4 different agents
- Error handling: If one agent fails, we catch it
- Logging: Tracks progress through the pipeline
- Extensibility: Easy to add new agents later
- Monitoring: Reports what's happening at each step

Execution Flow:
    User Profile
        ↓
    [Agent 1: Profile Analyzer] → Analysis Data
        ↓
    [Agent 2: ATS Optimizer] → ATS Scores & Keywords
        ↓
    [Agent 3: Resume Writer] → Resume Content
        ↓
    [Agent 4: Reviewer] → Quality Feedback
        ↓
    Final Response with all data
"""

import logging
import uuid
from datetime import datetime
from typing import Optional

from models import (
    UserProfileInput,
    ResumeGenerationResponse,
    ProfileAnalysisOutput,
    ATSOptimizationOutput,
    ResumeWriterOutput,
    ReviewerOutput
)
from agents import (
    ProfileAnalyzerAgent,
    ATSOptimizationAgent,
    ResumeWriterAgent,
    ReviewerAgent
)

logger = logging.getLogger(__name__)


class ResumeOrchestrator:
    """
    Main orchestrator that coordinates all agents
    
    Think of it like a conductor in an orchestra:
    - Each agent is a musician (plays their part well)
    - Conductor coordinates them (makes sure they play in order)
    - Result is a beautiful symphony (perfect resume)
    """
    
    def __init__(self):
        """Initialize the orchestrator with all agents"""
        self.profile_analyzer = ProfileAnalyzerAgent()
        self.ats_optimizer = ATSOptimizationAgent()
        self.resume_writer = ResumeWriterAgent()
        self.reviewer = ReviewerAgent()
        
        logger.info("Orchestrator initialized with 4 agents")
    
    def generate_resume(
        self,
        profile: UserProfileInput,
        user_id: str
    ) -> ResumeGenerationResponse:
        """
        Main method: Generate a complete resume through all agents
        
        Process:
        1. AGENT 1: Analyze profile
        2. AGENT 2: Optimize for ATS
        3. AGENT 3: Write resume content
        4. AGENT 4: Review quality
        5. Combine all results
        
        Args:
            profile: User's profile information
            user_id: User's ID for tracking
            
        Returns:
            Complete ResumeGenerationResponse with all data
            
        Raises:
            Exception: Caught and logged, returns error info
        """
        
        request_id = str(uuid.uuid4())
        logger.info(f"[{request_id}] Starting resume generation for {profile.name}")
        
        try:
            # ================================================================
            # STEP 1: AGENT 1 - PROFILE ANALYZER
            # ================================================================
            logger.info(f"[{request_id}] Step 1/4: Running Profile Analyzer Agent")
            
            profile_analysis = self.profile_analyzer.analyze(profile)
            
            logger.info(f"[{request_id}] ✓ Profile Analysis Complete")
            logger.info(f"   - Level: {profile_analysis.candidate_level}")
            logger.info(f"   - Domain: {profile_analysis.primary_domain}")
            logger.info(f"   - Years: {profile_analysis.years_experience}")
            
            # ================================================================
            # STEP 2: AGENT 2 - ATS OPTIMIZER
            # ================================================================
            logger.info(f"[{request_id}] Step 2/4: Running ATS Optimization Agent")
            
            ats_optimization = self.ats_optimizer.optimize(
                profile,
                profile.target_role
            )
            
            logger.info(f"[{request_id}] ✓ ATS Optimization Complete")
            logger.info(f"   - ATS Score: {ats_optimization.ats_score}/100")
            logger.info(f"   - Industry Alignment: {ats_optimization.industry_alignment_score}/100")
            logger.info(f"   - Missing Keywords: {len(ats_optimization.missing_keywords)}")
            
            # ================================================================
            # STEP 3: AGENT 3 - RESUME WRITER
            # ================================================================
            logger.info(f"[{request_id}] Step 3/4: Running Resume Writer Agent")
            
            resume_content = self.resume_writer.write(
                profile,
                profile_analysis
            )
            
            logger.info(f"[{request_id}] ✓ Resume Content Written")
            logger.info(f"   - Summary: {len(resume_content.professional_summary)} chars")
            logger.info(f"   - Experience Bullets: {sum(len(b) for b in resume_content.experience_bullets.values())}")
            logger.info(f"   - Skills Listed: {len(resume_content.skills_section)}")
            logger.info(f"   - Projects: {len(resume_content.projects)}")
            
            # ================================================================
            # STEP 4: AGENT 4 - REVIEWER
            # ================================================================
            logger.info(f"[{request_id}] Step 4/4: Running Reviewer Agent")
            
            review = self.reviewer.review(
                profile,
                resume_content,
                ats_optimization.ats_score
            )
            
            logger.info(f"[{request_id}] ✓ Quality Review Complete")
            logger.info(f"   - Professionalism: {review.professionalism_score}/100")
            logger.info(f"   - Production Ready: {review.is_ready}")
            logger.info(f"   - Grammar Issues Found: {len(review.grammar_issues)}")
            logger.info(f"   - Consistency Issues: {len(review.consistency_issues)}")
            
            # ================================================================
            # COMBINE ALL RESULTS
            # ================================================================
            logger.info(f"[{request_id}] Combining all agent outputs")
            
            # Calculate overall quality score
            overall_score = self._calculate_overall_score(
                profile_analysis,
                ats_optimization,
                review
            )
            
            # Generate recommendations
            recommendations = self._generate_recommendations(
                profile_analysis,
                ats_optimization,
                review
            )
            
            # Build final response
            response = ResumeGenerationResponse(
                request_id=request_id,
                timestamp=datetime.utcnow(),
                status="success",
                
                user_name=profile.name,
                target_role=profile.target_role,
                
                profile_analysis=profile_analysis,
                ats_optimization=ats_optimization,
                resume_content=resume_content,
                review=review,
                
                overall_quality_score=overall_score,
                recommendations_for_user=recommendations,
                resume_text=self._format_resume_text(profile, resume_content)
            )
            
            logger.info(f"[{request_id}] ✓ Resume generation SUCCESSFUL")
            logger.info(f"   - Overall Quality Score: {overall_score:.1f}/100")
            logger.info(f"   - Status: {response.status}")
            
            return response
        
        except Exception as e:
            # If anything goes wrong, log it and raise
            logger.error(f"[{request_id}] ✗ Resume generation FAILED")
            logger.error(f"   - Error: {str(e)}")
            logger.error(f"   - Type: {type(e).__name__}")
            
            # Re-raise so FastAPI can handle it
            raise
    
    # ========================================================================
    # HELPER METHODS
    # ========================================================================
    
    @staticmethod
    def _calculate_overall_score(
        analysis: ProfileAnalysisOutput,
        ats: ATSOptimizationOutput,
        review: ReviewerOutput
    ) -> float:
        """
        Calculate overall quality score by combining all agents' scores
        
        Weights:
        - Profile Analysis: 20% (foundation)
        - ATS Optimization: 30% (matching jobs)
        - Professionalism: 50% (final quality)
        """
        
        profile_contrib = analysis.experience_score * 0.20
        ats_contrib = ats.ats_score * 0.30
        prof_contrib = review.professionalism_score * 0.50
        
        overall = profile_contrib + ats_contrib + prof_contrib
        
        return round(overall, 1)
    
    @staticmethod
    def _generate_recommendations(
        analysis: ProfileAnalysisOutput,
        ats: ATSOptimizationOutput,
        review: ReviewerOutput
    ) -> list[str]:
        """
        Generate actionable recommendations for the user
        
        Based on all agent findings, suggest what user should do
        """
        recommendations = []
        
        # From ATS Agent
        if ats.ats_score < 70:
            recommendations.append(
                f"ATS score is {ats.ats_score}/100. Add these keywords: {', '.join(ats.missing_keywords[:5])}"
            )
        
        # From Reviewer Agent
        if not review.is_ready:
            recommendations.append(f"Resume needs work before sending: {review.final_feedback[0]}")
        
        if review.grammar_issues:
            recommendations.append(f"Fix {len(review.grammar_issues)} grammar/spelling issues before submitting")
        
        # General recommendations
        if analysis.years_experience < 3:
            recommendations.append("Consider adding more detail about your projects and impact")
        
        if len(ats.keyword_recommendations) > 0:
            recommendations.append(f"Add industry keywords for better ATS matching: {', '.join(ats.keyword_recommendations[:3])}")
        
        # Add review feedback
        recommendations.extend(review.final_feedback[:2])
        
        return recommendations
    
    @staticmethod
    def _format_resume_text(
        profile: UserProfileInput,
        resume: ResumeWriterOutput
    ) -> str:
        """
        Format resume content as readable text
        
        Creates a nicely formatted text version of the resume
        """
        
        lines = []
        
        # Header
        lines.append(f"{profile.name.upper()}")
        lines.append(f"{profile.email} | {profile.phone}")
        lines.append("")
        
        # Professional Summary
        lines.append("PROFESSIONAL SUMMARY")
        lines.append("-" * 50)
        lines.append(resume.professional_summary)
        lines.append("")
        
        # Experience
        lines.append("EXPERIENCE")
        lines.append("-" * 50)
        for job_title, bullets in resume.experience_bullets.items():
            lines.append(f"{job_title}")
            for bullet in bullets:
                lines.append(f"  • {bullet}")
            lines.append("")
        
        # Skills
        lines.append("SKILLS")
        lines.append("-" * 50)
        for skill_line in resume.skills_section:
            lines.append(f"  • {skill_line}")
        lines.append("")
        
        # Projects
        if resume.projects:
            lines.append("KEY PROJECTS")
            lines.append("-" * 50)
            for project in resume.projects:
                lines.append(f"{project.get('name', 'Project')}")
                lines.append(f"  {project.get('description', '')}")
                lines.append(f"  Impact: {project.get('impact', '')}")
                lines.append("")
        
        return "\n".join(lines)
