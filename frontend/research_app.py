import streamlit as st
import requests
import json
import time
import pandas as pd
from datetime import datetime
import plotly.express as px

# Configuration
API_BASE_URL = "http://localhost:8000/api/research"

# Page configuration
st.set_page_config(
    page_title="AI Research Assistant",
    page_icon="🔍",
    layout="wide"
)

def check_api_health():
    """Check if the Django API is accessible"""
    try:
        response = requests.get(f"{API_BASE_URL}/health/", timeout=5)
        return response.status_code == 200
    except:
        return False

def start_research(query, num_sources=5):
    """Start a new research session"""
    try:
        payload = {
            "query": query,
            "num_sources": num_sources
        }
        response = requests.post(
            f"{API_BASE_URL}/start/", 
            json=payload,
            timeout=30
        )
        
        if response.status_code == 201:
            return response.json()
        else:
            st.error(f"Error starting research: {response.json().get('error', 'Unknown error')}")
            return None
    except Exception as e:
        st.error(f"Failed to connect to API: {str(e)}")
        return None

def get_research_status(session_id):
    """Get research status"""
    try:
        response = requests.get(f"{API_BASE_URL}/status/{session_id}/")
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

def get_research_results(session_id):
    """Get complete research results"""
    try:
        response = requests.get(f"{API_BASE_URL}/results/{session_id}/")
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

def list_research_sessions():
    """List all research sessions"""
    try:
        response = requests.get(f"{API_BASE_URL}/sessions/")
        if response.status_code == 200:
            return response.json().get('sessions', [])
        return []
    except:
        return []

def delete_research_session(session_id):
    """Delete a research session"""
    try:
        response = requests.delete(f"{API_BASE_URL}/sessions/{session_id}/")
        return response.status_code == 200
    except:
        return False

def main():
    # Header
    st.title("🔍 AI Research Assistant")
    st.markdown("*Automated research with AI-powered analysis and synthesis*")
    
    # Check API health
    if not check_api_health():
        st.error("❌ Cannot connect to the Django API. Please ensure the backend server is running on port 8000.")
        st.info("Run this command in the backend directory: `python manage.py runserver`")
        return
    
    st.success("✅ Connected to AI Research API")
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Choose a page", ["New Research", "Research History", "About"])
    
    if page == "New Research":
        new_research_page()
    elif page == "Research History":
        research_history_page()
    elif page == "About":
        about_page()

def new_research_page():
    st.header("🚀 Start New Research")
    
    # Research form
    with st.form("research_form"):
        query = st.text_area(
            "What would you like to research?",
            placeholder="e.g., Impact of artificial intelligence on healthcare, Latest trends in renewable energy, etc.",
            height=100
        )
        
        col1, col2 = st.columns(2)
        with col1:
            num_sources = st.slider("Number of sources to analyze", 3, 5, 5)
        with col2:
            st.write("**Estimated time:** 2-5 minutes")
        
        submitted = st.form_submit_button("🔍 Start Research", type="primary")
        
        if submitted:
            if not query.strip():
                st.error("Please enter a research query")
                return
            
            with st.spinner("Starting research..."):
                result = start_research(query, num_sources)
                
                if result:
                    session_id = result['session_id']
                    st.session_state['current_session'] = session_id
                    st.success(f"Research started! Session ID: {session_id}")
    
    # Monitor research progress outside the form
    if 'current_session' in st.session_state:
        monitor_research_progress(st.session_state['current_session'])

def monitor_research_progress(session_id):
    """Monitor and display research progress"""
    st.subheader("📊 Research Progress")
    
    # Create placeholders for dynamic updates
    status_placeholder = st.empty()
    progress_placeholder = st.empty()
    results_placeholder = st.empty()
    
    max_attempts = 60  # 5 minutes max
    attempt = 0
    
    while attempt < max_attempts:
        status_data = get_research_status(session_id)
        
        if not status_data:
            status_placeholder.error("Failed to get research status")
            break
        
        status = status_data['status']
        
        with status_placeholder.container():
            if status == 'processing':
                st.info(f"🔄 Research in progress... ({status_data.get('sources_count', 0)} sources collected)")
            elif status == 'completed':
                st.success("✅ Research completed!")
                break
            elif status == 'failed':
                st.error("❌ Research failed")
                break
            else:
                st.info(f"Status: {status}")
        
        # Update progress bar
        if status == 'processing':
            sources_count = status_data.get('sources_count', 0)
            insights_count = status_data.get('insights_count', 0)
            progress = min((sources_count * 20 + insights_count * 10) / 100, 0.9)
            progress_placeholder.progress(progress)
        
        if status in ['completed', 'failed']:
            break
        
        time.sleep(5)
        attempt += 1
    
    # Display results if completed
    if status == 'completed':
        progress_placeholder.progress(1.0)
        display_research_results(session_id, results_placeholder)

def display_research_results(session_id, placeholder):
    """Display complete research results"""
    results = get_research_results(session_id)
    
    if not results:
        placeholder.error("Failed to load research results")
        return
    
    with placeholder.container():
        st.subheader("📋 Research Results")
        
        # Research summary
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Sources Analyzed", len(results.get('sources', [])))
        with col2:
            st.metric("Insights Generated", len(results.get('insights', [])))
        with col3:
            st.metric("Research Query", results.get('query', 'N/A')[:20] + "...")
        
        # Final report
        if results.get('final_report'):
            st.subheader("📖 Research Report")
            st.markdown(results['final_report'])
        
        # Sources section
        if results.get('sources'):
            st.subheader("📚 Sources")
            for i, source in enumerate(results['sources'], 1):
                with st.expander(f"Source {i}: {source.get('title', 'Untitled')}"):
                    st.write(f"**URL:** {source.get('url', 'N/A')}")
                    st.write(f"**Summary:** {source.get('summary', 'No summary available')}")
        
        # Insights section
        if results.get('insights'):
            st.subheader("💡 Key Insights")
            
            # Group insights by type
            insights_by_type = {}
            for insight in results['insights']:
                insight_type = insight.get('type', 'other')
                if insight_type not in insights_by_type:
                    insights_by_type[insight_type] = []
                insights_by_type[insight_type].append(insight)
            
            # Display insights by category
            for insight_type, insights in insights_by_type.items():
                st.write(f"**{insight_type.replace('_', ' ').title()}:**")
                for insight in insights:
                    confidence = insight.get('confidence', 0)
                    confidence_color = "🟢" if confidence > 0.7 else "🟡" if confidence > 0.4 else "🔴"
                    st.write(f"{confidence_color} {insight.get('content', 'No content')}")
                st.write("")
        
        # Download option
        report_text = format_report_for_download(results)
        st.download_button(
            label="📥 Download Research Report",
            data=report_text,
            file_name=f"research_report_{session_id[:8]}.txt",
            mime="text/plain"
        )

def research_history_page():
    st.header("📈 Research History")
    
    sessions = list_research_sessions()
    
    if not sessions:
        st.info("No research sessions found. Start your first research!")
        return
    
    # Display sessions
    for session in sessions:
        with st.expander(f"🔍 {session['query'][:60]}... ({session['status']})"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.write(f"**Created:** {session['created_at'][:19]}")
                st.write(f"**Status:** {session['status']}")
            
            with col2:
                st.write(f"**Sources:** {session['sources_count']}")
                st.write(f"**Insights:** {session['insights_count']}")
            
            with col3:
                if st.button(f"View Results", key=f"view_{session['session_id']}"):
                    st.session_state['viewing_session'] = session['session_id']
                
                if st.button(f"🗑️ Delete", key=f"delete_{session['session_id']}"):
                    if delete_research_session(session['session_id']):
                        st.success("Session deleted!")
                        st.rerun()
                    else:
                        st.error("Failed to delete session")
    
    # Show selected session results
    if 'viewing_session' in st.session_state:
        st.subheader("Research Results")
        display_research_results(st.session_state['viewing_session'], st)

def about_page():
    st.header("ℹ️ About AI Research Assistant")
    
    st.markdown("""
    ## 🎯 What it does
    
    The AI Research Assistant automatically:
    - 🔍 Searches the web for relevant sources on any topic
    - 📄 Extracts and cleans content from multiple websites
    - 🤖 Summarizes each source using AI (Groq)
    - 🧠 Analyzes patterns and generates insights across sources
    - 📊 Creates comprehensive research reports
    
    ## 🛠️ Technology Stack
    
    - **Backend:** Django REST API
    - **AI/LLM:** Groq API (Llama 3)
    - **Web Scraping:** BeautifulSoup + Requests
    - **Frontend:** Streamlit
    - **Database:** SQLite
    
    ## 📋 Features
    
    - ✅ Automated web research
    - ✅ AI-powered summarization
    - ✅ Cross-source insight generation
    - ✅ Professional research reports
    - ✅ Research history tracking
    - ✅ Source citation and tracking
    
    ## 🚀 How to use
    
    1. Enter your research question
    2. Choose number of sources (3-10)
    3. Wait for AI to analyze sources
    4. Review the generated report and insights
    5. Download or save for later reference
    
    Built for researchers, students, analysts, and anyone who needs comprehensive information quickly!
    """)

def format_report_for_download(results):
    """Format research results for text download"""
    report = f"""
AI RESEARCH REPORT
==================

Query: {results.get('query', 'N/A')}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

EXECUTIVE SUMMARY
================
{results.get('final_report', 'No report available')}

SOURCES ANALYZED ({len(results.get('sources', []))})
================
"""
    
    for i, source in enumerate(results.get('sources', []), 1):
        report += f"""
{i}. {source.get('title', 'Untitled')}
   URL: {source.get('url', 'N/A')}
   Summary: {source.get('summary', 'No summary available')}
"""
    
    report += f"""

KEY INSIGHTS ({len(results.get('insights', []))})
============
"""
    
    for insight in results.get('insights', []):
        confidence = insight.get('confidence', 0)
        report += f"""
• [{insight.get('type', 'other').upper()}] (Confidence: {confidence:.1%})
  {insight.get('content', 'No content')}
"""
    
    return report

if __name__ == "__main__":
    main()