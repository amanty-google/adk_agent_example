# SCOPE.md - Automated Blog Writer Agent

## 1. Project Overview
The **Automated Blog Writer Agent** is an AI-powered system built using the Google Agent Development Kit (ADK) that automates the process of researching, drafting, editing, and publishing blog posts. The goal is to scale blog production and improve quality while reducing manual effort.

## 2. Stakeholders
- **FSA Technical Owner:** Antigravity (AI Coding Assistant)
- **Customer / Lead Developer:** Aman Tyagi (amanty-google)
- **End User:** Blog managers and content creators looking to publish high-quality articles to Medium.

## 3. Success Criteria
- Automated parsing of input briefs/documents and fetching/extracting data from reference URLs.
- Coherent, SEO-optimized, well-structured blog drafts in Markdown format.
- Successful publication of final drafts to Medium via the Medium API.
- Modular, testable, and clean ADK architecture.

## 4. Timeline
- **Sprint 1:** Architecture & Setup (Project scaffolding, ADK environment setup).
- **Sprint 2:** Core Agents & Tools (Researcher with web fetcher, Writer with outline drafting, Editor with critiquing).
- **Sprint 3:** Publishing & Integration (Medium publishing tool integration, end-to-end sequential workflow test).

## 5. Out of Scope
- Direct integration with non-Medium platforms (e.g., WordPress, Substack) in this phase.
- Managing Medium comments or tracking analytics.
- Fine-tuning custom LLMs.
- *Anything not explicitly stated in the scope document is out of scope for this project.*

## 6. Gap Analysis
- **Scraping blockages:** Some reference URLs may have anti-scraping protections (e.g., Cloudflare). A simple web scraper will be built first, with fallback to parsing raw HTML.
- **Medium API Rate Limits:** The API has rate limits (typically 210 posts per day per user).
