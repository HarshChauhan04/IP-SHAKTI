from django.db import models

class ClassificationQuery(models.Model):
    query_text = models.TextField()
    detected_category = models.CharField(max_length=50)
    explanation = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.detected_category}: {self.query_text[:30]}"
