#!/usr/bin/env python3
"""
Clean Energy Investment Project Ingester

This script scrapes clean energy projects from venture capital and startup databases
to identify potential investment opportunities for Con Edison's clean energy portfolio.
"""

import os
import json
import time
import requests
import pandas as pd
import re
from datetime import datetime
from typing import Dict, List, Optional
from bs4 import BeautifulSoup
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ingester.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class CleanEnergyProjectIngester:
    """Main ingester class for collecting clean energy project data from VC databases."""
    
    def __init__(self):
        """Initialize the ingester with configuration and session."""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Load configuration
        self.config = self._load_config()
        self.data_dir = os.getenv('DATA_DIR', './data')
        self.raw_projects_file = os.getenv('RAW_PROJECTS_FILE', 'raw_projects.json')
        
        # Ensure data directory exists
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Initialize data storage
        self.collected_projects = []
        
        # Clean energy keywords for filtering
        self.clean_energy_keywords = [
            "solar", "wind", "battery", "storage", "renewable", "clean energy", 
            "climate tech", "carbon capture", "hydrogen", "biofuel", "geothermal",
            "energy efficiency", "smart grid", "microgrid", "ev charging",
            "sustainability", "green tech", "clean tech"
        ]
    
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
    
    def _is_clean_energy_project(self, text: str) -> bool:
        """
        Check if project description contains clean energy keywords.
        
        Args:
            text: The text to analyze
            
        Returns:
            bool: True if clean energy content is detected
        """
        if not text:
            return False
        
        text_lower = text.lower()
        
        # Check for clean energy keywords
        for keyword in self.clean_energy_keywords:
            if keyword.lower() in text_lower:
                return True
        
        return False
    
    def _extract_funding_info(self, text: str) -> Dict[str, Optional[str]]:
        """
        Extract funding information from text.
        
        Args:
            text: The text to analyze
            
        Returns:
            Dict containing funding stage and amount
        """
        funding_info = {
            "funding_stage": None,
            "funding_amount": None,
            "latest_round": None
        }
        
        if not text:
            return funding_info
        
        text_lower = text.lower()
        
        # Extract funding stage
        stage_patterns = {
            "seed": r"seed\s*(?:round|funding|investment)",
            "series_a": r"series\s*a|series\s*1",
            "series_b": r"series\s*b|series\s*2", 
            "series_c": r"series\s*c|series\s*3",
            "growth": r"growth\s*(?:round|funding|investment)",
            "ipo": r"ipo|initial\s*public\s*offering"
        }
        
        for stage, pattern in stage_patterns.items():
            if re.search(pattern, text_lower):
                funding_info["funding_stage"] = stage
                break
        
        # Extract funding amount
        amount_patterns = [
            r"\$(\d+(?:\.\d+)?)\s*(?:million|M|billion|B)",
            r"\$(\d+(?:,\d{3})*)\s*(?:million|M|billion|B)",
            r"(\d+(?:\.\d+)?)\s*(?:million|M|billion|B)\s*USD"
        ]
        
        for pattern in amount_patterns:
            match = re.search(pattern, text_lower)
            if match:
                funding_info["funding_amount"] = match.group(0)
                break
        
        return funding_info
    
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
    
    def _extract_project_data(self, project_element, source_name: str, source_url: str, selectors: Dict) -> Optional[Dict]:
        """
        Extract project data from HTML element.
        
        Args:
            project_element: BeautifulSoup element containing project data
            source_name: Name of the source
            source_url: URL of the source
            selectors: CSS selectors for data extraction
            
        Returns:
            Dict containing extracted project data
        """
        try:
            # Extract basic information
            title_elem = project_element.select_one(selectors.get("title", "h3 a"))
            title = title_elem.get_text(strip=True) if title_elem else None
            
            link_elem = project_element.select_one(selectors.get("link", "a"))
            link = link_elem.get("href") if link_elem else None
            if link and not link.startswith("http"):
                link = f"{source_url.rstrip('/')}/{link.lstrip('/')}"
            
            description_elem = project_element.select_one(selectors.get("description", ".description, .summary, p"))
            description = description_elem.get_text(strip=True) if description_elem else None
            
            # Extract additional data if available
            company_elem = project_element.select_one(selectors.get("company", ".company, .name"))
            company = company_elem.get_text(strip=True) if company_elem else None
            
            location_elem = project_element.select_one(selectors.get("location", ".location, .region"))
            location = location_elem.get_text(strip=True) if location_elem else None
            
            # Extract funding information
            funding_info = self._extract_funding_info(description or "")
            
            # Create project data
            project_data = {
                "project_name": title or company or "Unknown Project",
                "company_name": company or title or "Unknown Company",
                "description": description or "",
                "source_url": link or source_url,
                "source_name": source_name,
                "location": location,
                "funding_stage": funding_info["funding_stage"],
                "funding_amount": funding_info["funding_amount"],
                "latest_round": funding_info["latest_round"],
                "scraped_date": datetime.now().isoformat(),
                "is_clean_energy": self._is_clean_energy_project(description or "")
            }
            
            # Only include if it's a clean energy project
            if project_data["is_clean_energy"]:
                return project_data
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting project data: {e}")
            return None
    
    def scrape_openvc(self) -> List[Dict]:
        """Scrape clean energy projects from OpenVC."""
        logger.info("Scraping OpenVC for clean energy projects...")
        
        url = "https://www.openvc.app/investor-lists/climate-tech-investors"
        response = self._make_request(url)
        
        if not response:
            return []
        
        soup = BeautifulSoup(response.content, 'html.parser')
        projects = []
        
        # Look for project/company listings
        project_elements = soup.select(".company-card, .startup-card, .project-item, .company-item")
        
        for element in project_elements:
            project_data = self._extract_project_data(
                element,
                "OpenVC",
                url,
                {
                    "title": "h3, h4, .company-name, .project-name",
                    "link": "a",
                    "description": ".description, .summary, .about, p",
                    "company": ".company-name, .name",
                    "location": ".location, .region, .country"
                }
            )
            
            if project_data:
                projects.append(project_data)
        
        logger.info(f"Found {len(projects)} clean energy projects from OpenVC")
        return projects
    
    def scrape_findfunding(self) -> List[Dict]:
        """Scrape clean energy projects from FindFunding.vc."""
        logger.info("Scraping FindFunding.vc for clean energy projects...")
        
        url = "https://www.findfunding.vc/"
        response = self._make_request(url)
        
        if not response:
            return []
        
        soup = BeautifulSoup(response.content, 'html.parser')
        projects = []
        
        # Look for project/company listings
        project_elements = soup.select(".startup-card, .company-card, .project-item, .listing-item")
        
        for element in project_elements:
            project_data = self._extract_project_data(
                element,
                "FindFunding.vc",
                url,
                {
                    "title": "h3, h4, .company-name, .startup-name",
                    "link": "a",
                    "description": ".description, .summary, .about, p",
                    "company": ".company-name, .startup-name",
                    "location": ".location, .region, .country"
                }
            )
            
            if project_data:
                projects.append(project_data)
        
        logger.info(f"Found {len(projects)} clean energy projects from FindFunding.vc")
        return projects
    
    def scrape_all_sources(self) -> List[Dict]:
        """Scrape projects from all configured sources."""
        all_projects = []
        
        # Scrape from VC databases
        all_projects.extend(self.scrape_openvc())
        all_projects.extend(self.scrape_findfunding())
        
        # Remove duplicates based on project name and company
        seen = set()
        unique_projects = []
        
        for project in all_projects:
            key = f"{project['project_name']}_{project['company_name']}"
            if key not in seen:
                seen.add(key)
                unique_projects.append(project)
        
        logger.info(f"Total unique clean energy projects found: {len(unique_projects)}")
        return unique_projects
    
    def save_data(self, projects: List[Dict]) -> str:
        """Save collected project data to JSON file."""
        filepath = os.path.join(self.data_dir, self.raw_projects_file)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(projects, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved {len(projects)} projects to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error saving data: {e}")
            raise
    
    def run(self) -> str:
        """Run the complete ingestion process."""
        logger.info("Starting clean energy project ingestion...")
        
        try:
            # Scrape all sources
            projects = self.scrape_all_sources()
            
            if not projects:
                logger.warning("No clean energy projects found")
                return ""
            
            # Save data
            filepath = self.save_data(projects)
            
            logger.info(f"Ingestion complete. Found {len(projects)} clean energy projects.")
            return filepath
            
        except Exception as e:
            logger.error(f"Error during ingestion: {e}")
            raise

def main():
    """Main function to run the ingester."""
    try:
        ingester = CleanEnergyProjectIngester()
        output_file = ingester.run()
        
        if output_file:
            print(f"✅ Ingestion complete! Data saved to: {output_file}")
        else:
            print("⚠️ No projects found during ingestion")
            
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main() 