from .models import ResearchSession, Source, ResearchInsight
from .services import GroqService
from .scraping import WebScraper
import logging
from django.utils import timezone

logger = logging.getLogger(__name__)

class ResearchEngine:
    """
    Main orchestrator that coordinates web scraping, AI analysis, and report generation
    """
    
    def __init__(self):
        self.groq_service = GroqService()
        self.web_scraper = WebScraper()
    
    def conduct_research(self, query: str, num_sources: int = 5) -> ResearchSession:
        """
        Complete research pipeline from query to final report
        """
        logger.info(f"Starting research for: {query}")
        
        # Step 1: Create research session
        session = ResearchSession.objects.create(
            query=query,
            status='processing'
        )
        
        try:
            # Step 2: Scrape web sources
            logger.info("Starting web scraping...")
            scraped_data = self.web_scraper.research_topic(query, num_sources)
            
            if not scraped_data:
                session.status = 'failed'
                session.final_report = "No sources could be scraped for this query."
                session.save()
                return session
            
            # Step 3: Save sources and generate summaries
            logger.info(f"Processing {len(scraped_data)} sources...")
            sources = []
            summaries = []
            
            for data in scraped_data:
                # Generate summary using Groq
                summary = self.groq_service.summarize_content(data['content'])
                
                # Save source to database
                source = Source.objects.create(
                    session=session,
                    url=data['url'],
                    title=data['title'],
                    content=data['content'],
                    summary=summary
                )
                sources.append(source)
                summaries.append(summary)
            
            # Step 4: Extract insights from all summaries
            logger.info("Extracting insights...")
            insights_text = self.groq_service.extract_insights(summaries, query)
            
            # Step 5: Parse and save insights
            self._parse_and_save_insights(session, sources, insights_text)
            
            # Step 6: Generate final report
            logger.info("Generating final report...")
            final_report = self.groq_service.synthesize_report(
                query=query,
                sources_data=scraped_data,
                insights=insights_text
            )
            
            # Step 7: Save final results
            session.final_report = final_report
            session.status = 'completed'
            session.save()
            
            logger.info(f"Research completed successfully for: {query}")
            return session
            
        except Exception as e:
            logger.error(f"Research failed for {query}: {e}")
            session.status = 'failed'
            session.final_report = f"Research failed: {str(e)}"
            session.save()
            return session
    
    def _parse_and_save_insights(self, session: ResearchSession, sources: list, insights_text: str):
        """
        Parse the insights text and save individual insights to database
        """
        # Split insights by common patterns
        insight_sections = insights_text.split('\n\n')
        
        for section in insight_sections:
            if len(section.strip()) < 20:  # Skip very short sections
                continue
            
            # Classify insight type using LLM
            insight_type = self.groq_service.classify_insight_type(section)
            
            # Calculate confidence score (simplified)
            confidence_score = self._calculate_confidence(section, len(sources))
            
            # Create insight
            insight = ResearchInsight.objects.create(
                session=session,
                insight_type=insight_type,
                content=section.strip(),
                confidence_score=confidence_score
            )
            
            # Link to relevant sources (all sources for now, could be more sophisticated)
            insight.sources.add(*sources)
    
    def _calculate_confidence(self, insight_text: str, num_sources: int) -> float:
        """
        Calculate confidence score based on text analysis and number of sources
        """
        # Simple confidence calculation
        confidence = 0.5  # Base confidence
        
        # Higher confidence for more sources
        confidence += min(num_sources * 0.1, 0.3)
        
        # Higher confidence for specific language patterns
        confidence_indicators = [
            'multiple sources', 'research shows', 'studies indicate',
            'data reveals', 'evidence suggests', 'consistently'
        ]
        
        for indicator in confidence_indicators:
            if indicator in insight_text.lower():
                confidence += 0.1
        
        # Lower confidence for uncertain language
        uncertainty_indicators = [
            'might', 'possibly', 'unclear', 'limited data',
            'further research needed'
        ]
        
        for indicator in uncertainty_indicators:
            if indicator in insight_text.lower():
                confidence -= 0.1
        
        return max(0.1, min(1.0, confidence))  # Clamp between 0.1 and 1.0
    
    def get_research_results(self, session_id: str) -> dict:
        """
        Get complete research results for a session
        """
        try:
            session = ResearchSession.objects.get(id=session_id)
            
            return {
                'session_id': str(session.id),
                'query': session.query,
                'status': session.status,
                'created_at': session.created_at,
                'final_report': session.final_report,
                'sources': [
                    {
                        'title': source.title,
                        'url': source.url,
                        'summary': source.summary
                    }
                    for source in session.sources.all()
                ],
                'insights': [
                    {
                        'type': insight.insight_type,
                        'content': insight.content,
                        'confidence': insight.confidence_score
                    }
                    for insight in session.insights.all()
                ]
            }
        except ResearchSession.DoesNotExist:
            return {'error': 'Research session not found'}