from django.urls import path
from rest_framework.urlpatterns import format_suffix_patterns
from . import views

# URLConf
urlpatterns = [
    path("analyze/", views.AnalyzeAPIView.as_view()),
    path("suggest/", views.SuggestAPIView.as_view()),
]

urlpatterns = format_suffix_patterns(urlpatterns)
