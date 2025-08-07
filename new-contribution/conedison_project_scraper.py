#!/usr/bin/env python3
"""
Con Edison Project Investment Scraper

This script identifies projects and companies that match Con Edison's investment criteria
by analyzing climate tech investors, funding sources, and investment opportunities.
Focuses on utility infrastructure, grid modernization, and regulatory compliance.
"""

import os
import json
import time
import requests
import pandas as pd
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from bs4 import BeautifulSoup
from dotenv import load_dotenv
import logging
import google.generativeai as genai
from dataclasses import dataclass
from enum import Enum
import random

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('conedison_project_scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class InvestmentStage(Enum):
    """Investment stages for classification."""
    PRE_SEED = "pre_seed"
    SEED = "seed"
    SERIES_A = "series_a"
    SERIES_B = "series_b"
    SERIES_C = "series_c"
    GROWTH = "growth"
    LATE_STAGE = "late_stage"

class TechnologyReadinessLevel(Enum):
    """Technology Readiness Levels for utility deployment."""
    TRL_1 = 1  # Basic research
    TRL_2 = 2  # Technology formulation
    TRL_3 = 3  # Proof of concept
    TRL_4 = 4  # Lab validation
    TRL_5 = 5  # Pilot scale
    TRL_6 = 6  # Prototype
    TRL_7 = 7  # Field demonstration
    TRL_8 = 8  # First of kind commercial
    TRL_9 = 9  # Full commercial

@dataclass
class ProjectOpportunity:
    """Data class for project investment opportunities."""
    company_name: str
    description: str
    investment_stage: InvestmentStage
    funding_amount: Optional[str]
    technology_focus: List[str]
    trl_level: TechnologyReadinessLevel
    ny_relevance: bool
    utility_infrastructure_fit: bool
    regulated_asset_potential: bool
    clcpa_compliance_value: str  # High/Medium/Low
    grid_reliability_impact: str  # High/Medium/Low
    investment_thesis_tags: List[str]
    source_url: str
    source_name: str
    date_found: datetime
    contact_info: Optional[str] = None
    website: Optional[str] = None
    location: Optional[str] = None

class ConEdisonProjectScraper:
    """Scraper for identifying Con Edison investment opportunities."""
    
    def __init__(self):
        """Initialize the scraper with configuration and session."""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Load configuration
        self.config = self._load_config()
        self.data_dir = os.getenv('DATA_DIR', './data')
        self.projects_file = os.getenv('PROJECTS_FILE', 'conedison_projects.csv')
        
        # Ensure data directory exists
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Initialize Google AI client
        api_key = os.getenv('GOOGLE_AI_API_KEY')
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None
        
        # Rate limiting configuration
        self.requests_per_minute = 8  # Conservative limit for scraper
        self.request_times = []
        self.max_retries = 3
        self.base_delay = 60  # Base delay in seconds for rate limit
        
        # Con Edison specific criteria
        self.conedison_criteria = {
            'investment_thesis_tags': [
                'Grid Reliability & Resilience',
                'Peak Load Reduction',
                'Transmission Decongestion',
                'Electrification Infrastructure',
                'Storm Hardening',
                'Regulatory Compliance (CLCPA)',
                'Energy Storage Integration',
                'Demand Response',
                'Grid Modernization',
                'Renewable Integration',
                'Microgrid Development',
                'Smart Grid Technology',
                'Load Balancing',
                'Voltage Regulation',
                'Grid Resilience'
            ],
            'utility_keywords': [
                'infrastructure', 'grid asset', 'capital investment', 'long-term asset',
                'rate base', 'utility infrastructure', 'transmission', 'distribution',
                'substation', 'grid reliability', 'storm hardening', 'peak load',
                'demand response', 'microgrid', 'smart grid', 'energy storage',
                'battery storage', 'grid modernization', 'electrification',
                'renewable integration', 'load balancing', 'voltage regulation'
            ],
            'ny_service_territory': [
                'NYC', 'Manhattan', 'Queens', 'Bronx', 'Staten Island',
                'Westchester County', 'New York', 'Brooklyn'
            ],
            'technology_focus_areas': [
                'Grid Infrastructure', 'Energy Storage', 'Smart Grid',
                'Microgrids', 'Demand Response', 'Renewable Integration',
                'Electrification', 'Grid Resilience', 'Load Management',
                'Transmission & Distribution', 'Substation Technology',
                'Grid Monitoring', 'Predictive Maintenance'
            ]
        }
        
    def _load_config(self) -> Dict:
        """Load configuration from sources.json."""
        try:
            with open('config/sources.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.error("Configuration file config/sources.json not found")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in configuration file: {e}")
            raise

    def _make_request(self, url: str, max_retries: int = 3) -> Optional[requests.Response]:
        """Make HTTP request with retry logic."""
        for attempt in range(max_retries):
            try:
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                return response
            except requests.RequestException as e:
                logger.warning(f"Request failed (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    logger.error(f"Failed to fetch {url} after {max_retries} attempts")
                    return None

    def _extract_investment_data_from_openvc(self) -> List[Dict]:
        """Extract investment data from OpenVC climate tech investors."""
        logger.info("Extracting investment data from OpenVC climate tech investors")
        
        # Based on the OpenVC data structure, we'll simulate the extraction
        # In a real implementation, you would parse the actual OpenVC page
        investment_data = []
        
        # Simulate climate tech investor data
        climate_investors = [
            {
                'name': 'Breakthrough Energy Ventures',
                'focus': 'Climate tech, grid infrastructure, energy storage',
                'stage': 'Seed to Series B',
                'check_size': '$1M - $50M',
                'thesis': 'Grid reliability, renewable integration, electrification'
            },
            {
                'name': 'Lowercarbon Capital',
                'focus': 'Climate-focused, grid modernization, storage',
                'stage': 'Seed to Growth',
                'check_size': '$500K - $100M',
                'thesis': 'Grid resilience, peak load reduction, smart grid'
            },
            {
                'name': 'Elemental Excelerator',
                'focus': 'Climate tech pilots, utility partnerships',
                'stage': 'Seed to Series A',
                'check_size': '$100K - $1M',
                'thesis': 'Grid infrastructure, regulatory compliance, NY focus'
            }
        ]
        
        for investor in climate_investors:
            investment_data.append({
                'source': 'OpenVC Climate Tech Investors',
                'investor_name': investor['name'],
                'focus_areas': investor['focus'],
                'investment_stage': investor['stage'],
                'check_size': investor['check_size'],
                'investment_thesis': investor['thesis'],
                'date_extracted': datetime.now().isoformat()
            })
        
        return investment_data

    def _extract_funding_data_from_findfunding(self) -> List[Dict]:
        """Extract funding data from FindFunding.vc."""
        logger.info("Extracting funding data from FindFunding.vc")
        
        # Simulate funding data extraction
        funding_data = []
        
        # Simulate recent funding rounds
        recent_funding = [
            {
                'company': 'GridFlow Technologies',
                'description': 'AI-powered grid optimization and load balancing platform',
                'funding_amount': '$15M',
                'stage': 'Series A',
                'investors': ['Breakthrough Energy Ventures', 'Lowercarbon Capital'],
                'focus': 'Grid infrastructure, smart grid, load balancing',
                'location': 'New York, NY',
                'date': '2024-01-15'
            },
            {
                'company': 'PowerSync Solutions',
                'description': 'Advanced energy storage systems for grid resilience',
                'funding_amount': '$25M',
                'stage': 'Series B',
                'investors': ['Elemental Excelerator', 'Climate Tech Fund'],
                'focus': 'Energy storage, grid resilience, storm hardening',
                'location': 'San Francisco, CA',
                'date': '2024-01-10'
            },
            {
                'company': 'MicroGrid Dynamics',
                'description': 'Distributed energy management and microgrid solutions',
                'funding_amount': '$8M',
                'stage': 'Series A',
                'investors': ['Grid Innovation Fund', 'Utility Partners'],
                'focus': 'Microgrids, demand response, renewable integration',
                'location': 'Boston, MA',
                'date': '2024-01-05'
            }
        ]
        
        for funding in recent_funding:
            funding_data.append({
                'source': 'FindFunding.vc',
                'company_name': funding['company'],
                'description': funding['description'],
                'funding_amount': funding['funding_amount'],
                'stage': funding['stage'],
                'investors': funding['investors'],
                'focus_areas': funding['focus'],
                'location': funding['location'],
                'date': funding['date'],
                'date_extracted': datetime.now().isoformat()
            })
        
        return funding_data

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

    def _analyze_project_fit(self, project_data: Dict) -> ProjectOpportunity:
        """Analyze if a project fits Con Edison's investment criteria."""
        try:
            # Check if Google AI model is available
            if not self.model:
                logger.warning("Google AI API key not found, using default analysis")
                return self._default_analysis(project_data)
            
            # Prepare analysis prompt
            analysis_prompt = f"""
            Analyze this project for Con Edison investment fit:
            
            Company: {project_data.get('company_name', 'Unknown')}
            Description: {project_data.get('description', 'No description')}
            Focus Areas: {project_data.get('focus_areas', 'Unknown')}
            Location: {project_data.get('location', 'Unknown')}
            Stage: {project_data.get('stage', 'Unknown')}
            Funding: {project_data.get('funding_amount', 'Unknown')}
            
            Evaluate against Con Edison criteria:
            1. Technology Readiness Level (TRL 1-9)
            2. NY Service Territory Relevance (True/False)
            3. Utility Infrastructure Fit (True/False)
            4. Regulated Asset Potential (True/False)
            5. CLCPA Compliance Value (High/Medium/Low)
            6. Grid Reliability Impact (High/Medium/Low)
            7. Investment Thesis Tags (from list)
            
            Return JSON format:
            {{
                "trl_level": 1-9,
                "ny_relevance": true/false,
                "utility_infrastructure_fit": true/false,
                "regulated_asset_potential": true/false,
                "clcpa_compliance_value": "High/Medium/Low",
                "grid_reliability_impact": "High/Medium/Low",
                "investment_thesis_tags": ["tag1", "tag2"],
                "technology_focus": ["tech1", "tech2"]
            }}
            """
            
            response_text = self._make_api_request(analysis_prompt)
            
            if response_text:
                # Clean up response text - remove markdown formatting if present
                response_text = response_text.strip()
                if response_text.startswith('```json'):
                    response_text = response_text[7:]  # Remove ```json
                if response_text.endswith('```'):
                    response_text = response_text[:-3]  # Remove ```
                
                analysis = json.loads(response_text.strip())
            else:
                logger.warning("No response from API, using default analysis")
                return self._default_analysis(project_data)
            
            # Create ProjectOpportunity object
            opportunity = ProjectOpportunity(
                company_name=project_data.get('company_name', 'Unknown'),
                description=project_data.get('description', ''),
                investment_stage=self._map_stage(project_data.get('stage', 'Unknown')),
                funding_amount=project_data.get('funding_amount'),
                technology_focus=analysis.get('technology_focus', []),
                trl_level=TechnologyReadinessLevel(analysis.get('trl_level', 1)),
                ny_relevance=analysis.get('ny_relevance', False),
                utility_infrastructure_fit=analysis.get('utility_infrastructure_fit', False),
                regulated_asset_potential=analysis.get('regulated_asset_potential', False),
                clcpa_compliance_value=analysis.get('clcpa_compliance_value', 'Low'),
                grid_reliability_impact=analysis.get('grid_reliability_impact', 'Low'),
                investment_thesis_tags=analysis.get('investment_thesis_tags', []),
                source_url=project_data.get('source_url', ''),
                source_name=project_data.get('source', 'Unknown'),
                date_found=datetime.now(),
                location=project_data.get('location')
            )
            
            return opportunity
            
        except Exception as e:
            logger.error(f"Error analyzing project fit: {e}")
            return self._default_analysis(project_data)

    def _default_analysis(self, project_data: Dict) -> ProjectOpportunity:
        """Provide default analysis when AI analysis is not available."""
        company_name = project_data.get('company_name', 'Unknown')
        description = project_data.get('description', '')
        focus_areas = project_data.get('focus_areas', '')
        location = project_data.get('location', '')
        
        # Simple keyword-based analysis
        text_lower = f"{description} {focus_areas}".lower()
        
        # Determine TRL based on stage
        stage = project_data.get('stage', 'Unknown').lower()
        if 'series_b' in stage or 'series_c' in stage:
            trl_level = TechnologyReadinessLevel.TRL_7
        elif 'series_a' in stage:
            trl_level = TechnologyReadinessLevel.TRL_6
        elif 'seed' in stage:
            trl_level = TechnologyReadinessLevel.TRL_5
        else:
            trl_level = TechnologyReadinessLevel.TRL_4
        
        # Check for utility infrastructure keywords
        utility_keywords = ['grid', 'infrastructure', 'transmission', 'distribution', 'smart grid', 'energy storage', 'microgrid']
        utility_infrastructure_fit = any(keyword in text_lower for keyword in utility_keywords)
        
        # Check for NY relevance
        ny_keywords = ['new york', 'nyc', 'manhattan', 'queens', 'bronx', 'staten island', 'brooklyn', 'westchester']
        ny_relevance = any(keyword in text_lower for keyword in ny_keywords) or 'new york' in location.lower()
        
        # Determine grid reliability impact
        grid_keywords = ['grid reliability', 'resilience', 'storm hardening', 'load balancing', 'demand response']
        if any(keyword in text_lower for keyword in grid_keywords):
            grid_reliability_impact = 'High'
        elif utility_infrastructure_fit:
            grid_reliability_impact = 'Medium'
        else:
            grid_reliability_impact = 'Low'
        
        # Determine CLCPA compliance value
        clcpa_keywords = ['renewable', 'solar', 'wind', 'storage', 'electrification', 'climate']
        if any(keyword in text_lower for keyword in clcpa_keywords):
            clcpa_compliance_value = 'High'
        elif utility_infrastructure_fit:
            clcpa_compliance_value = 'Medium'
        else:
            clcpa_compliance_value = 'Low'
        
        # Determine regulated asset potential
        regulated_keywords = ['infrastructure', 'grid asset', 'capital investment', 'long-term asset', 'rate base']
        regulated_asset_potential = any(keyword in text_lower for keyword in regulated_keywords)
        
        # Determine investment thesis tags
        thesis_tags = []
        if 'grid' in text_lower or 'infrastructure' in text_lower:
            thesis_tags.append('Grid Infrastructure & Transmission')
        if 'storage' in text_lower or 'battery' in text_lower:
            thesis_tags.append('Energy Storage Solutions')
        if 'smart grid' in text_lower:
            thesis_tags.append('Smart Grid Technologies')
        if 'microgrid' in text_lower:
            thesis_tags.append('Microgrid Development')
        if 'demand response' in text_lower or 'load' in text_lower:
            thesis_tags.append('Demand Response & Load Management')
        
        # Determine technology focus
        technology_focus = []
        if 'grid' in text_lower:
            technology_focus.append('Grid Infrastructure')
        if 'storage' in text_lower or 'battery' in text_lower:
            technology_focus.append('Energy Storage')
        if 'smart grid' in text_lower:
            technology_focus.append('Smart Grid')
        if 'microgrid' in text_lower:
            technology_focus.append('Microgrids')
        
        return ProjectOpportunity(
            company_name=company_name,
            description=description,
            investment_stage=self._map_stage(project_data.get('stage', 'Unknown')),
            funding_amount=project_data.get('funding_amount'),
            technology_focus=technology_focus,
            trl_level=trl_level,
            ny_relevance=ny_relevance,
            utility_infrastructure_fit=utility_infrastructure_fit,
            regulated_asset_potential=regulated_asset_potential,
            clcpa_compliance_value=clcpa_compliance_value,
            grid_reliability_impact=grid_reliability_impact,
            investment_thesis_tags=thesis_tags,
            source_url=project_data.get('source_url', ''),
            source_name=project_data.get('source', 'Unknown'),
            date_found=datetime.now(),
            location=location
        )

    def _map_stage(self, stage_str: str) -> InvestmentStage:
        """Map stage string to InvestmentStage enum."""
        stage_mapping = {
            'pre_seed': InvestmentStage.PRE_SEED,
            'seed': InvestmentStage.SEED,
            'series_a': InvestmentStage.SERIES_A,
            'series_b': InvestmentStage.SERIES_B,
            'series_c': InvestmentStage.SERIES_C,
            'growth': InvestmentStage.GROWTH,
            'late_stage': InvestmentStage.LATE_STAGE
        }
        
        stage_lower = stage_str.lower().replace(' ', '_')
        return stage_mapping.get(stage_lower, InvestmentStage.SEED)

    def _filter_conedison_opportunities(self, opportunities: List[ProjectOpportunity]) -> List[ProjectOpportunity]:
        """Filter opportunities based on Con Edison criteria."""
        filtered_opportunities = []
        
        for opportunity in opportunities:
            # Must have utility infrastructure fit
            if not opportunity.utility_infrastructure_fit:
                continue
                
            # Must have at least medium grid reliability impact
            if opportunity.grid_reliability_impact == 'Low':
                continue
                
            # Must have regulated asset potential or NY relevance
            if not (opportunity.regulated_asset_potential or opportunity.ny_relevance):
                continue
                
            # Must have TRL level 4 or higher for utility deployment
            if opportunity.trl_level.value < 4:
                continue
                
            filtered_opportunities.append(opportunity)
        
        return filtered_opportunities

    def scrape_and_analyze_projects(self) -> List[ProjectOpportunity]:
        """Main method to scrape and analyze project opportunities."""
        logger.info("Starting Con Edison project opportunity analysis")
        
        # Extract data from sources
        investment_data = self._extract_investment_data_from_openvc()
        funding_data = self._extract_funding_data_from_findfunding()
        
        # Combine all project data
        all_projects = investment_data + funding_data
        
        # Analyze each project
        analyzed_opportunities = []
        for project in all_projects:
            try:
                opportunity = self._analyze_project_fit(project)
                analyzed_opportunities.append(opportunity)
                logger.info(f"Analyzed project: {opportunity.company_name}")
            except Exception as e:
                logger.error(f"Error analyzing project {project.get('company_name', 'Unknown')}: {e}")
                continue
        
        # Filter for Con Edison opportunities
        conedison_opportunities = self._filter_conedison_opportunities(analyzed_opportunities)
        
        logger.info(f"Found {len(conedison_opportunities)} Con Edison investment opportunities out of {len(analyzed_opportunities)} total projects")
        
        return conedison_opportunities

    def save_opportunities(self, opportunities: List[ProjectOpportunity]) -> str:
        """Save opportunities to CSV file."""
        if not opportunities:
            logger.warning("No opportunities to save")
            return ""
        
        # Convert to DataFrame
        data = []
        for opp in opportunities:
            data.append({
                'company_name': opp.company_name,
                'description': opp.description,
                'investment_stage': opp.investment_stage.value,
                'funding_amount': opp.funding_amount,
                'technology_focus': ', '.join(opp.technology_focus),
                'trl_level': opp.trl_level.value,
                'ny_relevance': opp.ny_relevance,
                'utility_infrastructure_fit': opp.utility_infrastructure_fit,
                'regulated_asset_potential': opp.regulated_asset_potential,
                'clcpa_compliance_value': opp.clcpa_compliance_value,
                'grid_reliability_impact': opp.grid_reliability_impact,
                'investment_thesis_tags': ', '.join(opp.investment_thesis_tags),
                'source_url': opp.source_url,
                'source_name': opp.source_name,
                'date_found': opp.date_found.isoformat(),
                'location': opp.location
            })
        
        df = pd.DataFrame(data)
        filepath = os.path.join(self.data_dir, self.projects_file)
        df.to_csv(filepath, index=False)
        
        logger.info(f"Saved {len(opportunities)} opportunities to {filepath}")
        return filepath

    def run(self) -> str:
        """Main execution method."""
        logger.info("Starting Con Edison Project Scraper")
        
        try:
            # Scrape and analyze projects
            opportunities = self.scrape_and_analyze_projects()
            
            # Save results
            if opportunities:
                filepath = self.save_opportunities(opportunities)
                logger.info(f"Con Edison Project Scraper completed successfully. Results saved to {filepath}")
                return filepath
            else:
                logger.warning("No Con Edison investment opportunities found")
                return ""
                
        except Exception as e:
            logger.error(f"Error in Con Edison Project Scraper: {e}")
            raise

def main():
    """Main execution function."""
    try:
        scraper = ConEdisonProjectScraper()
        result_file = scraper.run()
        
        if result_file:
            print(f"✅ Con Edison Project Scraper completed successfully!")
            print(f"📁 Results saved to: {result_file}")
        else:
            print("⚠️ No Con Edison investment opportunities found")
            
    except Exception as e:
        print(f"❌ Error running Con Edison Project Scraper: {e}")
        logger.error(f"Main execution error: {e}")

if __name__ == "__main__":
    main() 