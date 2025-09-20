from django.urls import path
from . import views

app_name = 'research'

urlpatterns = [
    # Research endpoints
    path('start/', views.start_research, name='start_research'),
    path('status/<uuid:session_id>/', views.get_research_status, name='get_research_status'),
    path('results/<uuid:session_id>/', views.get_research_results, name='get_research_results'),
    
    # Session management
    path('sessions/', views.list_research_sessions, name='list_research_sessions'),
    path('sessions/<uuid:session_id>/', views.delete_research_session, name='delete_research_session'),
    
    # Health check
    path('health/', views.health_check, name='health_check'),
]