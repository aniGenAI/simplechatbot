from django.db import models
class ChatMessage(models.Model):
    role = models.CharField(max_length=20, choices=(('user', 'User'), ('assistant', 'Assistant')))
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    session_id = models.CharField(max_length=100, db_index=True)

    def __str__(self):
        return f"{self.role}: {self.content[:50]}"

