from django.urls import path
from . import views

app_name = 'classification'

urlpatterns = [
    path('classify/', views.slider_view, name='slider'),
    path('api/classify/', views.api_classify, name='api_classify'),
]
