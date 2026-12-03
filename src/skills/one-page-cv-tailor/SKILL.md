---
name: one-page-cv-tailor
description: Tailor a single-page technical resume (CV) to a specific job description using structured variables for docxtpl. Enforce one-page limits, positive impact-driven phrasing, and engineering-focused positioning.
---

# One-Page Technical CV Tailoring Playbook

## Core Constraints (Strict)
1. **Strict One-Page Limit:** Keep total word count compact so the rendered `.docx` template never spills onto page 2.
   - **Professional Summary:** 2–3 lines max (35–45 words).
   - **Experience Bullets:** Max 3–4 bullets per recent role, 2 bullets for older roles. Max 18–22 words per bullet.
   - **Projects:** Top 2–3 most relevant AI/Engineering projects, 1–2 concise lines each.
2. **Positive, Impact-First Phrasing:**
   - Start every bullet with a strong past-tense action verb (*Architected, Built, Reduced, Scaled, Deployed*).
   - Never use apologetic, negative, or hedging language about missing skills. Emphasize transferable engineering depth and fast ramp-up.
3. **Role Positioning:**
   - Highlight hands-on Software, Algorithms, Production, and Agentic AI engineering.
   - Frame leadership roles (e.g., Algorithms Team Leader) around system architecture, technical ownership, and engineering delivery rather than pure people management (unless the JD explicitly asks for management).
4. **ATS & JD Alignment:**
   - Mirror exact technical keywords and stack terminology from the target Job Description naturally inside the Summary, Skills section, and Experience bullets without keyword stuffing.
5. **Output Integrity:**
   - Populate every required `docxtpl` placeholder cleanly with valid strings/lists; never leave raw placeholders or markdown artifacts inside Word fields.