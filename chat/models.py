from django.db import models
import uuid

class Conversation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_key = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Conversation {str(self.id)[:8]}"


class Message(models.Model):
    CONFIDENCE_CHOICES = [
        ('HIGH', 'High Confidence'),
        ('MEDIUM', 'Medium Confidence'),
        ('LOW', 'Low Confidence'),
    ]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    query = models.TextField()
    assumed_category = models.CharField(max_length=50, default='CLASSICAL')
    answer = models.TextField()
    confidence = models.CharField(max_length=10, choices=CONFIDENCE_CHOICES, default='MEDIUM')
    cited_chunk_ids = models.JSONField(default=list, blank=True)
    is_abstained = models.BooleanField(default=False)
    abstention_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message ({self.assumed_category}): {self.query[:40]}"


class Feedback(models.Model):
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='feedbacks')
    is_accurate = models.BooleanField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback for msg {self.message_id}: {'Helpful' if self.is_accurate else 'Unhelpful'}"
