from django.db import transaction
from rest_framework import status
from rest_framework.exceptions import ParseError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Task
from .scoring import calculate_priority
from .serializers import (
    AnalysisRequestSerializer,
    PriorityTaskSerializer,
)


class AnalyzeAPIView(APIView):
    def post(self, request):
        try:
            serializer = AnalysisRequestSerializer(data=request.data)
            if serializer.is_valid():
                tasks_data = serializer.validated_data["tasks"]
                weights = serializer.validated_data.get("weights")

                # Handle empty tasks list
                if not tasks_data:
                    return Response([])

                # Calculate priorities first
                prioritized = calculate_priority(tasks_data, weights)

                # Store tasks in database with their calculated scores
                with transaction.atomic():
                    # Clear existing tasks to avoid conflicts
                    Task.objects.all().delete()

                    # Create tasks with their analysis results
                    created_tasks = []
                    task_objects = {}

                    # First pass: create all tasks without dependencies
                    for task_result in prioritized:
                        task_obj = Task.objects.create(
                            title=task_result["title"],
                            due_date=task_result["due_date"],
                            estimated_hours=task_result["estimated_hours"],
                            importance=task_result["importance"],
                            priority_score=task_result["score"],
                            explanation=task_result["explanation"],
                            cycle_penalty=task_result["cycle_penalty"],
                        )
                        task_objects[task_result["title"]] = task_obj
                        created_tasks.append(task_obj)

                    # Second pass: set up dependencies
                    for task_result in prioritized:
                        task_obj = task_objects[task_result["title"]]
                        for dep_title in task_result["dependencies"]:
                            if dep_title in task_objects:
                                task_obj.dependencies.add(task_objects[dep_title])

                return Response([PriorityTaskSerializer(p).data for p in prioritized])
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except ParseError as e:
            return Response(
                {"error": "Invalid JSON format", "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as e:
            return Response(
                {"error": "Internal server error", "detail": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class SuggestAPIView(APIView):
    def get(self, request):
        try:
            # Get tasks from database ordered by priority score
            tasks = Task.objects.filter(priority_score__isnull=False).order_by(
                "-priority_score"
            )

            # Handle empty tasks
            if not tasks.exists():
                return Response(
                    {
                        "top_tasks": [],
                        "message": "No analyzed tasks found. Please analyze tasks first.",
                    }
                )

            # Get top 3 tasks
            top_3_tasks = tasks[:3]
            recommendations = []

            for task in top_3_tasks:
                task_data = {
                    "title": task.title,
                    "due_date": task.due_date,
                    "estimated_hours": task.estimated_hours,
                    "importance": task.importance,
                    "dependencies": [dep.title for dep in task.dependencies.all()],
                    "score": task.priority_score,
                    "explanation": task.explanation,
                    "cycle_penalty": task.cycle_penalty,
                }
                recommendations.append(
                    {
                        "task": task_data,
                        "reason": task.explanation,
                        "score": task.priority_score,
                    }
                )

            return Response(
                {
                    "top_tasks": recommendations,
                    "message": "Top 3 tasks to work on today based on priority algorithm.",
                }
            )
        except Exception as e:
            return Response(
                {"error": "Internal server error", "detail": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
