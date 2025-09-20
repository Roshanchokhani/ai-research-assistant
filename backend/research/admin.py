from django.contrib import admin
from .models import ResearchSession, Source, ResearchInsight

@admin.register(ResearchSession)
class ResearchSessionAdmin(admin.ModelAdmin):
    list_display = ('query', 'status', 'created_at', 'source_count')
    list_filter = ('status', 'created_at')
    search_fields = ('query',)
    readonly_fields = ('id', 'created_at', 'updated_at')
    
    def source_count(self, obj):
        return obj.sources.count()
    source_count.short_description = 'Sources'

@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ('title', 'url', 'session', 'scraped_at')
    list_filter = ('scraped_at',)
    search_fields = ('title', 'url')
    readonly_fields = ('scraped_at',)

@admin.register(ResearchInsight)
class ResearchInsightAdmin(admin.ModelAdmin):
    list_display = ('insight_type', 'confidence_score', 'session', 'created_at')
    list_filter = ('insight_type', 'confidence_score', 'created_at')
    search_fields = ('content',)
