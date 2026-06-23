"""
Convert Resume JSON to Word Document (.docx)
Converts the resume output to a beautiful, professional Word format
"""

import json
import sys
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

def json_to_word(json_file, output_file):
    """
    Convert resume JSON to Word document
    
    Args:
        json_file: Path to resume JSON file
        output_file: Path to output .docx file
    """
    
    # Read JSON
    with open(json_file, 'r') as f:
        resume_data = json.load(f)
    
    # Create Word document
    doc = Document()
    
    # Set margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
    
    # ==================== HEADER ====================
    
    # Get user info
    name = resume_data.get('user_name', 'Your Name')
    email = resume_data.get('profile_data', {}).get('email', 'email@example.com')
    phone = resume_data.get('profile_data', {}).get('phone', '(555) 555-5555')
    
    # Add name
    name_para = doc.add_paragraph()
    name_run = name_para.add_run(name)
    name_run.font.size = Pt(16)
    name_run.font.bold = True
    name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Add contact info
    contact_para = doc.add_paragraph(f"{email} | {phone}")
    contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    contact_para_format = contact_para.paragraph_format
    contact_para_format.space_after = Pt(6)
    
    # Add line separator
    doc.add_paragraph('_' * 80).paragraph_format.space_after = Pt(6)
    
    # ==================== PROFESSIONAL SUMMARY ====================
    
    summary_text = resume_data.get('resume_content', {}).get('professional_summary', '')
    if summary_text:
        summary_heading = doc.add_paragraph('PROFESSIONAL SUMMARY')
        summary_heading.style = 'Heading 2'
        summary_heading_run = summary_heading.runs[0]
        summary_heading_run.font.bold = True
        summary_heading_run.font.size = Pt(12)
        
        summary_para = doc.add_paragraph(summary_text)
        summary_para.paragraph_format.space_after = Pt(6)
    
    # ==================== EXPERIENCE ====================
    
    experience_bullets = resume_data.get('resume_content', {}).get('experience_bullets', {})
    if experience_bullets:
        exp_heading = doc.add_paragraph('EXPERIENCE')
        exp_heading.style = 'Heading 2'
        exp_heading_run = exp_heading.runs[0]
        exp_heading_run.font.bold = True
        exp_heading_run.font.size = Pt(12)
        
        for job_title, bullets in experience_bullets.items():
            # Job title
            job_para = doc.add_paragraph(job_title)
            job_para_run = job_para.runs[0]
            job_para_run.font.bold = True
            job_para_run.font.size = Pt(11)
            job_para.paragraph_format.space_before = Pt(6)
            job_para.paragraph_format.space_after = Pt(3)
            
            # Bullets
            for bullet in bullets:
                bullet_para = doc.add_paragraph(bullet, style='List Bullet')
                bullet_para.paragraph_format.space_after = Pt(3)
        
        doc.add_paragraph().paragraph_format.space_after = Pt(3)
    
    # ==================== SKILLS ====================
    
    skills = resume_data.get('resume_content', {}).get('skills_section', [])
    if skills:
        skills_heading = doc.add_paragraph('SKILLS')
        skills_heading.style = 'Heading 2'
        skills_heading_run = skills_heading.runs[0]
        skills_heading_run.font.bold = True
        skills_heading_run.font.size = Pt(12)
        
        # Group skills
        for skill_group in skills:
            skill_para = doc.add_paragraph(skill_group)
            skill_para.paragraph_format.space_after = Pt(3)
        
        doc.add_paragraph().paragraph_format.space_after = Pt(3)
    
    # ==================== PROJECTS (Optional) ====================
    
    projects = resume_data.get('resume_content', {}).get('projects', [])
    if projects:
        projects_heading = doc.add_paragraph('PROJECTS')
        projects_heading.style = 'Heading 2'
        projects_heading_run = projects_heading.runs[0]
        projects_heading_run.font.bold = True
        projects_heading_run.font.size = Pt(12)
        
        for project in projects:
            project_name = project.get('name', 'Project')
            project_desc = project.get('description', '')
            project_impact = project.get('impact', '')
            
            # Project name
            proj_para = doc.add_paragraph(project_name)
            proj_para_run = proj_para.runs[0]
            proj_para_run.font.bold = True
            proj_para.paragraph_format.space_before = Pt(6)
            proj_para.paragraph_format.space_after = Pt(3)
            
            # Description
            if project_desc:
                desc_para = doc.add_paragraph(f"Description: {project_desc}")
                desc_para.paragraph_format.space_after = Pt(2)
            
            # Impact
            if project_impact:
                impact_para = doc.add_paragraph(f"Impact: {project_impact}")
                impact_para.paragraph_format.space_after = Pt(3)
    
    # ==================== SAVE ====================
    
    doc.save(output_file)
    print(f"✅ Resume saved to: {output_file}")
    print(f"✅ Open the file to see your beautiful resume!")

if __name__ == "__main__":
    # Default files
    json_file = "resume_output.json"
    output_file = "Resume.docx"
    
    # Allow command line arguments
    if len(sys.argv) > 1:
        json_file = sys.argv[1]
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    
    try:
        json_to_word(json_file, output_file)
    except FileNotFoundError:
        print(f"❌ Error: {json_file} not found!")
        print("\nTo use this script:")
        print("1. First, save your resume JSON to a file:")
        print("   curl ... > resume_output.json")
        print("\n2. Then run this script:")
        print("   python resume_to_word.py resume_output.json Resume.docx")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
