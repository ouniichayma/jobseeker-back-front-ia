from django.db import models
from django.contrib.auth.models import User

from django.conf import settings

class ResumeData(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    file_name = models.CharField(max_length=255)
    extracted_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"CV de {self.user or 'inconnu'} - {self.file_name}"

class MatchedJob(models.Model):
    resume = models.ForeignKey(ResumeData, on_delete=models.CASCADE, related_name="matched_jobs")
    title = models.CharField(max_length=255)
    company = models.CharField(max_length=255, blank=True)
    region = models.CharField(max_length=255, blank=True)
    final_score = models.FloatField()
    semantic_score = models.FloatField()
    metadata_bonus = models.FloatField()
    description = models.TextField(blank=True)
    skills = models.TextField(blank=True)

    def __str__(self):
        return f"{self.title} ({self.company})"
