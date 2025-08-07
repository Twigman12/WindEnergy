#!/usr/bin/env python3
"""
Test analyzer with small batch to avoid rate limits
"""

import os
import json
import pandas as pd
import google.generativeai as genai
from typing import Dict, List, Optional
from dotenv import load_dotenv
import logging
import time

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_analyzer.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TestAnalyzer:
    """Test analyzer with Google AI."""
    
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
    
    def analyze_article(self, article_data: Dict) -> Dict:
        """Analyze a single article using AI."""
        try:
            # Prepare content for analysis
            content = f"""
Title: {article_data.get('title', 'N/A')}
Content: {article_data.get('content', 'N/A')[:500]}  # Limit content length
Source: {article_data.get('source', 'N/A')}
Date: {article_data.get('date', 'N/A')}
            """
            
            # Strategic investment analysis prompt
            prompt = f"""
Act as a strategic investment analyst for Con Edison, New York's largest utility company. 
Analyze the following document and evaluate it as a potential investment opportunity.

Extract the following information and return as JSON:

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

Document to analyze:
{content}

IMPORTANT: Return ONLY the JSON object. Do not include any markdown formatting, code blocks, or additional text. The response should start with {{ and end with }}.
            """
            
            # Call Google AI API
            response = self.model.generate_content(prompt)
            
            if response.text:
                # Parse JSON response
                try:
                    # Clean up response text - remove markdown formatting if present
                    response_text = response.text.strip()
                    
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
                    logger.error(f"Response text: {response.text}")
                    return self._get_default_analysis()
            else:
                logger.error("Empty response from Google AI API")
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
    
    def test_small_batch(self):
        """Test with a small batch of articles."""
        try:
            # Load raw data
            raw_data_file = os.path.join(self.data_dir, "raw_data.csv")
            if not os.path.exists(raw_data_file):
                logger.error(f"Raw data file not found: {raw_data_file}")
                return
            
            raw_data = pd.read_csv(raw_data_file)
            logger.info(f"Loaded {len(raw_data)} articles from raw data")
            
            # Process only first 3 articles
            test_articles = raw_data.head(3).to_dict('records')
            logger.info(f"Testing with {len(test_articles)} articles")
            
            analyzed_data = []
            for i, article in enumerate(test_articles):
                logger.info(f"Analyzing article {i+1}/{len(test_articles)}: {article.get('title', 'Unknown')[:50]}...")
                
                analysis = self.analyze_article(article)
                analysis.update({
                    'title': article.get('title', 'N/A'),
                    'source': article.get('source', 'N/A'),
                    'date': article.get('date', 'N/A'),
                    'url': article.get('url', 'N/A'),
                    'analysis_timestamp': pd.Timestamp.now().isoformat()
                })
                
                analyzed_data.append(analysis)
                
                # Rate limiting - pause between requests
                if i < len(test_articles) - 1:
                    time.sleep(2)
            
            # Save test results
            test_results_file = os.path.join(self.data_dir, "test_analyzed_data.csv")
            test_df = pd.DataFrame(analyzed_data)
            test_df.to_csv(test_results_file, index=False)
            logger.info(f"Test analysis complete. Results saved to: {test_results_file}")
            
            # Print summary
            print(f"\n✅ Test Analysis Complete!")
            print(f"📊 Processed {len(analyzed_data)} articles")
            print(f"💾 Results saved to: {test_results_file}")
            
        except Exception as e:
            logger.error(f"Error in test batch processing: {e}")

def main():
    """Main function to run the test analyzer."""
    try:
        analyzer = TestAnalyzer()
        analyzer.test_small_batch()
    except Exception as e:
        logger.error(f"Error initializing analyzer: {e}")

if __name__ == "__main__":
    main() 