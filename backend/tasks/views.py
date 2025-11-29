import json

from rest_framework import status
from rest_framework.exceptions import ParseError
from rest_framework.response import Response
from rest_framework.views import APIView

from .scoring import calculate_priority
from .serializers import AnalysisRequestSerializer, PriorityTaskSerializer


class AnalyzeAPIView(APIView):
    def post(self, request):
        try:
            serializer = AnalysisRequestSerializer(data=request.data)
            if serializer.is_valid():
                tasks = serializer.validated_data["tasks"]
                weights = serializer.validated_data.get("weights")

                # Handle empty tasks list
                if not tasks:
                    return Response([])

                prioritized = calculate_priority(tasks, weights)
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
        tasks_json = request.query_params.get("tasks")
        if not tasks_json:
            return Response(
                {"error": "Missing 'tasks' query parameter"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            tasks = json.loads(tasks_json)

            # Validate that tasks is a list
            if not isinstance(tasks, list):
                return Response(
                    {"error": "'tasks' parameter must be a JSON array"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Handle empty tasks
            if not tasks:
                return Response(
                    {
                        "top_tasks": [],
                        "message": "No tasks provided.",
                    }
                )

            prioritized = calculate_priority(tasks)
            top_3 = prioritized[:3]
            recommendations = [
                {"task": t, "reason": t["explanation"], "score": t["score"]}
                for t in top_3
            ]
            return Response(
                {
                    "top_tasks": recommendations,
                    "message": "Top 3 tasks to work on today based on priority algorithm.",
                }
            )
        except json.JSONDecodeError as e:
            return Response(
                {"error": "Invalid JSON in 'tasks' query parameter", "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as e:
            return Response(
                {"error": "Internal server error", "detail": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
