from rest_framework import serializers
from .models import Task


class TaskInputSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255, min_length=1, allow_blank=False)
    due_date = serializers.DateField(required=False, allow_null=True)
    estimated_hours = serializers.IntegerField(min_value=0, default=1, required=False)
    importance = serializers.IntegerField(
        min_value=1, max_value=10, default=5, required=False
    )
    dependencies = serializers.ListField(
        child=serializers.CharField(), default=list, allow_empty=True, required=False
    )

    def validate_title(self, value):
        """Ensure title is not just whitespace."""
        if not value or not value.strip():
            raise serializers.ValidationError(
                "Title cannot be empty or whitespace only."
            )
        return value.strip()

    def validate_estimated_hours(self, value):
        """Ensure estimated hours is reasonable."""
        if value < 0:
            raise serializers.ValidationError("Estimated hours cannot be negative.")
        return value if value > 0 else 1

    def validate_dependencies(self, value):
        """Handle null dependencies and ensure valid list."""
        if value is None:
            return []
        return value


class WeightsSerializer(serializers.Serializer):
    urgency = serializers.FloatField(default=0.4, min_value=0, max_value=1)
    importance = serializers.FloatField(default=0.3, min_value=0, max_value=1)
    effort = serializers.FloatField(default=0.15, min_value=0, max_value=1)
    dependencies = serializers.FloatField(default=0.15, min_value=0, max_value=1)


class AnalysisRequestSerializer(serializers.Serializer):
    tasks = TaskInputSerializer(many=True)
    weights = WeightsSerializer(
        default={
            "urgency": 0.4,
            "importance": 0.3,
            "effort": 0.15,
            "dependencies": 0.15,
        }
    )


class PriorityTaskSerializer(serializers.Serializer):
    title = serializers.CharField()
    due_date = serializers.DateField(allow_null=True)
    estimated_hours = serializers.IntegerField()
    importance = serializers.IntegerField()
    dependencies = serializers.ListField(child=serializers.CharField())
    score = serializers.FloatField()
    explanation = serializers.CharField()
    cycle_penalty = serializers.BooleanField(default=False)


class TaskSerializer(serializers.ModelSerializer):
    dependencies = serializers.SerializerMethodField()
    score = serializers.FloatField(source='priority_score', read_only=True)

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'due_date', 'estimated_hours', 'importance',
            'dependencies', 'priority_score', 'explanation', 'cycle_penalty',
            'score', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_dependencies(self, obj):
        """Return list of dependency titles."""
        return [dep.title for dep in obj.dependencies.all()]

    def create(self, validated_data):
        """Create task and handle dependencies."""
        # Dependencies will be handled separately after task creation
        task = Task.objects.create(**validated_data)
        return task
