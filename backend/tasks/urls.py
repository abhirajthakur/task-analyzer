from django.urls import path
from . import views

# URLConf
urlpatterns = [
    path('analyze/', views.analyze_task),
    path('suggest/', views.suggest_tasks),
]
