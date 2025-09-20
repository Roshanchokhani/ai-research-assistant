from django.db import models
from django.utils import timezone
import uuid

class ResearchSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    query = models.TextField()
    status = models.CharField(max_length=20, default='pending')
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    final_report = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Research: {self.query[:50]}"

class Source(models.Model):
    session = models.ForeignKey(ResearchSession, on_delete=models.CASCADE, related_name='sources')
    url = models.URLField()
    title = models.CharField(max_length=500, blank=True)
    content = models.TextField()
    summary = models.TextField(blank=True)
    scraped_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        unique_together = ['session', 'url']
    
    def __str__(self):
        return f"Source: {self.title or self.url}"

class ResearchInsight(models.Model):
    INSIGHT_TYPES = [
        ('key_finding', 'Key Finding'),
        ('contradiction', 'Contradiction'),
        ('pattern', 'Pattern'),
        ('trend', 'Trend'),
        ('gap', 'Research Gap'),
    ]
    
    session = models.ForeignKey(ResearchSession, on_delete=models.CASCADE, related_name='insights')
    insight_type = models.CharField(max_length=50, choices=INSIGHT_TYPES)
    content = models.TextField()
    sources = models.ManyToManyField(Source, related_name='insights')
    confidence_score = models.FloatField(default=0.0)
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-confidence_score', '-created_at']
    
    def __str__(self):
        return f"Insight: {self.insight_type} - {self.content[:50]}"
