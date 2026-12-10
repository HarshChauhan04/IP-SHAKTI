from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('ask/', views.ask_view, name='ask'),
    path('evaluate/', views.evaluate_view, name='evaluate'),
    path('api/ask/', views.api_ask, name='api_ask'),
    path('api/feedback/', views.api_feedback, name='api_feedback'),
]
