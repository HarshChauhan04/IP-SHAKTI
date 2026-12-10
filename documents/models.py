from django.db import models
import json

class Document(models.Model):
    REGIME_CHOICES = [
        ('PATENTS', 'Patents Act 1970'),
        ('DRUGS_COSMETICS', 'Drugs & Cosmetics Act 1940'),
        ('BIODIVERSITY', 'Biological Diversity Act 2002/2023'),
        ('TKDL', 'Traditional Knowledge Digital Library'),
        ('GI', 'Geographical Indications Act 1999'),
        ('FSSAI_AAHAR', 'Ayush Aahar Regulations'),
        ('INTL_TREATY', 'International Treaties & Agreements'),
    ]

    JURISDICTION_CHOICES = [
        ('IN', 'India (Domestic)'),
        ('INTL', 'International'),
    ]

    title = models.CharField(max_length=255)
    regime = models.CharField(max_length=50, choices=REGIME_CHOICES)
    jurisdiction = models.CharField(max_length=10, choices=JURISDICTION_CHOICES, default='IN')
    effective_from = models.DateField(help_text="Date law/amendment became effective")
    effective_to = models.DateField(null=True, blank=True, help_text="Date law was repealed or superseded (null if active)")
    source_url = models.URLField(max_length=500, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def is_active(self, as_of_date=None):
        from django.utils import timezone
        target = as_of_date or timezone.now().date()
        if self.effective_from > target:
            return False
        if self.effective_to and self.effective_to < target:
            return False
        return True

    def __str__(self):
        return f"{self.title} ({self.regime})"


class Chunk(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='chunks')
    page = models.IntegerField(default=1)
    section_ref = models.CharField(max_length=100, help_text="e.g. Section 3(p), Rule 158B")
    text = models.TextField()
    embedding_json = models.TextField(help_text="Serialized JSON float vector")

    def get_embedding(self):
        if not self.embedding_json:
            return []
        return json.loads(self.embedding_json)

    def set_embedding(self, vec):
        if hasattr(vec, 'tolist'):
            vec = vec.tolist()
        self.embedding_json = json.dumps(vec)

    def __str__(self):
        return f"{self.document.title} - {self.section_ref} (p.{self.page})"
