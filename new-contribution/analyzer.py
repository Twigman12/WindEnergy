#!/usr/bin/env python3
"""
Con Edison Strategic Investment Intelligence Platform - AI Analyzer

This script processes raw scraped data using Google AI to extract structured insights
and identify strategic investment opportunities for Con Edison's regulated utility business.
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
        logging.FileHandler('analyzer.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ConEdisonStrategicAnalyzer:
    """
    AI-powered analyzer that evaluates opportunities for Con Edison's regulated utility business.
    Focuses on grid reliability, CLCPA compliance, and rate-based asset potential.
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
        self.requests_per_minute = 10  # Conservative limit
        self.request_times = []
        self.max_retries = 3
        self.base_delay = 60  # Base delay in seconds for rate limit
        
        # Utility strategic investment schema
        self.schema = {
            "investment_thesis_tag": "str",  # Grid Reliability, Peak Load Reduction, etc.
            "technology_readiness_level": "int",  # 1-9 scale
            "regulated_asset_potential": "bool",  # Can it be rate-based?
            "ny_service_territory_relevance": "bool",  # NYC/Westchester impact
            "grid_impact_score": "int",  # 1-10 scale
            "clcpa_compliance_value": "str",  # How it helps meet CLCPA mandates
            "capital_investment_required": "str",  # Low/Medium/High
            "implementation_timeline": "str",  # Short/Medium/Long term
            "risk_assessment": "str",  # Low/Medium/High
            "strategic_priority": "str"  # High/Medium/Low based on Con Edison's strategic needs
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
                # Recalculate after waiting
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
            
            # Make API request
            response = self.model.generate_content(prompt)
            
            if response.text:
                return response.text
            else:
                logger.error("Empty response from Google AI API")
                return None
                
        except Exception as e:
            error_str = str(e)
            
            # Handle rate limit errors
            if "429" in error_str or "quota" in error_str.lower():
                if retry_count < self.max_retries:
                    # Exponential backoff with jitter
                    delay = self.base_delay * (2 ** retry_count) + random.uniform(0, 10)
                    logger.warning(f"Rate limit hit. Retrying in {delay:.1f} seconds... (attempt {retry_count + 1}/{self.max_retries})")
                    time.sleep(delay)
                    return self._make_api_request(prompt, retry_count + 1)
                else:
                    logger.error(f"Max retries exceeded for rate limit")
                    return None
            else:
                logger.error(f"API request failed: {e}")
                return None
    
    def analyze_article(self, article_data: Dict) -> Dict:
        """
        Analyze a single article using AI to extract utility strategic investment insights.
        
        Args:
            article_data: Dictionary containing article information
            
        Returns:
            Dictionary with structured utility investment analysis
        """
        try:
            # Prepare content for analysis
            content = f"""
Title: {article_data.get('title', 'N/A')}
Content: {article_data.get('content', 'N/A')[:1000]}  # Limit content length
Source: {article_data.get('source', 'N/A')}
Date: {article_data.get('date', 'N/A')}
            """
            
            # Strategic investment analysis prompt
            prompt = f"""
Act as a strategic investment analyst for Con Edison, New York's largest utility company. 
Analyze the following document and evaluate it as a potential investment opportunity based on:

1. Ability to enhance grid reliability and resilience
2. Potential to meet New York CLCPA (Climate Leadership and Community Protection Act) mandates
3. Suitability as a rate-based asset for regulated utility investment
4. Relevance to Con Edison's NYC and Westchester County service territory

Extract the following information and return as JSON:

{{
    "investment_thesis_tag": "Primary reason Con Edison should care (e.g., 'Grid Reliability', 'Peak Load Reduction', 'Transmission Decongestion', 'Electrification of Heat/Transport', 'Storm Hardening', 'Regulatory Compliance (CLCPA)', 'Demand Response', 'Energy Storage', 'Smart Grid Technology')",
    "technology_readiness_level": "Score 1-9 (1-3=concept, 4-6=prototype, 7-9=commercial)",
    "regulated_asset_potential": "true/false - can this become a rate-based asset?",
    "ny_service_territory_relevance": "true/false - does this impact NYC/Westchester?",
    "grid_impact_score": "Score 1-10 for potential grid improvement",
    "clcpa_compliance_value": "How this helps meet CLCPA mandates (specific benefits)",
    "capital_investment_required": "Low/Medium/High",
    "implementation_timeline": "Short/Medium/Long term",
    "risk_assessment": "Low/Medium/High",
    "strategic_priority": "High/Medium/Low based on Con Edison's strategic needs"
}}

Document to analyze:
{content}

IMPORTANT: Return ONLY the JSON object. Do not include any markdown formatting, code blocks, or additional text. The response should start with {{ and end with }}.
            """
            
            # Make API request with retry logic
            response_text = self._make_api_request(prompt)
            
            if response_text:
                # Parse JSON response
                try:
                    # Clean up response text - remove markdown formatting if present
                    response_text = response_text.strip()
                    
                    # Remove markdown code blocks if present
                    if response_text.startswith('```json'):
                        response_text = response_text[7:]
                    elif response_text.startswith('```'):
                        response_text = response_text[3:]
                    if response_text.endswith('```'):
                        response_text = response_text[:-3]
                    
                    # Find JSON object boundaries
                    start_idx = response_text.find('{')
                    end_idx = response_text.rfind('}') + 1
                    
                    if start_idx != -1 and end_idx > start_idx:
                        json_str = response_text[start_idx:end_idx]
                        analysis = json.loads(json_str)
                        logger.info(f"Successfully analyzed article: {article_data.get('title', 'Unknown')}")
                        return analysis
                    else:
                        raise ValueError("No JSON object found in response")
                        
                except (json.JSONDecodeError, ValueError) as e:
                    logger.error(f"Failed to parse JSON response: {e}")
                    logger.error(f"Response text: {response_text}")
                    return self._get_default_analysis()
            else:
                logger.warning("No response from API, using default analysis")
                return self._get_default_analysis()
                
        except Exception as e:
            logger.error(f"Error analyzing article: {e}")
            return self._get_default_analysis()
    
    def _get_default_analysis(self) -> Dict:
        """Return default analysis when AI processing fails."""
        return {
            "investment_thesis_tag": "General Grid Technology",
            "technology_readiness_level": 5,
            "regulated_asset_potential": False,
            "ny_service_territory_relevance": False,
            "grid_impact_score": 5,
            "clcpa_compliance_value": "Limited CLCPA compliance value identified",
            "capital_investment_required": "Medium",
            "implementation_timeline": "Medium term",
            "risk_assessment": "Medium",
            "strategic_priority": "Medium"
        }
    
    def process_raw_data(self) -> None:
        """
        Process all raw scraped data and generate strategic investment analysis.
        """
        try:
            # Load raw data
            raw_data_file = os.path.join(self.data_dir, "raw_data.json")
            if not os.path.exists(raw_data_file):
                logger.error("Raw data file not found. Run scraper.py first.")
                return
            
            with open(raw_data_file, 'r') as f:
                raw_data = json.load(f)
            
            logger.info(f"Processing {len(raw_data)} articles for strategic investment analysis...")
            
            # Analyze each article
            analyzed_data = []
            for i, article in enumerate(raw_data):
                logger.info(f"Analyzing article {i+1}/{len(raw_data)}: {article.get('title', 'Unknown')[:50]}...")
                
                analysis = self.analyze_article(article)
                analyzed_data.append(analysis)
                
                # Rate limiting - pause between requests
                if i < len(raw_data) - 1:
                    time.sleep(1)
            
            # Save analyzed data
            output_file = os.path.join(self.data_dir, "analyzed_data.csv")
            df = pd.DataFrame(analyzed_data)
            df.to_csv(output_file, index=False)
            
            # Save detailed analysis as JSON
            strategic_analysis_file = os.path.join(self.data_dir, "strategic_analysis.json")
            with open(strategic_analysis_file, 'w') as f:
                json.dump(analyzed_data, f, indent=2)
            
            logger.info(f"Strategic investment analysis complete. Results saved to:")
            logger.info(f"  - {output_file}")
            logger.info(f"  - {strategic_analysis_file}")
            
            # Generate summary statistics
            self._generate_summary_stats(analyzed_data)
            
        except Exception as e:
            logger.error(f"Error processing data: {e}")
    
    def _generate_summary_stats(self, analyzed_data: List[Dict]) -> None:
        """Generate summary statistics for strategic investment analysis."""
        try:
            df = pd.DataFrame(analyzed_data)
            
            # Investment thesis distribution
            thesis_counts = df['investment_thesis_tag'].value_counts()
            
            # TRL distribution
            trl_counts = df['technology_readiness_level'].value_counts().sort_index()
            
            # Regulated asset potential
            regulated_potential = df['regulated_asset_potential'].value_counts()
            
            # NY territory relevance
            ny_relevance = df['ny_service_territory_relevance'].value_counts()
            
            # Strategic priority distribution
            priority_counts = df['strategic_priority'].value_counts()
            
            # Save summary
            summary = {
                'total_opportunities': len(analyzed_data),
                'investment_thesis_distribution': thesis_counts.to_dict(),
                'technology_readiness_distribution': trl_counts.to_dict(),
                'regulated_asset_potential': regulated_potential.to_dict(),
                'ny_territory_relevance': ny_relevance.to_dict(),
                'strategic_priority_distribution': priority_counts.to_dict(),
                'high_priority_opportunities': len(df[df['strategic_priority'] == 'High']),
                'regulated_asset_opportunities': len(df[df['regulated_asset_potential'] == True]),
                'high_trl_opportunities': len(df[df['technology_readiness_level'] >= 7])
            }
            
            summary_file = os.path.join(self.data_dir, "strategic_summary.json")
            with open(summary_file, 'w') as f:
                json.dump(summary, f, indent=2)
            
            logger.info("Strategic investment summary generated:")
            logger.info(f"  - Total opportunities analyzed: {summary['total_opportunities']}")
            logger.info(f"  - High priority opportunities: {summary['high_priority_opportunities']}")
            logger.info(f"  - Regulated asset opportunities: {summary['regulated_asset_opportunities']}")
            logger.info(f"  - High TRL opportunities (7+): {summary['high_trl_opportunities']}")
            
        except Exception as e:
            logger.error(f"Error generating summary stats: {e}")

def main():
    """Main execution function."""
    try:
        analyzer = ConEdisonStrategicAnalyzer()
        analyzer.process_raw_data()
        logger.info("Strategic investment analysis completed successfully!")
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}")

if __name__ == "__main__":
    main() 