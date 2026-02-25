from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("", views.index, name="index"),
    path("topic/<int:pk>/", views.topic_detail, name="topic_detail"),
    path("partials/sidebar/", views.sidebar_partial, name="sidebar_partial"),
    path("api/execute/", views.execute_code, name="execute_code"),
]
