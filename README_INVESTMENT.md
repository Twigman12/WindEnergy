# Clean Energy Investment Intelligence Platform

## 📋 Project Overview

The Clean Energy Investment Intelligence Platform is an AI-powered system that identifies, analyzes, and scores clean energy projects for potential strategic investments by Con Edison. It provides comprehensive due diligence snapshots for executives, helping them assess a project's viability, market position, and alignment with Con Edison's clean energy investment portfolio.

### Core Purpose
- **Find** clean energy investment opportunities from VC databases
- **Analyze** individual projects for investment potential
- **Score** projects based on alignment with Con Edison's criteria
- **Present** detailed reports for investment decision-making

## 🏗️ Architecture Overview

The platform consists of three main components:

```
CleanEnergy-Investments/
├── 📊 Dashboard (app_investment.py)        # Streamlit web application
├── 📥 Project Ingestion (ingester.py)      # Scrapes projects from VC databases
├── 🤖 AI Analysis (analyzer_investment.py) # Google AI for investment analysis
├── ⚙️ Configuration (config/)              # Source URLs and analysis schemas
├── 📁 Data Storage (data/)                 # Processed project data and reports
└── 📋 Documentation (README_INVESTMENT.md)
```

### Data Flow
```
VC/Startup Sources → Ingester → Raw Projects → AI Analyzer → Processed Data → Dashboard
      ↓                      ↓             ↓           ↓              ↓                 ↓
  openvc.app, findfunding.vc   BeautifulSoup   JSON format   Google AI      project_reports.json   Streamlit
                                 Requests      (Company    Gemini-1.5     (Structured Analysis   Project View
                                               Data)        (Deep-Dive)     + Score)               (Interactive)
```

## 🔧 Dependencies & Requirements

### Core Dependencies
```bash
requests==2.31.0          # Web scraping and HTTP requests
beautifulsoup4==4.12.2    # HTML parsing
pandas==2.2.0             # Data processing and analysis
google-generativeai==0.3.2 # Google AI API integration
streamlit==1.29.0         # Web application framework
python-dotenv==1.0.0      # Environment variable management
plotly==5.18.0            # Interactive visualizations
numpy==1.26.4             # Numerical computing
```

### Environment Setup
1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd WindEnergy-master
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Create .env file
   echo "GOOGLE_AI_API_KEY=your_api_key_here" > .env
   ```

## 🚀 Installation & Setup

### 1. Environment Setup
Follow the dependency installation steps above.

### 2. Configuration Setup
Ensure your `.env` file contains:
```
GOOGLE_AI_API_KEY=your_google_ai_api_key_here
```

### 3. Data Ingestion
Run the project ingester to collect clean energy projects:
```bash
python ingester.py
```

### 4. AI Analysis
Run the investment analyzer to process collected projects:
```bash
python analyzer_investment.py
```

### 5. Launch Dashboard
Start the Streamlit application:
```bash
streamlit run app_investment.py
```

## 📊 Data Sources & Collection

### Primary Data Sources
The platform targets specific venture capital and startup databases:

- **OpenVC** (`https://www.openvc.app/investor-lists/climate-tech-investors`)
- **FindFunding.vc** (`https://www.findfunding.vc/`)

### Data Ingestion Process
The `ingester.py` script:
1. Scrapes project listings from VC databases
2. Filters for clean energy projects using keyword detection
3. Extracts company information, descriptions, and funding details
4. Saves raw project data to `data/raw_projects.json`

### Clean Energy Keywords
The system identifies clean energy projects using these keywords:
- Solar, wind, battery, storage, renewable
- Climate tech, carbon capture, hydrogen
- Biofuel, geothermal, energy efficiency
- Smart grid, microgrid, EV charging
- Sustainability, green tech, clean tech

## 🤖 AI Analysis Engine

### Investment Analysis Schema
The AI analyzer evaluates each project across multiple dimensions:

```json
{
  "project_name": "string",
  "domain_research_summary": "string",
  "key_technologies": ["array"],
  "alignment_score": "int (0-100)",
  "investment_thesis_alignment": "string",
  "project_stage": "string",
  "funding_raised_to_date": "string",
  "funding_round_details": "string",
  "competitor_analysis": {
    "direct_competitors": ["array"],
    "indirect_competitors": ["array"],
    "market_differentiation": "string"
  },
  "market_size_and_opportunity": "string",
  "profitability_potential": "string",
  "con_edison_strategic_fit": "string",
  "alternatives_and_risks": "string"
}
```

### Scoring Methodology
- **High Alignment (80-100):** Strong strategic fit, high potential
- **Medium Alignment (50-79):** Moderate fit, requires further evaluation
- **Low Alignment (0-49):** Limited strategic value or high risk

### Investment Criteria
The AI evaluates projects based on:
- Market size and growth potential
- Technology readiness and scalability
- Competitive advantage and differentiation
- Regulatory environment and compliance
- Team experience and track record
- Exit strategy and return potential

## 📈 Dashboard & Visualization

### Dashboard Features
The `app_investment.py` dashboard provides:

1. **Overview Metrics**
   - Total projects analyzed
   - Average alignment scores
   - Distribution by alignment level

2. **Project Analysis**
   - Individual project deep-dive
   - Filtering by alignment score and funding stage
   - Detailed analysis tabs (Overview, Investment, Competition, Market, Risks)

3. **Visualizations**
   - Alignment score distribution charts
   - Funding stage analysis
   - Interactive project selection

### Dashboard Sections
- **📊 Overview:** High-level metrics and distributions
- **🔍 Project Analysis:** Individual project deep-dive analysis
- **📋 Methodology:** Process documentation and criteria

## 🔄 Usage Workflow

### Complete Workflow
1. **Data Collection**: Run `python ingester.py` to scrape projects
2. **AI Analysis**: Run `python analyzer_investment.py` to analyze projects
3. **Dashboard Review**: Run `streamlit run app_investment.py` to view results
4. **Investment Decisions**: Use dashboard insights for due diligence

### Individual Project Analysis
1. Select a project from the dashboard dropdown
2. Review the alignment score and key metrics
3. Explore detailed analysis across five tabs:
   - **Overview**: Domain research and strategic fit
   - **Investment**: Funding details and profitability potential
   - **Competition**: Direct and indirect competitors
   - **Market**: Market size and opportunity analysis
   - **Risks**: Risk assessment and alternatives

## 📁 File Structure

```
WindEnergy-master/
├── app_investment.py              # Main investment dashboard
├── ingester.py                   # Project data collection
├── analyzer_investment.py        # AI-powered investment analysis
├── config/
│   └── sources.json              # VC database configurations
├── data/                         # Data storage directory
│   ├── raw_projects.json         # Scraped project data
│   ├── analyzed_projects.json    # AI-analyzed results
│   └── investment_summary.json   # Summary statistics
├── requirements.txt              # Python dependencies
└── README_INVESTMENT.md         # This documentation
```

## 🔧 Configuration

### Sources Configuration (`config/sources.json`)
```json
{
  "investor_lists": [
    {
      "name": "OpenVC",
      "url": "https://www.openvc.app/investor-lists/climate-tech-investors",
      "category": "vc_database"
    },
    {
      "name": "FindFunding.vc",
      "url": "https://www.findfunding.vc/",
      "category": "vc_database"
    }
  ],
  "analysis_categories": {
    "clean_energy_keywords": [...],
    "funding_keywords": [...],
    "investment_criteria": [...]
  }
}
```

## 🚨 Troubleshooting

### Common Issues

1. **No projects found during ingestion**
   - Check internet connection
   - Verify source URLs are accessible
   - Review log files for scraping errors

2. **AI analysis failures**
   - Verify Google AI API key is valid
   - Check rate limiting settings
   - Review `analyzer_investment.log` for errors

3. **Dashboard not loading data**
   - Ensure `analyzer_investment.py` has been run
   - Check that `data/analyzed_projects.json` exists
   - Verify file permissions

### Log Files
- `ingester.log`: Data collection logs
- `analyzer_investment.log`: AI analysis logs
- `app_investment.log`: Dashboard application logs

## 🔮 Future Enhancements

### Planned Features
1. **Additional Data Sources**: Integration with more VC databases
2. **Enhanced AI Analysis**: More sophisticated investment criteria
3. **Export Functionality**: PDF reports and data export
4. **Real-time Updates**: Automated data refresh
5. **Advanced Filtering**: More granular project filtering
6. **Collaboration Features**: Team-based analysis and comments

### Technical Improvements
1. **Performance Optimization**: Faster data processing
2. **Scalability**: Handle larger project datasets
3. **API Integration**: Direct API access to VC databases
4. **Machine Learning**: Predictive scoring models

## 📞 Support

For technical support or questions about the platform:
1. Check the log files for error details
2. Review the configuration files
3. Ensure all dependencies are properly installed
4. Verify API keys and environment variables

---

**Note**: This platform is designed for Con Edison's internal investment analysis and should be used in accordance with company policies and regulatory requirements. 