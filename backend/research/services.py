from groq import Groq
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class GroqService:
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = "llama-3.3-70b-versatile"  # Latest Llama 3.3 70B versatile model
    
    def summarize_content(self, content, max_length=500):
        """
        Summarize web content into key points
        """
        prompt = f"""
        Summarize the following content into key points. Focus on factual information and main insights.
        Keep the summary under {max_length} characters and use bullet points.
        
        Content:
        {content[:4000]}  # Limit input to avoid token limits
        """
        
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are a research assistant that creates concise, factual summaries."},
                    {"role": "user", "content": prompt}
                ],
                model=self.model,
                max_tokens=200,
                temperature=0.3
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error summarizing content: {e}")
            return "Summary generation failed."
    
    def extract_insights(self, summaries, query):
        """
        Extract key insights from multiple source summaries
        """
        combined_summaries = "\n\n".join(summaries)
        
        prompt = f"""
        Based on these research summaries about "{query}", identify key insights, patterns, and important findings.
        
        Summaries:
        {combined_summaries}
        
        Please provide:
        1. Key findings (most important facts)
        2. Patterns or trends you notice
        3. Any contradictions between sources
        4. Research gaps or areas needing more investigation
        
        Format each insight clearly and indicate which type it is.
        """
        
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are an expert research analyst who identifies patterns and insights from multiple sources."},
                    {"role": "user", "content": prompt}
                ],
                model=self.model,
                max_tokens=800,
                temperature=0.4
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error extracting insights: {e}")
            return "Insight extraction failed."
    
    def synthesize_report(self, query, sources_data, insights):
        """
        Create a comprehensive research report
        """
        prompt = f"""
        Create a comprehensive research report on: "{query}"
        
        Available Sources: {len(sources_data)} sources analyzed
        
        Key Insights:
        {insights}
        
        Please create a well-structured report with:
        1. Executive Summary
        2. Key Findings
        3. Detailed Analysis
        4. Conclusions and Implications
        5. Areas for Further Research
        
        Make it professional and cite general source patterns (e.g., "multiple sources indicate...", "research shows...").
        """
        
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are a professional research analyst creating comprehensive reports."},
                    {"role": "user", "content": prompt}
                ],
                model=self.model,
                max_tokens=1500,
                temperature=0.5
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error synthesizing report: {e}")
            return "Report generation failed."
    
    def classify_insight_type(self, insight_text):
        """
        Classify the type of insight using LLM
        """
        prompt = f"""
        Classify this research insight into one of these categories:
        - key_finding: Important factual discovery
        - contradiction: Conflicting information between sources  
        - pattern: Recurring trend or pattern
        - trend: Temporal or directional change
        - gap: Missing information or research need
        
        Insight: {insight_text[:500]}
        
        Return only the category name.
        """
        
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You classify research insights into predefined categories."},
                    {"role": "user", "content": prompt}
                ],
                model=self.model,
                max_tokens=10,
                temperature=0.1
            )
            classification = response.choices[0].message.content.strip().lower()
            
            # Validate classification
            valid_types = ['key_finding', 'contradiction', 'pattern', 'trend', 'gap']
            return classification if classification in valid_types else 'key_finding'
        except Exception as e:
            logger.error(f"Error classifying insight: {e}")
            return 'key_finding'