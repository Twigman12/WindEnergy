#!/usr/bin/env python3
"""
Con Edison Strategic Investment Intelligence Platform - Conservative AI Analyzer

This version is optimized for free tier rate limits with very conservative processing.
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
        logging.FileHandler('analyzer_conservative.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ConservativeAnalyzer:
    """
    Conservative AI analyzer optimized for free tier rate limits.
    Processes articles very slowly to stay within limits.
    """
    
    def __init__(self):
        """Initialize the analyzer with very conservative rate limiting."""
        api_key = os.getenv('GOOGLE_AI_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_AI_API_KEY environment variable is required")
        
        # Configure Google AI
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        
        self.data_dir = "data"
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Very conservative rate limiting for free tier
        self.requests_per_minute = 2  # Very conservative
        self.request_times = []
        self.max_retries = 2
        self.base_delay = 120  # 2 minutes base delay
        self.min_delay_between_requests = 30  # 30 seconds minimum between requests
        
        # Utility strategic investment schema
        self.schema = {
            "investment_thesis_tag": "str",
            "technology_readiness_level": "int",
            "regulated_asset_potential": "bool",
            "ny_service_territory_relevance": "bool",
            "grid_impact_score": "int",
            "clcpa_compliance_value": "str",
            "capital_investment_required": "str",
            "implementation_timeline": "str",
            "risk_assessment": "str",
            "strategic_priority": "str"
        }
    
    def _rate_limit_check(self):
        """Very conservative rate limiting."""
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
        """Make API request with very conservative retry logic."""
        try:
            # Rate limit check
            self._rate_limit_check()
            
            # Always wait minimum delay between requests
            time.sleep(self.min_delay_between_requests)
            
            # Add jitter
            jitter = random.uniform(0, 5)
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
                    # Very long exponential backoff
                    delay = self.base_delay * (3 ** retry_count) + random.uniform(0, 30)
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
        """Analyze a single article using AI."""
        try:
            # Prepare content for analysis (shorter for faster processing)
            content = f"""
Title: {article_data.get('title', 'N/A')}
Content: {article_data.get('content', 'N/A')[:500]}  # Very short content
Source: {article_data.get('source', 'N/A')}
Date: {article_data.get('date', 'N/A')}
            """
            
            # Simplified prompt for faster processing
            prompt = f"""
Analyze this document for Con Edison investment potential. Return JSON:

{{
    "investment_thesis_tag": "Primary reason Con Edison should care",
    "technology_readiness_level": 5,
    "regulated_asset_potential": false,
    "ny_service_territory_relevance": false,
    "grid_impact_score": 5,
    "clcpa_compliance_value": "Limited CLCPA compliance value",
    "capital_investment_required": "Medium",
    "implementation_timeline": "Medium term",
    "risk_assessment": "Medium",
    "strategic_priority": "Medium"
}}

Document: {content}

Return ONLY the JSON object.
            """
            
            # Make API request with retry logic
            response_text = self._make_api_request(prompt)
            
            if response_text:
                # Parse JSON response
                try:
                    # Clean up response text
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
    
    def process_raw_data_conservative(self) -> None:
        """Process raw data with very conservative rate limiting."""
        try:
            # Load raw data
            raw_data_file = os.path.join(self.data_dir, "raw_data.csv")
            if not os.path.exists(raw_data_file):
                logger.error(f"Raw data file not found: {raw_data_file}")
                return
            
            raw_data = pd.read_csv(raw_data_file)
            logger.info(f"Loaded {len(raw_data)} articles from raw data")
            
            # Process only first 5 articles for testing
            articles_to_process = raw_data.head(5).to_dict('records')
            logger.info(f"Processing {len(articles_to_process)} articles with conservative rate limiting")
            
            analyzed_data = []
            for i, article in enumerate(articles_to_process):
                logger.info(f"Analyzing article {i+1}/{len(articles_to_process)}: {article.get('title', 'Unknown')[:50]}...")
                
                analysis = self.analyze_article(article)
                analysis.update({
                    'title': article.get('title', 'N/A'),
                    'source': article.get('source', 'N/A'),
                    'date': article.get('date', 'N/A'),
                    'url': article.get('url', 'N/A'),
                    'analysis_timestamp': pd.Timestamp.now().isoformat()
                })
                
                analyzed_data.append(analysis)
                
                # Very long pause between articles
                if i < len(articles_to_process) - 1:
                    logger.info("Waiting 2 minutes between articles...")
                    time.sleep(120)  # 2 minutes
            
            # Save results
            analyzed_file = os.path.join(self.data_dir, "conservative_analyzed_data.csv")
            analyzed_df = pd.DataFrame(analyzed_data)
            analyzed_df.to_csv(analyzed_file, index=False)
            logger.info(f"Conservative analysis complete. Results saved to: {analyzed_file}")
            
            # Generate summary stats
            self._generate_summary_stats(analyzed_data)
            
        except Exception as e:
            logger.error(f"Error in conservative data processing: {e}")
    
    def _generate_summary_stats(self, analyzed_data: List[Dict]) -> None:
        """Generate summary statistics for analyzed data."""
        try:
            df = pd.DataFrame(analyzed_data)
            
            # Summary statistics
            logger.info(f"Analysis Summary:")
            logger.info(f"- Total articles processed: {len(analyzed_data)}")
            logger.info(f"- Average grid impact score: {df['grid_impact_score'].mean():.2f}")
            logger.info(f"- Articles with regulated asset potential: {df['regulated_asset_potential'].sum()}")
            logger.info(f"- Articles relevant to NY service territory: {df['ny_service_territory_relevance'].sum()}")
            
            # Top investment thesis tags
            thesis_counts = df['investment_thesis_tag'].value_counts()
            logger.info(f"- Top investment thesis: {thesis_counts.index[0] if len(thesis_counts) > 0 else 'N/A'}")
            
        except Exception as e:
            logger.error(f"Error generating summary stats: {e}")

def main():
    """Main function to run the conservative analyzer."""
    try:
        analyzer = ConservativeAnalyzer()
        analyzer.process_raw_data_conservative()
    except Exception as e:
        logger.error(f"Error initializing conservative analyzer: {e}")

if __name__ == "__main__":
    main() 