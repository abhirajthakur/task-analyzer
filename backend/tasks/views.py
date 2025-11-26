from django.http import HttpResponse
from django.shortcuts import render

# Create your views here.
def analyze_task(request):
    return HttpResponse(content='analyze task called')

def suggest_tasks(request):
    return  HttpResponse(content='suggest task called')
