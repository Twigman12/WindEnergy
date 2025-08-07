#!/usr/bin/env python3
"""
Test rate-limited analyzer
"""

import os
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_rate_limited_analyzer():
    """Test the rate-limited analyzer with a small batch."""
    try:
        from analyzer import ConEdisonStrategicAnalyzer
        
        # Set API key
        os.environ['GOOGLE_AI_API_KEY'] = 'AIzaSyDQG5pqzdQkgFLiNr5mv9i50uMGrqxGOZs'
        
        # Initialize analyzer
        analyzer = ConEdisonStrategicAnalyzer()
        
        # Test articles
        test_articles = [
            {
                'title': 'Grid Modernization Investment Opportunity',
                'content': 'New smart grid technology for improving grid reliability and reducing peak load demands.',
                'source': 'Energy Weekly',
                'date': '2024-01-15'
            },
            {
                'title': 'Energy Storage Solutions for NYC',
                'content': 'Battery storage systems designed for urban deployment to support renewable integration.',
                'source': 'Tech Review',
                'date': '2024-01-16'
            },
            {
                'title': 'Microgrid Development Project',
                'content': 'Community microgrid project in Brooklyn to enhance local grid resilience.',
                'source': 'Local News',
                'date': '2024-01-17'
            }
        ]
        
        print("🚀 Testing Rate-Limited Analyzer")
        print("=" * 50)
        
        for i, article in enumerate(test_articles, 1):
            print(f"\n📝 Analyzing article {i}/{len(test_articles)}: {article['title']}")
            
            start_time = time.time()
            analysis = analyzer.analyze_article(article)
            end_time = time.time()
            
            print(f"⏱️  Analysis time: {end_time - start_time:.2f} seconds")
            print(f"🏷️  Thesis: {analysis.get('investment_thesis_tag', 'N/A')}")
            print(f"📊 Grid Impact: {analysis.get('grid_impact_score', 'N/A')}/10")
            print(f"💰 Regulated Asset: {analysis.get('regulated_asset_potential', 'N/A')}")
            print(f"🎯 Priority: {analysis.get('strategic_priority', 'N/A')}")
            
            # Rate limiting pause between articles
            if i < len(test_articles):
                print("⏳ Waiting for rate limit...")
                time.sleep(8)  # Conservative pause
        
        print("\n✅ Rate-limited analysis complete!")
        print("📈 All articles processed successfully within API limits")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_rate_limited_analyzer() 