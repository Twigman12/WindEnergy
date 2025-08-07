# Con Edison Project Investment Scraper

## Overview

The Con Edison Project Investment Scraper is a specialized tool designed to identify and analyze investment opportunities that match Con Edison's specific investment criteria. The scraper analyzes climate tech investors, funding sources, and investment opportunities to find projects that align with Con Edison's utility infrastructure needs.

## Key Features

### 🎯 Con Edison-Specific Criteria
- **Technology Readiness Level (TRL 4-9):** Focuses on technologies ready for utility deployment
- **Utility Infrastructure Fit:** Identifies projects that align with grid infrastructure needs
- **Grid Reliability Impact:** Evaluates potential improvements to grid reliability and resilience
- **NY Service Territory Relevance:** Prioritizes projects relevant to Con Edison's service area
- **Regulated Asset Potential:** Identifies opportunities that could become rate-based assets
- **CLCPA Compliance Value:** Assesses alignment with NY climate law requirements

### 📊 Investment Analysis
- **Investment Stage Classification:** Pre-seed to late-stage opportunities
- **Funding Amount Tracking:** Monitors investment rounds and capital raised
- **Technology Focus Areas:** Grid infrastructure, energy storage, smart grid, microgrids
- **Geographic Analysis:** NY service territory relevance assessment
- **Strategic Fit Scoring:** Multi-criteria evaluation against Con Edison priorities

### 🔍 Data Sources
- **OpenVC Climate Tech Investors:** Climate tech investor database and funding information
- **FindFunding.vc:** Startup funding opportunities and investment data
- **PitchBook Climate Tech:** Climate tech investment reports and data
- **Crunchbase Climate Tech:** Climate tech company database

## Installation and Setup

### Prerequisites
```bash
pip install -r requirements.txt
```

### Environment Variables
Create a `.env` file with:
```
OPENAI_API_KEY=your_openai_api_key_here
DATA_DIR=./data
PROJECTS_FILE=conedison_projects.csv
```

### Configuration
The scraper uses configuration files in the `config/` directory:
- `config/sources.json`: General data source configuration
- `config/conedison_projects.json`: Con Edison-specific criteria and settings

## Usage

### Running the Scraper
```bash
python3 conedison_project_scraper.py
```

### Integration with Streamlit Dashboard
The scraper integrates with the main Streamlit dashboard:
1. Run the scraper to generate project data
2. Access the "🏢 Con Edison Projects" tab in the dashboard
3. View, filter, and analyze investment opportunities

## Output

### Data Structure
The scraper generates a CSV file with the following columns:
- `company_name`: Company or project name
- `description`: Project description and focus areas
- `investment_stage`: Investment stage (pre_seed, seed, series_a, etc.)
- `funding_amount`: Funding amount if available
- `technology_focus`: Technology focus areas
- `trl_level`: Technology Readiness Level (1-9)
- `ny_relevance`: Whether project is relevant to NY service territory
- `utility_infrastructure_fit`: Whether project fits utility infrastructure needs
- `regulated_asset_potential`: Whether project could become rate-based asset
- `clcpa_compliance_value`: CLCPA compliance value (High/Medium/Low)
- `grid_reliability_impact`: Grid reliability impact (High/Medium/Low)
- `investment_thesis_tags`: Investment thesis tags
- `source_url`: Source URL
- `source_name`: Source name
- `date_found`: Date when project was found
- `location`: Project location

### Filtering Criteria
Projects must meet the following criteria to be included:
1. **Utility Infrastructure Fit:** Must align with grid infrastructure needs
2. **Grid Reliability Impact:** Must have at least medium grid reliability impact
3. **Technology Readiness:** Must have TRL level 4 or higher
4. **Strategic Relevance:** Must have regulated asset potential or NY relevance

## Con Edison Investment Criteria

### Technology Readiness Levels
- **TRL 1-3:** Basic Research (Not suitable for utility deployment)
- **TRL 4-6:** Development & Testing (Pilot and prototype stage)
- **TRL 7-9:** Commercial Ready (Ready for utility deployment)

### Investment Thesis Categories
1. **Grid Reliability & Resilience:** Grid hardening and reliability improvements
2. **Peak Load Reduction:** Demand management and load balancing
3. **Transmission Decongestion:** Transmission infrastructure improvements
4. **Electrification Infrastructure:** EV charging and electrification
5. **Storm Hardening:** Weather resilience and grid protection
6. **Regulatory Compliance (CLCPA):** NY climate law compliance
7. **Energy Storage Integration:** Battery storage and grid storage
8. **Demand Response:** Load management and demand response
9. **Grid Modernization:** Smart grid and digital transformation
10. **Renewable Integration:** Renewable energy integration
11. **Microgrid Development:** Distributed energy solutions
12. **Smart Grid Technology:** Advanced grid technologies
13. **Load Balancing:** Grid load management
14. **Voltage Regulation:** Grid voltage control
15. **Grid Resilience:** Overall grid resilience improvements

### NY Service Territory
- NYC (Manhattan, Queens, Bronx, Staten Island, Brooklyn)
- Westchester County
- New York State relevance

## Dashboard Integration

### Con Edison Projects Tab
The dashboard includes a dedicated tab for viewing Con Edison project opportunities:

#### Metrics Display
- **Total Projects:** Number of projects matching Con Edison criteria
- **NY Relevant:** Projects relevant to NY service territory
- **High Grid Impact:** Projects with high grid reliability impact
- **Regulated Asset Potential:** Projects with rate-base potential

#### Filtering Options
- **Technology Readiness Level:** Filter by TRL 4-6 or TRL 7-9
- **Grid Reliability Impact:** Filter by High/Medium/Low impact
- **CLCPA Compliance Value:** Filter by High/Medium/Low compliance

#### Project Details
Each project displays:
- Company name and investment stage
- Detailed description and technology focus
- Investment thesis tags
- Location and funding information
- TRL level with color coding
- Grid impact assessment
- CLCPA compliance value
- NY relevance status
- Regulated asset potential
- Utility infrastructure fit

#### Data Export
- Download filtered project data as CSV
- Custom file naming with date stamps

## Error Handling

### Rate Limiting
- Graceful handling of API rate limits
- Exponential backoff for retry logic
- Fallback analysis when AI analysis fails

### Data Validation
- Input validation for all data sources
- Error logging for debugging
- Default values for missing data

### File Management
- Automatic data directory creation
- Safe file writing with error handling
- Backup mechanisms for data preservation

## Logging

The scraper generates detailed logs in `conedison_project_scraper.log`:
- Information about data extraction
- Analysis progress and results
- Error messages and debugging information
- Performance metrics

## Future Enhancements

### Planned Features
1. **Real-time Data Updates:** Automated periodic scraping
2. **Advanced Filtering:** More sophisticated filtering options
3. **Integration with External APIs:** Direct API connections to data sources
4. **Machine Learning Analysis:** Enhanced AI-powered analysis
5. **Dashboard Analytics:** Advanced analytics and reporting

### Data Source Expansion
- Additional climate tech investor databases
- Utility-specific investment platforms
- Regulatory filing analysis
- Patent and technology databases

## Troubleshooting

### Common Issues
1. **OpenAI API Errors:** Check API key and rate limits
2. **Data Source Access:** Verify internet connectivity and source availability
3. **File Permission Errors:** Ensure write permissions for data directory
4. **Memory Issues:** Large datasets may require memory optimization

### Debug Mode
Enable debug logging by modifying the logging level in the scraper:
```python
logging.basicConfig(level=logging.DEBUG)
```

## Support

For issues or questions:
1. Check the log files for error details
2. Verify configuration files are properly formatted
3. Ensure all dependencies are installed
4. Test with a small dataset first

## License

This project is part of the Con Edison Strategic Investment Intelligence Platform. 