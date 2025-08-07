#!/usr/bin/env python3
"""
Clean Energy Investment Dashboard

A comprehensive dashboard for analyzing individual clean energy projects
and their investment potential for Con Edison's clean energy portfolio.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import os
import json
from datetime import datetime
from typing import Dict, List, Optional

# Page configuration
st.set_page_config(
    page_title="Clean Energy Investment Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1f4e79 0%, #2980b9 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        color: white;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #2980b9;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
    }
    .project-card {
        background: white;
        padding: 1.5rem;
        border-radius: 8px;
        border: 1px solid #e0e0e0;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .high-score {
        background: linear-gradient(135deg, #27ae60 0%, #2ecc71 100%);
        color: white;
        padding: 0.5rem;
        border-radius: 5px;
        font-weight: bold;
    }
    .medium-score {
        background: linear-gradient(135deg, #f39c12 0%, #e67e22 100%);
        color: white;
        padding: 0.5rem;
        border-radius: 5px;
        font-weight: bold;
    }
    .low-score {
        background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);
        color: white;
        padding: 0.5rem;
        border-radius: 5px;
        font-weight: bold;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #f0f2f6;
        border-radius: 4px 4px 0px 0px;
        padding: 10px 16px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #2980b9;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

class CleanEnergyInvestmentDashboard:
    def __init__(self):
        """Initialize the dashboard with configuration."""
        self.data_dir = "data"
        self.analyzed_projects_file = "analyzed_projects.json"
        self.investment_summary_file = "investment_summary.json"
        
        # Load data
        self.load_data()
    
    def load_data(self):
        """Load analyzed projects and summary data."""
        try:
            # Load analyzed projects
            projects_file = os.path.join(self.data_dir, self.analyzed_projects_file)
            if os.path.exists(projects_file):
                with open(projects_file, 'r', encoding='utf-8') as f:
                    self.analyzed_projects = json.load(f)
            else:
                self.analyzed_projects = []
                st.warning("No analyzed projects found. Please run the investment analyzer first.")
            
            # Load summary data
            summary_file = os.path.join(self.data_dir, self.investment_summary_file)
            if os.path.exists(summary_file):
                with open(summary_file, 'r', encoding='utf-8') as f:
                    self.summary_data = json.load(f)
            else:
                self.summary_data = {}
            
        except Exception as e:
            st.error(f"Error loading data: {e}")
            self.analyzed_projects = []
            self.summary_data = {}
    
    def render_header(self):
        """Render the main header section."""
        st.markdown("""
        <div class="main-header">
            <h1>⚡ Clean Energy Investment Dashboard</h1>
            <p>Comprehensive analysis of clean energy projects for Con Edison's investment portfolio</p>
        </div>
        """, unsafe_allow_html=True)
    
    def render_overview_metrics(self):
        """Render overview metrics."""
        st.subheader("📊 Investment Overview")
        
        if not self.analyzed_projects:
            st.info("No projects analyzed yet. Please run the investment analyzer first.")
            return
        
        # Calculate metrics
        total_projects = len(self.analyzed_projects)
        avg_alignment = sum(p.get('alignment_score', 0) for p in self.analyzed_projects) / total_projects
        high_alignment = len([p for p in self.analyzed_projects if p.get('alignment_score', 0) >= 80])
        medium_alignment = len([p for p in self.analyzed_projects if 50 <= p.get('alignment_score', 0) < 80])
        low_alignment = len([p for p in self.analyzed_projects if p.get('alignment_score', 0) < 50])
        
        # Create metrics columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Projects", total_projects)
        
        with col2:
            st.metric("Avg Alignment Score", f"{avg_alignment:.1f}/100")
        
        with col3:
            st.metric("High Alignment", high_alignment)
        
        with col4:
            st.metric("Medium/Low Alignment", medium_alignment + low_alignment)
    
    def render_project_selector(self):
        """Render project selection interface."""
        st.subheader("🔍 Project Analysis")
        
        if not self.analyzed_projects:
            st.info("No projects available for analysis.")
            return
        
        # Create project list for selection
        project_names = [p.get('project_name', 'Unknown') for p in self.analyzed_projects]
        
        # Add filters
        col1, col2 = st.columns(2)
        
        with col1:
            min_score = st.slider("Minimum Alignment Score", 0, 100, 0)
        
        with col2:
            funding_stages = list(set(p.get('project_stage', 'Unknown') for p in self.analyzed_projects))
            selected_stage = st.selectbox("Funding Stage", ["All"] + funding_stages)
        
        # Filter projects
        filtered_projects = []
        for project in self.analyzed_projects:
            score = project.get('alignment_score', 0)
            stage = project.get('project_stage', 'Unknown')
            
            if score >= min_score and (selected_stage == "All" or stage == selected_stage):
                filtered_projects.append(project)
        
        # Project selector
        if filtered_projects:
            project_names = [p.get('project_name', 'Unknown') for p in filtered_projects]
            selected_project_name = st.selectbox("Select a Project:", project_names)
            
            # Find selected project
            selected_project = next((p for p in filtered_projects if p.get('project_name') == selected_project_name), None)
            
            if selected_project:
                self.render_project_analysis(selected_project)
        else:
            st.warning("No projects match the selected criteria.")
    
    def render_project_analysis(self, project: Dict):
        """Render detailed analysis for a selected project."""
        st.markdown("---")
        
        # Project header
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown(f"## {project.get('project_name', 'Unknown Project')}")
            st.markdown(f"**Company:** {project.get('company_name', 'Unknown Company')}")
            st.markdown(f"**Location:** {project.get('location', 'Unknown')}")
        
        with col2:
            alignment_score = project.get('alignment_score', 0)
            if alignment_score >= 80:
                score_class = "high-score"
            elif alignment_score >= 50:
                score_class = "medium-score"
            else:
                score_class = "low-score"
            
            st.markdown(f"""
            <div class="{score_class}">
                Alignment Score: {alignment_score}/100
            </div>
            """, unsafe_allow_html=True)
        
        # Create tabs for different analysis sections
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📋 Overview", "💰 Investment", "👥 Competition", "📈 Market", "⚠️ Risks"
        ])
        
        with tab1:
            self.render_overview_tab(project)
        
        with tab2:
            self.render_investment_tab(project)
        
        with tab3:
            self.render_competition_tab(project)
        
        with tab4:
            self.render_market_tab(project)
        
        with tab5:
            self.render_risks_tab(project)
    
    def render_overview_tab(self, project: Dict):
        """Render overview tab content."""
        st.markdown("### Domain Research")
        st.write(project.get('domain_research_summary', 'No analysis available'))
        
        st.markdown("### Key Technologies")
        technologies = project.get('key_technologies', [])
        if technologies:
            for tech in technologies:
                st.markdown(f"• {tech}")
        else:
            st.info("No technologies identified")
        
        st.markdown("### Investment Thesis Alignment")
        st.write(project.get('investment_thesis_alignment', 'No analysis available'))
        
        st.markdown("### Con Edison Strategic Fit")
        st.write(project.get('con_edison_strategic_fit', 'No analysis available'))
    
    def render_investment_tab(self, project: Dict):
        """Render investment tab content."""
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Funding Information")
            st.markdown(f"**Stage:** {project.get('project_stage', 'Unknown')}")
            st.markdown(f"**Amount Raised:** {project.get('funding_raised_to_date', 'Unknown')}")
            st.markdown(f"**Round Details:** {project.get('funding_round_details', 'No details available')}")
        
        with col2:
            st.markdown("### Profitability Potential")
            st.write(project.get('profitability_potential', 'No analysis available'))
    
    def render_competition_tab(self, project: Dict):
        """Render competition tab content."""
        competitor_analysis = project.get('competitor_analysis', {})
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Direct Competitors")
            direct_competitors = competitor_analysis.get('direct_competitors', [])
            if direct_competitors:
                for competitor in direct_competitors:
                    st.markdown(f"• {competitor}")
            else:
                st.info("No direct competitors identified")
        
        with col2:
            st.markdown("### Indirect Competitors")
            indirect_competitors = competitor_analysis.get('indirect_competitors', [])
            if indirect_competitors:
                for competitor in indirect_competitors:
                    st.markdown(f"• {competitor}")
            else:
                st.info("No indirect competitors identified")
        
        st.markdown("### Market Differentiation")
        differentiation = competitor_analysis.get('market_differentiation', 'No analysis available')
        st.write(differentiation)
    
    def render_market_tab(self, project: Dict):
        """Render market tab content."""
        st.markdown("### Market Size and Opportunity")
        st.write(project.get('market_size_and_opportunity', 'No analysis available'))
    
    def render_risks_tab(self, project: Dict):
        """Render risks tab content."""
        st.markdown("### Alternatives and Risks")
        st.write(project.get('alternatives_and_risks', 'No analysis available'))
    
    def render_alignment_distribution(self):
        """Render alignment score distribution chart."""
        if not self.analyzed_projects:
            return
        
        st.subheader("📈 Alignment Score Distribution")
        
        # Create distribution data
        scores = [p.get('alignment_score', 0) for p in self.analyzed_projects]
        
        # Create histogram
        fig = px.histogram(
            x=scores,
            nbins=20,
            title="Distribution of Alignment Scores",
            labels={'x': 'Alignment Score', 'y': 'Number of Projects'}
        )
        
        fig.update_layout(
            xaxis_title="Alignment Score",
            yaxis_title="Number of Projects",
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_funding_stage_analysis(self):
        """Render funding stage analysis."""
        if not self.analyzed_projects:
            return
        
        st.subheader("💰 Funding Stage Analysis")
        
        # Group by funding stage
        stage_data = {}
        for project in self.analyzed_projects:
            stage = project.get('project_stage', 'Unknown')
            score = project.get('alignment_score', 0)
            
            if stage not in stage_data:
                stage_data[stage] = []
            stage_data[stage].append(score)
        
        # Calculate average scores by stage
        stage_avg_scores = {}
        stage_counts = {}
        for stage, scores in stage_data.items():
            stage_avg_scores[stage] = sum(scores) / len(scores)
            stage_counts[stage] = len(scores)
        
        # Create bar chart
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=list(stage_avg_scores.keys()),
            y=list(stage_avg_scores.values()),
            text=[f"{v:.1f}" for v in stage_avg_scores.values()],
            textposition='auto',
            name="Average Alignment Score"
        ))
        
        fig.update_layout(
            title="Average Alignment Score by Funding Stage",
            xaxis_title="Funding Stage",
            yaxis_title="Average Alignment Score",
            yaxis=dict(range=[0, 100])
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Show counts
        st.markdown("### Project Count by Stage")
        for stage, count in stage_counts.items():
            st.markdown(f"**{stage}:** {count} projects")
    
    def render_methodology(self):
        """Render methodology section."""
        st.subheader("📋 Methodology")
        
        st.markdown("""
        ### Investment Analysis Process
        
        This dashboard provides comprehensive analysis of clean energy projects for Con Edison's investment portfolio:
        
        **1. Data Collection**
        - Projects are sourced from venture capital databases (OpenVC, FindFunding.vc)
        - Focus on clean energy, climate tech, and sustainability companies
        - Extraction of company information, funding details, and descriptions
        
        **2. AI-Powered Analysis**
        - Google AI (Gemini-1.5-flash) analyzes each project
        - Evaluates market opportunity, competitive landscape, and strategic fit
        - Generates alignment scores (0-100) based on Con Edison's investment criteria
        
        **3. Investment Criteria**
        - Market size and growth potential
        - Technology readiness and scalability
        - Competitive advantage and differentiation
        - Regulatory environment and compliance
        - Team experience and track record
        - Exit strategy and return potential
        
        **4. Scoring Methodology**
        - **High Alignment (80-100):** Strong strategic fit, high potential
        - **Medium Alignment (50-79):** Moderate fit, requires further evaluation
        - **Low Alignment (0-49):** Limited strategic value or high risk
        """)
    
    def run(self):
        """Run the main dashboard."""
        self.render_header()
        
        # Create tabs for different views
        tab1, tab2, tab3 = st.tabs(["📊 Overview", "🔍 Project Analysis", "📋 Methodology"])
        
        with tab1:
            self.render_overview_metrics()
            self.render_alignment_distribution()
            self.render_funding_stage_analysis()
        
        with tab2:
            self.render_project_selector()
        
        with tab3:
            self.render_methodology()

def main():
    """Main function to run the dashboard."""
    try:
        dashboard = CleanEnergyInvestmentDashboard()
        dashboard.run()
        
    except Exception as e:
        st.error(f"Error running dashboard: {e}")

if __name__ == "__main__":
    main() 