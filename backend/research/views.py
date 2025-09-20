from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse
from .research_engine import ResearchEngine
from .models import ResearchSession
import logging
import json

logger = logging.getLogger(__name__)

@api_view(['POST'])
def start_research(request):
    """
    Start a new research session
    POST /api/research/start/
    Body: {"query": "your research question", "num_sources": 5}
    """
    try:
        data = json.loads(request.body)
        query = data.get('query', '').strip()
        num_sources = data.get('num_sources', 5)
        
        if not query:
            return Response(
                {'error': 'Query is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate num_sources
        if not isinstance(num_sources, int) or num_sources < 3 or num_sources > 5:
            num_sources = 5
        
        # Initialize research engine and start research
        engine = ResearchEngine()
        session = engine.conduct_research(query, num_sources)
        
        return Response({
            'session_id': str(session.id),
            'query': session.query,
            'status': session.status,
            'message': 'Research started successfully'
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        logger.error(f"Error starting research: {e}")
        return Response(
            {'error': 'Failed to start research'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
def get_research_status(request, session_id):
    """
    Get the status of a research session
    GET /api/research/status/{session_id}/
    """
    try:
        session = ResearchSession.objects.get(id=session_id)
        
        return Response({
            'session_id': str(session.id),
            'query': session.query,
            'status': session.status,
            'created_at': session.created_at,
            'updated_at': session.updated_at,
            'sources_count': session.sources.count(),
            'insights_count': session.insights.count()
        })
        
    except ResearchSession.DoesNotExist:
        return Response(
            {'error': 'Research session not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Error getting research status: {e}")
        return Response(
            {'error': 'Failed to get research status'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
def get_research_results(request, session_id):
    """
    Get complete research results
    GET /api/research/results/{session_id}/
    """
    try:
        engine = ResearchEngine()
        results = engine.get_research_results(session_id)
        
        if 'error' in results:
            return Response(results, status=status.HTTP_404_NOT_FOUND)
        
        return Response(results)
        
    except Exception as e:
        logger.error(f"Error getting research results: {e}")
        return Response(
            {'error': 'Failed to get research results'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
def list_research_sessions(request):
    """
    List all research sessions (most recent first)
    GET /api/research/sessions/?limit=10
    """
    try:
        limit = int(request.GET.get('limit', 10))
        limit = min(limit, 50)  # Max 50 sessions
        
        sessions = ResearchSession.objects.all()[:limit]
        
        sessions_data = []
        for session in sessions:
            sessions_data.append({
                'session_id': str(session.id),
                'query': session.query,
                'status': session.status,
                'created_at': session.created_at,
                'sources_count': session.sources.count(),
                'insights_count': session.insights.count()
            })
        
        return Response({
            'sessions': sessions_data,
            'count': len(sessions_data)
        })
        
    except Exception as e:
        logger.error(f"Error listing research sessions: {e}")
        return Response(
            {'error': 'Failed to list research sessions'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['DELETE'])
def delete_research_session(request, session_id):
    """
    Delete a research session and all its data
    DELETE /api/research/sessions/{session_id}/
    """
    try:
        session = ResearchSession.objects.get(id=session_id)
        session.delete()
        
        return Response({
            'message': 'Research session deleted successfully'
        }, status=status.HTTP_200_OK)
        
    except ResearchSession.DoesNotExist:
        return Response(
            {'error': 'Research session not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Error deleting research session: {e}")
        return Response(
            {'error': 'Failed to delete research session'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
def health_check(request):
    """
    Simple health check endpoint
    GET /api/health/
    """
    return Response({
        'status': 'healthy',
        'service': 'AI Research Assistant API',
        'version': '1.0.0'
    })
