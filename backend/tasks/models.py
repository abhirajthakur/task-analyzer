from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Task(models.Model):
    title = models.CharField(max_length=255)
    due_date = models.DateField(null=True, blank=True)
    estimated_hours = models.IntegerField()
    importance = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)]
    )  # 1–10 scale

    # Self-referencing many-to-many to represent dependencies
    dependencies = models.ManyToManyField(
        "self", symmetrical=False, blank=True, related_name="dependents"
    )

    created_at = models.DateTimeField(auto_now_add=True)
