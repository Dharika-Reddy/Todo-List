from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

PRIORITY_CHOICES = (
    ('Low', 'Low'),
    ('Medium', 'Medium'),
    ('High', 'High'),
)

RECUR_CHOICES = (
    ('None', 'None'),
    ('Daily', 'Daily'),
    ('Weekly', 'Weekly'),
    ('Monthly', 'Monthly'),
)

class Task(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateField(null=True, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='Medium')
    recurrence = models.CharField(max_length=10, choices=RECUR_CHOICES, default='None')
    subtasks = models.TextField(blank=True, help_text="Comma-separated subtasks")

    def is_overdue(self):
        if self.due_date and not self.completed:
            return timezone.now().date() > self.due_date
        return False

    def __str__(self):
        return self.title

