from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("", views.index, name="index"),
    path("topic/<int:pk>/", views.topic_detail, name="topic_detail"),
    path("topic/<int:pk>/quiz/", views.quiz_view, name="topic_quiz"),
    path("topic/<int:pk>/quiz/submit/", views.submit_quiz, name="submit_quiz"),
    path("partials/sidebar/", views.sidebar_partial, name="sidebar_partial"),
    path("api/execute/", views.execute_code, name="execute_code"),
    path("my-imports/", views.my_imports, name="my_imports"),
    path("import/", views.import_document, name="import_document"),
]
