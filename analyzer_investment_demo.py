#!/usr/bin/env python3
"""
Clean Energy Investment Analyzer - Demo Version

This script analyzes individual clean energy projects using simulated AI analysis
for demonstration purposes without requiring the Google AI API key.
"""

import os
import json
import pandas as pd
from typing import Dict, List, Optional
from dotenv import load_dotenv
import logging
import random

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('analyzer_investment_demo.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class CleanEnergyInvestmentAnalyzerDemo:
    """
    Demo analyzer that evaluates clean energy projects for investment potential.
    Uses simulated analysis for demonstration purposes.
    """
    
    def __init__(self):
        """Initialize the demo analyzer."""
        self.data_dir = "data"
        os.makedirs(self.data_dir, exist_ok=True)
        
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
    
    def analyze_project(self, project_data: Dict) -> Dict:
        """
        Analyze a single clean energy project for investment potential.
        
        Args:
            project_data: Dictionary containing project information
            
        Returns:
            Dict containing detailed investment analysis
        """
        try:
            # Create simulated analysis based on project data
            analysis = self._create_simulated_analysis(project_data)
            return analysis
                
        except Exception as e:
            logger.error(f"Error analyzing project {project_data.get('project_name', 'Unknown')}: {e}")
            return self._get_default_analysis(project_data)
    
    def _create_simulated_analysis(self, project_data: Dict) -> Dict:
        """Create simulated analysis based on project characteristics."""
        
        project_name = project_data.get('project_name', 'Unknown Project')
        company_name = project_data.get('company_name', 'Unknown Company')
        description = project_data.get('description', '')
        funding_stage = project_data.get('funding_stage', 'Unknown')
        funding_amount = project_data.get('funding_amount', 'Unknown')
        location = project_data.get('location', 'Unknown')
        
        # Determine alignment score based on project characteristics
        alignment_score = self._calculate_alignment_score(project_data)
        
        # Generate key technologies based on description
        technologies = self._extract_technologies(description)
        
        # Generate competitor analysis
        competitors = self._generate_competitors(project_name, description)
        
        # Create analysis
        analysis = {
            "project_name": project_name,
            "domain_research_summary": self._generate_domain_summary(description),
            "key_technologies": technologies,
            "alignment_score": alignment_score,
            "investment_thesis_alignment": self._generate_thesis_alignment(project_name, description, alignment_score),
            "project_stage": funding_stage,
            "funding_raised_to_date": funding_amount,
            "funding_round_details": project_data.get('latest_round', 'Details pending'),
            "competitor_analysis": competitors,
            "market_size_and_opportunity": self._generate_market_analysis(description),
            "profitability_potential": self._generate_profitability_analysis(alignment_score),
            "con_edison_strategic_fit": self._generate_strategic_fit(project_name, description, alignment_score),
            "alternatives_and_risks": self._generate_risks_analysis(alignment_score)
        }
        
        return analysis
    
    def _calculate_alignment_score(self, project_data: Dict) -> int:
        """Calculate alignment score based on project characteristics."""
        base_score = 50
        
        # Adjust based on funding stage
        funding_stage = project_data.get('funding_stage', 'Unknown')
        stage_adjustments = {
            'seed': -10,
            'series_a': 0,
            'series_b': 5,
            'series_c': 10,
            'growth': 15,
            'ipo': 20
        }
        base_score += stage_adjustments.get(funding_stage, 0)
        
        # Adjust based on location (NY area gets bonus)
        location = project_data.get('location', '').lower()
        if 'new york' in location or 'ny' in location:
            base_score += 15
        
        # Adjust based on description keywords
        description = project_data.get('description', '').lower()
        if 'smart grid' in description or 'grid' in description:
            base_score += 20
        if 'storage' in description or 'battery' in description:
            base_score += 15
        if 'solar' in description or 'wind' in description:
            base_score += 10
        if 'microgrid' in description:
            base_score += 15
        if 'ev' in description or 'electric vehicle' in description:
            base_score += 10
        
        # Add some randomness for demo purposes
        base_score += random.randint(-5, 5)
        
        return max(0, min(100, base_score))
    
    def _extract_technologies(self, description: str) -> List[str]:
        """Extract key technologies from description."""
        technologies = []
        description_lower = description.lower()
        
        tech_mapping = {
            'solar': 'Solar Panel Technology',
            'wind': 'Wind Turbine Technology',
            'battery': 'Energy Storage Systems',
            'storage': 'Energy Storage Solutions',
            'smart grid': 'Smart Grid Technology',
            'microgrid': 'Microgrid Systems',
            'ev': 'Electric Vehicle Infrastructure',
            'hydrogen': 'Hydrogen Production',
            'carbon capture': 'Carbon Capture Technology',
            'ai': 'Artificial Intelligence',
            'renewable': 'Renewable Energy Integration'
        }
        
        for keyword, tech_name in tech_mapping.items():
            if keyword in description_lower:
                technologies.append(tech_name)
        
        if not technologies:
            technologies = ['Clean Energy Technology']
        
        return technologies[:3]  # Limit to top 3
    
    def _generate_competitors(self, project_name: str, description: str) -> Dict:
        """Generate competitor analysis."""
        description_lower = description.lower()
        
        # Generate competitors based on technology focus
        direct_competitors = []
        indirect_competitors = []
        
        if 'solar' in description_lower:
            direct_competitors = ['SunPower', 'First Solar', 'SolarEdge']
            indirect_competitors = ['Tesla Energy', 'Enphase Energy']
        elif 'wind' in description_lower:
            direct_competitors = ['GE Renewable Energy', 'Vestas', 'Siemens Gamesa']
            indirect_competitors = ['NextEra Energy', 'Ørsted']
        elif 'battery' in description_lower or 'storage' in description_lower:
            direct_competitors = ['Tesla Energy', 'LG Chem', 'Panasonic']
            indirect_competitors = ['Fluence', 'Wärtsilä']
        elif 'smart grid' in description_lower:
            direct_competitors = ['Schneider Electric', 'Siemens', 'ABB']
            indirect_competitors = ['GE Digital', 'Honeywell']
        elif 'ev' in description_lower:
            direct_competitors = ['ChargePoint', 'EVgo', 'Electrify America']
            indirect_competitors = ['Tesla Supercharger', 'Volta']
        else:
            direct_competitors = ['Industry Leader 1', 'Major Competitor 2']
            indirect_competitors = ['Alternative Solution 1', 'Adjacent Market Player']
        
        return {
            "direct_competitors": direct_competitors,
            "indirect_competitors": indirect_competitors,
            "market_differentiation": f"{project_name} differentiates through innovative technology and market positioning in the clean energy sector."
        }
    
    def _generate_domain_summary(self, description: str) -> str:
        """Generate domain research summary."""
        if 'solar' in description.lower():
            return "Solar energy technology company focusing on residential and commercial installations with integrated storage solutions."
        elif 'wind' in description.lower():
            return "Wind energy company specializing in urban and small-scale wind turbine solutions for distributed generation."
        elif 'battery' in description.lower() or 'storage' in description.lower():
            return "Energy storage company developing advanced battery solutions for grid-scale and residential applications."
        elif 'smart grid' in description.lower():
            return "Smart grid technology company providing AI-powered energy management and distribution optimization."
        elif 'ev' in description.lower():
            return "Electric vehicle charging infrastructure company building comprehensive charging networks and payment systems."
        else:
            return "Clean energy technology company focused on renewable energy integration and sustainability solutions."
    
    def _generate_thesis_alignment(self, project_name: str, description: str, score: int) -> str:
        """Generate investment thesis alignment explanation."""
        if score >= 80:
            return f"{project_name} demonstrates strong alignment with Con Edison's clean energy investment strategy, offering high potential for strategic partnership and market impact."
        elif score >= 50:
            return f"{project_name} shows moderate alignment with Con Edison's goals, requiring further evaluation of market opportunity and competitive positioning."
        else:
            return f"{project_name} has limited strategic alignment with Con Edison's current investment focus, though may warrant monitoring for future opportunities."
    
    def _generate_market_analysis(self, description: str) -> str:
        """Generate market size and opportunity analysis."""
        return "The clean energy market is experiencing rapid growth with significant investment opportunities. Market size is projected to reach $1.5 trillion by 2030, driven by regulatory mandates, technological advances, and increasing demand for sustainable energy solutions."
    
    def _generate_profitability_analysis(self, alignment_score: int) -> str:
        """Generate profitability potential analysis."""
        if alignment_score >= 80:
            return "High profitability potential due to strong market positioning, proven technology, and favorable regulatory environment."
        elif alignment_score >= 50:
            return "Moderate profitability potential with opportunities for growth through strategic partnerships and market expansion."
        else:
            return "Limited profitability potential in current market conditions, though may improve with market evolution."
    
    def _generate_strategic_fit(self, project_name: str, description: str, alignment_score: int) -> str:
        """Generate Con Edison strategic fit analysis."""
        if alignment_score >= 80:
            return f"{project_name} aligns well with Con Edison's strategic goals for clean energy portfolio diversification and grid modernization initiatives."
        elif alignment_score >= 50:
            return f"{project_name} offers potential strategic value for Con Edison's clean energy investments, though requires careful evaluation of market timing and competitive landscape."
        else:
            return f"{project_name} has limited strategic fit with Con Edison's current investment priorities, though may be worth monitoring for future opportunities."
    
    def _generate_risks_analysis(self, alignment_score: int) -> str:
        """Generate risks and alternatives analysis."""
        if alignment_score >= 80:
            return "Primary risks include market competition and regulatory changes. Alternative investments include similar high-alignment companies in adjacent markets."
        elif alignment_score >= 50:
            return "Moderate risks include market timing and technology adoption challenges. Consider alternative investments in more established market segments."
        else:
            return "Significant risks include market uncertainty and competitive pressure. Recommend focusing on higher-alignment investment opportunities."
    
    def _get_default_analysis(self, project_data: Dict) -> Dict:
        """Return default analysis when analysis fails."""
        return {
            "project_name": project_data.get('project_name', 'Unknown Project'),
            "domain_research_summary": "Analysis pending - manual review required",
            "key_technologies": [],
            "alignment_score": 50,
            "investment_thesis_alignment": "Analysis pending - manual review required",
            "project_stage": project_data.get('funding_stage', 'Unknown'),
            "funding_raised_to_date": project_data.get('funding_amount', 'Unknown'),
            "funding_round_details": "Details unavailable",
            "competitor_analysis": {
                "direct_competitors": [],
                "indirect_competitors": [],
                "market_differentiation": "Analysis pending - manual review required"
            },
            "market_size_and_opportunity": "Analysis pending - manual review required",
            "profitability_potential": "Analysis pending - manual review required",
            "con_edison_strategic_fit": "Analysis pending - manual review required",
            "alternatives_and_risks": "Analysis pending - manual review required"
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
                if i % 5 == 0:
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
    """Main function to run the demo investment analyzer."""
    try:
        analyzer = CleanEnergyInvestmentAnalyzerDemo()
        analyzer.process_raw_projects()
        print("✅ Demo investment analysis complete!")
        
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main() 