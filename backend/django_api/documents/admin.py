from django.contrib import admin

from .models import ChatMessage, ChatSession, Document, EmbeddingChunk, Entity, ExtractedText


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("original_filename", "project", "status", "classification_label", "created_at")
    list_filter = ("status", "classification_label")
    search_fields = ("original_filename",)


admin.site.register(ExtractedText)
admin.site.register(Entity)
admin.site.register(EmbeddingChunk)
admin.site.register(ChatSession)
admin.site.register(ChatMessage)
