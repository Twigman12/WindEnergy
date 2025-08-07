# Con Edison Strategic Intelligence Platform - Complete Project Documentation

## 📋 Project Overview

The **Con Edison Strategic Intelligence Platform** is an AI-powered system designed to identify, analyze, and prioritize strategic investment opportunities for Con Edison's regulated utility business. The platform focuses on offshore wind development, grid infrastructure modernization, and regulatory compliance opportunities that align with Con Edison's service territory and strategic priorities.

### Core Purpose
- **Strategic Intelligence**: Identify market gaps and project-level bottlenecks relevant to utility business needs
- **Investment Analysis**: Evaluate opportunities for grid infrastructure, transmission, and regulatory compliance
- **Geographic Focus**: Northeast region (NYC, Westchester, NY service territory)
- **Regulatory Alignment**: CLCPA (Climate Leadership and Community Protection Act) compliance opportunities

## 🏗️ Architecture Overview

### System Components

```
WindEnergy-master/
├── 📊 Dashboard (app.py)              # Streamlit web application
├── 🕷️ Data Collection (scraper.py)     # Web scraping engine
├── 🤖 AI Analysis (analyzer.py)        # Google AI-powered analysis
├── 🏢 Project Scraper (conedison_project_scraper.py)  # Investment opportunity identification
├── ⚙️ Configuration (config/)          # Source URLs and analysis categories
├── 📁 Data Storage (data/)            # Raw and processed data files
└── 📋 Documentation (README.md, PROGRESS.md, etc.)
```

### Data Flow Architecture

```
Web Sources → Scraper → Raw Data → AI Analyzer → Processed Data → Dashboard
     ↓              ↓         ↓           ↓            ↓            ↓
  NYSERDA,    Beautiful   raw_data.csv  Google AI   analyzed_    Streamlit
  BOEM,       Soup4,      JSON format   Gemini      data.csv     Visualizations
  Con Edison  Requests    (124 articles) (Strategic  (Structured  (Interactive
  Transmission            (96KB)         Analysis)   Analysis)    Dashboard)
```

## 🔧 Dependencies & Requirements

### Core Dependencies (`requirements.txt`)

```python
# Web Scraping & HTTP
requests==2.31.0          # HTTP requests for web scraping
beautifulsoup4==4.12.2    # HTML parsing and extraction
urllib3==2.0.7           # HTTP client library
html5lib==1.1            # HTML5 parser

# Data Processing & Analysis
pandas==2.2.0            # Data manipulation and analysis
numpy==1.26.4            # Numerical computing

# AI & Machine Learning
google-generativeai==0.3.2  # Google AI (Gemini) API integration

# Web Application
streamlit==1.29.0        # Interactive web dashboard
plotly==5.18.0           # Interactive visualizations

# Environment & Configuration
python-dotenv==1.0.0     # Environment variable management
```

### Environment Variables Required

```bash
# Required for AI Analysis
GOOGLE_AI_API_KEY=your_google_ai_api_key_here

# Optional Configuration
DATA_DIR=./data
RAW_DATA_FILE=raw_data.csv
PROJECTS_FILE=conedison_projects.csv
```

## 🚀 Installation & Setup

### 1. Environment Setup

```bash
# Clone the repository
git clone <repository-url>
cd WindEnergy-master

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration Setup

```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your API keys
# Required: GOOGLE_AI_API_KEY
# Optional: DATA_DIR, RAW_DATA_FILE, PROJECTS_FILE
```

### 3. Data Collection

```bash
# Run the main scraper to collect data from all sources
python scraper.py

# Run the Con Edison project scraper for investment opportunities
python conedison_project_scraper.py
```

### 4. AI Analysis

```bash
# Process and analyze the collected data
python analyzer.py
```

### 5. Launch Dashboard

```bash
# Start the Streamlit dashboard
streamlit run app.py
```

## 📊 Data Sources & Collection

### Primary Data Sources (`config/sources.json`)

#### Government & Regulatory Sources
- **NYSERDA**: https://www.nyserda.ny.gov/All-Programs/Offshore-Wind/Announcements-and-Events
- **BOEM**: https://www.boem.gov/renewable-energy/state-activities/new-york-bight

#### Utility Infrastructure Sources
- **Con Edison Transmission**: https://www.conedtransmission.com/es/news-and-media-center

#### Developer Sources
- **Equinor US**: https://www.equinor.com/where-we-are/us-news
- **Ørsted New York**: https://us.orsted.com/new-york
- **Ørsted News Archive**: https://us.orsted.com/news-archive

#### Industry News Sources
- **Renewable Energy World**: https://www.renewableenergyworld.com/wind-power/offshore/

### Data Collection Process

#### 1. Web Scraping (`scraper.py`)

The scraper uses a modular approach with the following key components:

```python
class ConEdisonScraper:
    def __init__(self):
        # Session management with custom headers
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        
    def _detect_funding_content(self, text: str) -> bool:
        # Detects funding-related content using keyword analysis
        
    def _detect_utility_content(self, text: str) -> bool:
        # Detects utility infrastructure content
        
    def _extract_funding_amount(self, text: str) -> Optional[str]:
        # Extracts funding amounts (e.g., $10M, $100 million)
        
    def _extract_funding_stage(self, text: str) -> Optional[str]:
        # Extracts funding stages (seed, series A, etc.)
```

**Key Features:**
- **Rate Limiting**: Built-in delays to respect website policies
- **Error Handling**: Robust retry logic for failed requests
- **Content Detection**: AI-powered detection of relevant content
- **Data Validation**: Ensures data quality and completeness

#### 2. Investment Opportunity Scraping (`conedison_project_scraper.py`)

Specialized scraper for identifying Con Edison investment opportunities:

```python
class ConEdisonProjectScraper:
    def __init__(self):
        # Focuses on utility infrastructure and grid modernization
        
    def _analyze_project_fit(self, project_data: Dict) -> ProjectOpportunity:
        # AI-powered analysis of project fit for Con Edison
        
    def _filter_conedison_opportunities(self, opportunities: List[ProjectOpportunity]):
        # Filters opportunities based on Con Edison criteria
```

## 🤖 AI Analysis Engine

### Google AI Integration (`analyzer.py`)

The analyzer uses Google's Gemini AI model for strategic analysis:

```python
class ConEdisonStrategicAnalyzer:
    def __init__(self):
        # Configure Google AI
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Rate limiting for API calls
        self.requests_per_minute = 10
        self.request_times = []
```

### Analysis Schema

The AI analyzes each opportunity against Con Edison's strategic criteria:

```python
self.schema = {
    "investment_thesis_tag": "str",           # Grid Reliability, Peak Load Reduction, etc.
    "technology_readiness_level": "int",      # 1-9 scale
    "regulated_asset_potential": "bool",      # Can it be rate-based?
    "ny_service_territory_relevance": "bool", # NYC/Westchester impact
    "grid_impact_score": "int",              # 1-10 scale
    "clcpa_compliance_value": "str",         # How it helps meet CLCPA mandates
    "capital_investment_required": "str",     # Low/Medium/High
    "implementation_timeline": "str",         # Short/Medium/Long term
    "risk_assessment": "str",                # Low/Medium/High
    "strategic_priority": "str"              # High/Medium/Low based on Con Edison's strategic needs
}
```

### Strategic Analysis Categories

#### Investment Thesis Tags
1. **Grid Infrastructure & Transmission** - Direct alignment with core business
2. **Energy Storage Solutions** - High strategic value for grid stability
3. **Smart Grid Technologies** - Digital transformation focus
4. **Renewable Integration** - Strong alignment with clean energy goals
5. **Demand Response & Load Management** - Load management capabilities
6. **Microgrid Development** - Distributed energy solutions
7. **EV Infrastructure** - Transportation electrification

#### Technology Readiness Levels (TRL)
- **TRL 1-3**: Basic Research (Early stage, high risk)
- **TRL 4-6**: Development & Testing (Mid-stage, moderate risk)
- **TRL 7-9**: Commercial Ready (Proven technology, lower risk)

## 📈 Dashboard & Visualization

### Streamlit Application (`app.py`)

The dashboard provides comprehensive strategic intelligence through multiple views:

#### 1. Strategic Opportunities Quadrant
- **X-Axis**: Technology Readiness Level (TRL)
- **Y-Axis**: Strategic Fit Score
- **Bubble Size**: Funding Amount
- **Color**: Investment Thesis

#### 2. Investment Heat Map
- Geographic analysis by region
- Strategic fit by investment thesis
- Interactive filtering capabilities
- Regional opportunity identification

#### 3. Opportunity Details
- Detailed analysis of individual opportunities
- Strategic fit scoring
- Risk assessment
- Implementation timeline

#### 4. Strategic Insights
- Investment thesis distribution
- Strategic fit score distribution
- Top opportunities ranking

#### 5. Con Edison Projects
- Specialized view for Con Edison investment criteria
- TRL level filtering
- Grid reliability impact analysis
- CLCPA compliance value assessment

### Dashboard Features

#### Interactive Filtering
```python
# Strategic fit score filter
min_strategic_fit = st.slider("Minimum Strategic Fit Score:", 0, 100, 50)

# TRL level filter
min_trl = st.slider("Minimum TRL Level:", 1, 9, 4)

# Investment thesis filter
selected_theses = st.multiselect("Investment Thesis Areas:", investment_thesis_tags)
```

#### Sweet Spot Identification
```python
# Sweet spot opportunities (High Fit + Commercial Ready)
sweet_spot_df = filtered_df[
    (filtered_df['strategic_fit_score'] >= 70) & 
    (filtered_df['trl_level'] >= 7)
]
```

## 📁 Data Storage & File Structure

### Data Files (`data/` directory)

#### Raw Data
- `raw_data.csv` (96KB, 124 articles) - Scraped raw data from all sources
- `raw_data.json` (145KB, 2198 lines) - JSON format of raw data

#### Processed Data
- `analyzed_data.csv` (15KB, 124 lines) - AI-processed and tagged data
- `strategic_analysis.json` (55KB, 1466 lines) - Detailed AI analysis results
- `strategic_summary.json` (443B, 21 lines) - Summary statistics

#### Con Edison Projects
- `conedison_projects.csv` (779B, 4 lines) - Investment opportunities matching Con Edison criteria

### Data Schema

#### Raw Data Schema
```python
{
    'title': str,           # Article title
    'content': str,         # Article content
    'source_name': str,     # Source website name
    'source_url': str,      # Source URL
    'date': str,           # Publication date
    'funding_amount': str,  # Extracted funding amount
    'funding_stage': str    # Extracted funding stage
}
```

#### Analyzed Data Schema
```python
{
    'title': str,
    'content': str,
    'source_name': str,
    'funding_amount': str,
    'funding_stage': str,
    'strategic_fit_score': int,      # 0-100 score
    'trl_level': int,               # 1-9 technology readiness
    'investment_thesis_tag': str,    # Categorized investment area
    'total_funding_amount_numeric': float  # Converted funding amount
}
```

## 🔍 Key Features & Capabilities

### 1. Strategic Intelligence
- **Market Gap Analysis**: Identifies underserved areas in offshore wind development
- **Project Bottleneck Detection**: Finds infrastructure and regulatory bottlenecks
- **Geographic Intelligence**: Regional analysis for strategic expansion
- **Competitive Intelligence**: Tracks developer activities and market dynamics

### 2. Investment Analysis
- **Strategic Fit Scoring**: 0-100 scale based on Con Edison alignment
- **Technology Readiness Assessment**: TRL 1-9 scale for deployment readiness
- **Risk Assessment**: Low/Medium/High risk categorization
- **Capital Investment Analysis**: Required investment levels

### 3. Regulatory Compliance
- **CLCPA Alignment**: Identifies opportunities supporting NY climate law
- **Regulated Asset Potential**: Evaluates rate-based asset opportunities
- **Service Territory Relevance**: NYC/Westchester market focus
- **Grid Reliability Impact**: Infrastructure improvement opportunities

### 4. Interactive Dashboard
- **Real-time Filtering**: Dynamic data filtering and visualization
- **Sweet Spot Identification**: High strategic fit + commercial readiness
- **Geographic Heat Maps**: Regional opportunity analysis
- **Download Capabilities**: Export filtered data for further analysis

## 🛠️ Development & Extension Guide

### Adding New Data Sources

1. **Update `config/sources.json`**:
```json
{
  "sources": {
    "new_source": {
      "name": "New Source Name",
      "url": "https://example.com/news",
      "category": "category_type",
      "selectors": {
        "articles": ".article-selector",
        "title": "h3 a",
        "link": "h3 a",
        "date": ".date",
        "content": ".content"
      }
    }
  }
}
```

2. **Test the scraper**:
```bash
python scraper.py
```

### Adding New Analysis Categories

1. **Update investment thesis tags** in `config/sources.json`:
```json
"investment_thesis_tags": [
  "Grid Infrastructure & Transmission",
  "Energy Storage Solutions",
  "Smart Grid Technologies",
  "Renewable Integration",
  "Demand Response & Load Management",
  "Microgrid Development",
  "EV Infrastructure",
  "New Category"  // Add your new category
]
```

2. **Update analysis logic** in `analyzer.py`:
```python
def _assign_thesis_tag(self, row):
    content = row['content'].lower()
    title = row['title'].lower()
    
    # Add your new category logic
    if any(term in content or term in title for term in ['new_keyword']):
        return "New Category"
```

### Adding New Dashboard Views

1. **Create new tab** in `app.py`:
```python
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "🎯 Opportunities Quadrant", 
    "🗺️ Heat Map", 
    "🔍 Opportunity Details", 
    "📈 Strategic Insights", 
    "🏢 Con Edison Projects",
    "🔬 Methodology",
    "🆕 New View"  // Add your new view
])
```

2. **Add rendering method**:
```python
def render_new_view(self):
    """Render your new dashboard view."""
    st.markdown("## 🆕 New View")
    # Your visualization logic here

# Add to run() method
with tab7:
    self.render_new_view()
```

## 🔧 Troubleshooting & Common Issues

### Installation Issues

#### Streamlit Not Found
```bash
# Error: zsh: command not found: streamlit
# Solution: Install streamlit in your virtual environment
pip install streamlit==1.29.0
```

#### Missing Dependencies
```bash
# Install all dependencies
pip install -r requirements.txt

# If specific package fails, install individually
pip install requests beautifulsoup4 pandas streamlit google-generativeai python-dotenv
```

### API Key Issues

#### Google AI API Key
```bash
# Ensure your .env file contains:
GOOGLE_AI_API_KEY=your_actual_api_key_here

# Test API connection
python -c "import google.generativeai as genai; genai.configure(api_key='your_key'); print('API key works')"
```

### Data Collection Issues

#### Rate Limiting
- The scraper includes built-in rate limiting (10 requests/minute)
- If you encounter rate limiting, increase delays in `scraper.py`

#### Website Structure Changes
- Update selectors in `config/sources.json` if websites change
- Test individual sources: `python scraper.py --source nyserda`

### Dashboard Issues

#### Data Loading Errors
```python
# Check data file exists
import os
if not os.path.exists('data/analyzed_data.csv'):
    print("Run analyzer.py first to generate analyzed data")
```

#### Memory Issues
- Large datasets may cause memory issues
- Consider filtering data or using pagination
- Monitor memory usage during analysis

## 📊 Performance & Scalability

### Current Performance Metrics
- **Data Collection**: 124 articles from 7 sources
- **Processing Speed**: ~10 API calls/minute (rate limited)
- **Dashboard Load Time**: <5 seconds for current dataset
- **Memory Usage**: ~50MB for current dataset

### Scalability Considerations

#### Data Volume Scaling
- Current system handles ~100-200 articles efficiently
- For larger datasets (>1000 articles):
  - Implement database storage (PostgreSQL/MongoDB)
  - Add pagination to dashboard
  - Implement caching for API responses

#### API Rate Limiting
- Current: 10 requests/minute for Google AI
- For higher volume:
  - Implement request queuing
  - Add multiple API keys
  - Use batch processing

#### Dashboard Performance
- Current: Real-time filtering works well
- For larger datasets:
  - Implement server-side filtering
  - Add data caching
  - Use lazy loading for visualizations

## 🔒 Security & Best Practices

### API Key Security
- Never commit API keys to version control
- Use environment variables for all sensitive data
- Rotate API keys regularly

### Data Privacy
- Scraped data is public information only
- No personal or confidential data collected
- Respect robots.txt and website terms of service

### Error Handling
- All components include robust error handling
- Logging implemented for debugging
- Graceful degradation when services unavailable

## 📈 Future Development Roadmap

### Phase 1: Enhanced Analysis (Next 2-4 weeks)
- [ ] Add sentiment analysis for market trends
- [ ] Implement predictive modeling for opportunity timing
- [ ] Add competitor analysis capabilities
- [ ] Enhance geographic intelligence

### Phase 2: Advanced Features (Next 1-2 months)
- [ ] Real-time data collection with webhooks
- [ ] Machine learning for opportunity scoring
- [ ] Integration with financial databases
- [ ] Automated report generation

### Phase 3: Enterprise Features (Next 3-6 months)
- [ ] Multi-user dashboard with role-based access
- [ ] Database integration for persistent storage
- [ ] API endpoints for external integrations
- [ ] Advanced analytics and reporting

## 🤝 Contributing & Collaboration

### Code Standards
- Follow PEP 8 Python style guidelines
- Add comprehensive docstrings for all functions
- Include error handling for all external calls
- Write unit tests for critical functions

### Documentation
- Update this documentation when adding features
- Maintain README.md with current setup instructions
- Document any configuration changes
- Keep PROGRESS.md updated with development status

### Testing
- Test scrapers with sample data before production
- Validate AI analysis accuracy with manual review
- Test dashboard with various data scenarios
- Monitor API usage and rate limits

## 📞 Support & Contact

### Getting Help
1. Check this documentation first
2. Review error logs in project directory
3. Test individual components separately
4. Check API key and environment configuration

### Common Commands
```bash
# Run full data collection and analysis pipeline
python scraper.py && python analyzer.py && streamlit run app.py

# Test individual components
python scraper.py --test
python analyzer.py --validate
streamlit run app.py --server.port 8501

# Check data quality
python -c "import pandas as pd; df=pd.read_csv('data/analyzed_data.csv'); print(df.info())"
```

---

**Last Updated**: December 2024  
**Version**: 1.0.0  
**Maintainer**: Development Team  
**License**: Internal Use Only 