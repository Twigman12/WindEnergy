#!/usr/bin/env python3
"""
Test script to verify Google AI integration
"""

import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_google_ai():
    """Test Google AI API connection and basic functionality."""
    try:
        # Get API key
        api_key = os.getenv('GOOGLE_AI_API_KEY')
        if not api_key:
            print("❌ GOOGLE_AI_API_KEY not found in environment variables")
            print("Please create a .env file with: GOOGLE_AI_API_KEY=your_api_key_here")
            return False
        
        # Configure Google AI
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Test simple prompt
        prompt = "Hello, can you respond with 'Google AI is working!'"
        response = model.generate_content(prompt)
        
        if response.text:
            print("✅ Google AI integration is working!")
            print(f"Response: {response.text}")
            return True
        else:
            print("❌ Empty response from Google AI API")
            return False
            
    except Exception as e:
        print(f"❌ Error testing Google AI: {e}")
        return False

if __name__ == "__main__":
    print("Testing Google AI integration...")
    success = test_google_ai()
    if success:
        print("\n🎉 Google AI is ready to use!")
    else:
        print("\n⚠️  Please check your API key and try again.") 