from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Task(models.Model):
    title = models.CharField(
        max_length=255, unique=True
    )  # Make title unique for easier lookups
    due_date = models.DateField(null=True, blank=True)
    estimated_hours = models.IntegerField()
    importance = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)]
    )  # 1–10 scale

    # Self-referencing many-to-many to represent dependencies
    dependencies = models.ManyToManyField(
        "self", symmetrical=False, blank=True, related_name="dependents"
    )

    # Analysis results fields
    priority_score = models.FloatField(null=True, blank=True)
    explanation = models.TextField(blank=True)
    cycle_penalty = models.BooleanField(default=False)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
