from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("", views.index, name="index"),
    path("search/", views.search_view, name="search"),
    path("collaboration/", views.collaboration_view, name="collaboration"),
    path("collaboration/share/<int:document_id>/", views.share_document_view, name="share_document"),
    path(
        "collaboration/visibility/<int:document_id>/",
        views.toggle_document_visibility_view,
        name="toggle_document_visibility",
    ),
    path("imports/", views.import_documents_view, name="import_documents"),
    path("collections/", views.collections_view, name="collections"),
    path("collections/create/", views.create_collection_view, name="create_collection"),
    path("collections/<int:collection_id>/delete/", views.delete_collection_view, name="delete_collection"),
    path("topic/<int:pk>/", views.topic_detail, name="topic_detail"),
    path("topic/<int:pk>/notes/add/", views.add_note_view, name="add_note"),
    path("notes/<int:note_id>/update/", views.update_note_view, name="update_note"),
    path("notes/<int:note_id>/delete/", views.delete_note_view, name="delete_note"),
    path("topic/<int:pk>/quiz/", views.quiz_view, name="topic_quiz"),
    path("topic/<int:pk>/quiz/submit/", views.submit_quiz, name="submit_quiz"),
    path("partials/sidebar/", views.sidebar_partial, name="sidebar_partial"),
    path("api/execute/", views.execute_code, name="execute_code"),
    path("api/ai/summarize/", views.ai_summarize_notes_view, name="ai_summarize_notes"),
    path("api/ai/explain/", views.ai_explain_content_view, name="ai_explain_content"),
    path("api/ai/qa/", views.ai_generate_qa_view, name="ai_generate_qa"),
]
