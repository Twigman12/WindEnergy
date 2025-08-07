#!/usr/bin/env python3
"""
Clean Energy Investment Analyzer

This script analyzes individual clean energy projects using Google AI to provide
detailed investment insights and scoring for Con Edison's clean energy portfolio.
"""

import os
import json
import pandas as pd
import google.generativeai as genai
from typing import Dict, List, Optional
from dotenv import load_dotenv
import logging
import time
import random

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('analyzer_investment.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class CleanEnergyInvestmentAnalyzer:
    """
    AI-powered analyzer that evaluates clean energy projects for investment potential.
    Focuses on market opportunity, competitive advantage, and alignment with Con Edison's goals.
    """
    
    def __init__(self):
        """Initialize the analyzer with Google AI API key."""
        api_key = os.getenv('GOOGLE_AI_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_AI_API_KEY environment variable is required")
        
        # Configure Google AI
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        
        self.data_dir = "data"
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Rate limiting configuration
        self.requests_per_minute = 10
        self.request_times = []
        self.max_retries = 3
        self.base_delay = 60
        
        # Investment analysis schema
        self.schema = {
            "project_name": "str",
            "domain_research_summary": "str",
            "key_technologies": ["str"],
            "alignment_score": "int",  # 0-100
            "investment_thesis_alignment": "str",
            "project_stage": "str",
            "funding_raised_to_date": "str",
            "funding_round_details": "str",
            "competitor_analysis": {
                "direct_competitors": ["str"],
                "indirect_competitors": ["str"],
                "market_differentiation": "str"
            },
            "market_size_and_opportunity": "str",
            "profitability_potential": "str",
            "con_edison_strategic_fit": "str",
            "alternatives_and_risks": "str"
        }
    
    def _rate_limit_check(self):
        """Check and enforce rate limiting."""
        current_time = time.time()
        
        # Remove requests older than 1 minute
        self.request_times = [t for t in self.request_times if current_time - t < 60]
        
        # If we've made too many requests, wait
        if len(self.request_times) >= self.requests_per_minute:
            wait_time = 60 - (current_time - self.request_times[0])
            if wait_time > 0:
                logger.info(f"Rate limit reached. Waiting {wait_time:.1f} seconds...")
                time.sleep(wait_time)
                self.request_times = [t for t in self.request_times if current_time - t < 60]
        
        # Add current request time
        self.request_times.append(current_time)
    
    def _make_api_request(self, prompt: str, retry_count: int = 0) -> Optional[str]:
        """Make API request with retry logic and rate limiting."""
        try:
            # Rate limit check
            self._rate_limit_check()
            
            # Add jitter to avoid thundering herd
            jitter = random.uniform(0, 2)
            time.sleep(jitter)
            
            response = self.model.generate_content(prompt)
            
            if response and response.text:
                return response.text
            else:
                logger.warning("Empty response from API")
                return None
                
        except Exception as e:
            logger.error(f"API request failed: {e}")
            
            if retry_count < self.max_retries:
                delay = self.base_delay * (2 ** retry_count) + random.uniform(0, 10)
                logger.info(f"Retrying in {delay:.1f} seconds... (attempt {retry_count + 1}/{self.max_retries})")
                time.sleep(delay)
                return self._make_api_request(prompt, retry_count + 1)
            else:
                logger.error(f"Max retries exceeded for API request")
                return None
    
    def analyze_project(self, project_data: Dict) -> Dict:
        """
        Analyze a single clean energy project for investment potential.
        
        Args:
            project_data: Dictionary containing project information
            
        Returns:
            Dict containing detailed investment analysis
        """
        try:
            # Create comprehensive prompt for investment analysis
            prompt = self._create_investment_analysis_prompt(project_data)
            
            # Make API request
            response = self._make_api_request(prompt)
            
            if response:
                # Parse the response
                analysis = self._parse_investment_analysis(response, project_data)
                return analysis
            else:
                logger.warning(f"Failed to analyze project: {project_data.get('project_name', 'Unknown')}")
                return self._get_default_analysis(project_data)
                
        except Exception as e:
            logger.error(f"Error analyzing project {project_data.get('project_name', 'Unknown')}: {e}")
            return self._get_default_analysis(project_data)
    
    def _create_investment_analysis_prompt(self, project_data: Dict) -> str:
        """Create a comprehensive prompt for investment analysis."""
        
        project_name = project_data.get('project_name', 'Unknown Project')
        company_name = project_data.get('company_name', 'Unknown Company')
        description = project_data.get('description', '')
        funding_stage = project_data.get('funding_stage', 'Unknown')
        funding_amount = project_data.get('funding_amount', 'Unknown')
        location = project_data.get('location', 'Unknown')
        
        prompt = f"""
You are an expert investment analyst specializing in clean energy investments for Con Edison, a major utility company in New York. 

Analyze the following clean energy project for investment potential:

PROJECT INFORMATION:
- Project Name: {project_name}
- Company: {company_name}
- Description: {description}
- Funding Stage: {funding_stage}
- Funding Amount: {funding_amount}
- Location: {location}

Please provide a comprehensive investment analysis in the following JSON format:

{{
    "project_name": "{project_name}",
    "domain_research_summary": "Brief understanding of the project's technology and market",
    "key_technologies": ["technology1", "technology2"],
    "alignment_score": 85,
    "investment_thesis_alignment": "Detailed explanation of why this project aligns with Con Edison's clean energy investment goals",
    "project_stage": "{funding_stage}",
    "funding_raised_to_date": "{funding_amount}",
    "funding_round_details": "Details about the latest funding round and investors",
    "competitor_analysis": {{
        "direct_competitors": ["competitor1", "competitor2"],
        "indirect_competitors": ["competitor3", "competitor4"],
        "market_differentiation": "What makes this project unique in the market"
    }},
    "market_size_and_opportunity": "Analysis of market size and growth potential",
    "profitability_potential": "Assessment of the project's potential for profitability",
    "con_edison_strategic_fit": "How this project fits Con Edison's strategic clean energy goals",
    "alternatives_and_risks": "Key risks and alternative investment opportunities"
}}

IMPORTANT GUIDELINES:
1. Alignment score should be 0-100 based on fit with Con Edison's clean energy portfolio
2. Focus on market opportunity, competitive advantage, and strategic fit
3. Consider regulatory environment, scalability, and exit potential
4. Be realistic about risks and challenges
5. Provide specific, actionable insights for investment decision-making

Respond only with valid JSON.
"""
        
        return prompt
    
    def _parse_investment_analysis(self, response: str, project_data: Dict) -> Dict:
        """Parse the AI response into structured analysis data."""
        try:
            # Try to extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start != -1 and json_end != 0:
                json_str = response[json_start:json_end]
                analysis = json.loads(json_str)
                
                # Ensure all required fields are present
                analysis = self._validate_analysis_fields(analysis, project_data)
                
                return analysis
            else:
                logger.warning("Could not find JSON in response")
                return self._get_default_analysis(project_data)
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            return self._get_default_analysis(project_data)
        except Exception as e:
            logger.error(f"Error parsing analysis: {e}")
            return self._get_default_analysis(project_data)
    
    def _validate_analysis_fields(self, analysis: Dict, project_data: Dict) -> Dict:
        """Ensure all required fields are present in the analysis."""
        required_fields = {
            "project_name": project_data.get('project_name', 'Unknown Project'),
            "domain_research_summary": "Analysis pending",
            "key_technologies": [],
            "alignment_score": 50,
            "investment_thesis_alignment": "Analysis pending",
            "project_stage": project_data.get('funding_stage', 'Unknown'),
            "funding_raised_to_date": project_data.get('funding_amount', 'Unknown'),
            "funding_round_details": "Details pending",
            "competitor_analysis": {
                "direct_competitors": [],
                "indirect_competitors": [],
                "market_differentiation": "Analysis pending"
            },
            "market_size_and_opportunity": "Analysis pending",
            "profitability_potential": "Analysis pending",
            "con_edison_strategic_fit": "Analysis pending",
            "alternatives_and_risks": "Analysis pending"
        }
        
        # Merge with defaults for missing fields
        for field, default_value in required_fields.items():
            if field not in analysis:
                analysis[field] = default_value
            elif isinstance(default_value, dict) and isinstance(analysis[field], dict):
                for subfield, subdefault in default_value.items():
                    if subfield not in analysis[field]:
                        analysis[field][subfield] = subdefault
        
        return analysis
    
    def _get_default_analysis(self, project_data: Dict) -> Dict:
        """Return default analysis when AI analysis fails."""
        return {
            "project_name": project_data.get('project_name', 'Unknown Project'),
            "domain_research_summary": "Analysis failed - manual review required",
            "key_technologies": [],
            "alignment_score": 50,
            "investment_thesis_alignment": "Analysis failed - manual review required",
            "project_stage": project_data.get('funding_stage', 'Unknown'),
            "funding_raised_to_date": project_data.get('funding_amount', 'Unknown'),
            "funding_round_details": "Details unavailable",
            "competitor_analysis": {
                "direct_competitors": [],
                "indirect_competitors": [],
                "market_differentiation": "Analysis failed - manual review required"
            },
            "market_size_and_opportunity": "Analysis failed - manual review required",
            "profitability_potential": "Analysis failed - manual review required",
            "con_edison_strategic_fit": "Analysis failed - manual review required",
            "alternatives_and_risks": "Analysis failed - manual review required"
        }
    
    def process_raw_projects(self) -> None:
        """Process all raw projects and generate investment analysis."""
        raw_projects_file = os.path.join(self.data_dir, 'raw_projects.json')
        analyzed_projects_file = os.path.join(self.data_dir, 'analyzed_projects.json')
        
        try:
            # Load raw projects
            with open(raw_projects_file, 'r', encoding='utf-8') as f:
                raw_projects = json.load(f)
            
            logger.info(f"Processing {len(raw_projects)} projects for investment analysis...")
            
            analyzed_projects = []
            
            for i, project in enumerate(raw_projects, 1):
                logger.info(f"Analyzing project {i}/{len(raw_projects)}: {project.get('project_name', 'Unknown')}")
                
                # Analyze the project
                analysis = self.analyze_project(project)
                
                # Combine raw data with analysis
                full_analysis = {**project, **analysis}
                analyzed_projects.append(full_analysis)
                
                # Save progress periodically
                if i % 10 == 0:
                    with open(analyzed_projects_file, 'w', encoding='utf-8') as f:
                        json.dump(analyzed_projects, f, indent=2, ensure_ascii=False)
                    logger.info(f"Progress saved: {i}/{len(raw_projects)} projects analyzed")
            
            # Save final results
            with open(analyzed_projects_file, 'w', encoding='utf-8') as f:
                json.dump(analyzed_projects, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Investment analysis complete. Results saved to {analyzed_projects_file}")
            
            # Generate summary statistics
            self._generate_investment_summary(analyzed_projects)
            
        except FileNotFoundError:
            logger.error(f"Raw projects file not found: {raw_projects_file}")
            raise
        except Exception as e:
            logger.error(f"Error processing projects: {e}")
            raise
    
    def _generate_investment_summary(self, analyzed_projects: List[Dict]) -> None:
        """Generate summary statistics for the analyzed projects."""
        if not analyzed_projects:
            return
        
        # Calculate summary statistics
        alignment_scores = [p.get('alignment_score', 0) for p in analyzed_projects]
        avg_alignment = sum(alignment_scores) / len(alignment_scores)
        
        funding_stages = {}
        for project in analyzed_projects:
            stage = project.get('project_stage', 'Unknown')
            funding_stages[stage] = funding_stages.get(stage, 0) + 1
        
        # Create summary
        summary = {
            "total_projects": len(analyzed_projects),
            "average_alignment_score": round(avg_alignment, 2),
            "funding_stage_distribution": funding_stages,
            "high_alignment_projects": len([p for p in analyzed_projects if p.get('alignment_score', 0) >= 80]),
            "medium_alignment_projects": len([p for p in analyzed_projects if 50 <= p.get('alignment_score', 0) < 80]),
            "low_alignment_projects": len([p for p in analyzed_projects if p.get('alignment_score', 0) < 50])
        }
        
        # Save summary
        summary_file = os.path.join(self.data_dir, 'investment_summary.json')
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Investment summary saved to {summary_file}")
        logger.info(f"Summary: {summary}")

def main():
    """Main function to run the investment analyzer."""
    try:
        analyzer = CleanEnergyInvestmentAnalyzer()
        analyzer.process_raw_projects()
        print("✅ Investment analysis complete!")
        
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main() 