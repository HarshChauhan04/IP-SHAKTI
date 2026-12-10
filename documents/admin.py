from django.contrib import admin
from .models import Document, Chunk

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'regime', 'jurisdiction', 'effective_from', 'effective_to')
    list_filter = ('regime', 'jurisdiction')
    search_fields = ('title',)

@admin.register(Chunk)
class ChunkAdmin(admin.ModelAdmin):
    list_display = ('document', 'section_ref', 'page')
    search_fields = ('section_ref', 'text')
