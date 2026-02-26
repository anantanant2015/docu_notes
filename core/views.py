from pathlib import Path
import json

from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.core.files.storage import default_storage
from django.core.cache import cache
from django.utils import timezone
from django.db.models import Q, Max
from django.urls import reverse
from django.utils.html import escape
from django.utils.safestring import mark_safe

from .models import Category, Topic, UserProgress
from .models import DocumentCollection, ImportedDocument, Note, DocumentShare
from .parsers import ParserFactory
from .ai_service import AIService
from .forms import NoteForm


def _rate_limit_exceeded(user_id: int, action: str, limit: int = 20, window: int = 60) -> bool:
    key = f"ai-rate:{user_id}:{action}"
    current = cache.get(key, 0)
    if current >= limit:
        return True
    cache.set(key, current + 1, timeout=window)
    return False


def index(request):
    """
    Main landing page - shows welcome page for guests, dashboard for authenticated users.
    """
    if not request.user.is_authenticated:
        return render(request, "core/welcome.html")
    
    # For authenticated users, show the main learning page
    root_categories = Category.get_root_nodes()
    all_topics = Topic.objects.select_related("category").order_by("category__name", "order", "title")
    first_topic = None
    # Try to find a topic to display by default
    try:
        first_topic = Topic.objects.order_by("created_at").first()
    except Exception:
        first_topic = None

    return render(
        request,
        "core/index.html",
        {
            "categories": root_categories,
            "first_topic": first_topic,
            "all_topics": all_topics,
        },
    )


@login_required
def topic_detail(request, pk):
    """Return topic detail; if HTMX request, return partial content only."""
    topic = get_object_or_404(Topic, pk=pk)
    user_progress = None
    note_search = request.GET.get("note_search", "").strip()
    note_type = request.GET.get("note_type", "").strip()

    # Fetch user progress if authenticated
    if request.user.is_authenticated:
        user_progress = UserProgress.objects.filter(
            user=request.user, topic=topic
        ).first()

    notes = topic.notes.select_related("user")
    if request.user.is_authenticated:
        notes = notes.filter(
            Q(user=request.user) | Q(user__isnull=True) | Q(is_shared=True)
        )
    else:
        notes = notes.filter(user__isnull=True)

    if note_search:
        notes = notes.filter(
            Q(title__icontains=note_search)
            | Q(content__icontains=note_search)
            | Q(section_id__icontains=note_search)
        )

    allowed_note_types = {"text", "code", "warning", "tip", "example"}
    if note_type in allowed_note_types:
        notes = notes.filter(note_type=note_type)

    notes = notes.order_by("position", "order", "created_at")
    top_level_notes = notes.filter(parent_note__isnull=True)

    note_form = NoteForm()
    edit_note = None
    edit_note_form = None
    edit_note_id = request.GET.get("edit_note")
    if request.user.is_authenticated and edit_note_id:
        edit_note = Note.objects.filter(pk=edit_note_id, topic=topic, user=request.user).first()
        if edit_note:
            edit_note_form = NoteForm(instance=edit_note)

    context = {
        "topic": topic,
        "user_progress": user_progress,
        "notes": notes,
        "top_level_notes": top_level_notes,
        "note_search": note_search,
        "note_type": note_type,
        "note_form": note_form,
        "edit_note": edit_note,
        "edit_note_form": edit_note_form,
    }

    if (
        request.headers.get("HX-Request") == "true"
        or request.META.get("HTTP_HX_REQUEST") == "true"
    ):
        return render(request, "core/partials/topic_detail.html", context)
    return render(request, "core/topic_detail.html", context)


@login_required
def sidebar_partial(request):
    """Return the sidebar partial (useful for HTMX swaps)."""
    categories = Category.get_root_nodes().order_by("name")
    return render(request, "core/partials/sidebar.html", {"categories": categories})


@login_required
@require_http_methods(["POST"])
def add_note_view(request, pk):
    """Create a user note under the selected topic."""
    topic = get_object_or_404(Topic, pk=pk)
    form = NoteForm(request.POST)

    if form.is_valid():
        note = form.save(commit=False)
        note.topic = topic
        note.user = request.user
        parent_note_id = request.POST.get("parent_note_id")
        if parent_note_id and parent_note_id.isdigit():
            parent_note = Note.objects.filter(
                pk=int(parent_note_id),
                topic=topic,
            ).first()
            note.parent_note = parent_note
        if note.order == 0:
            max_order = (
                Note.objects.filter(topic=topic, user=request.user).aggregate(Max("order")).get("order__max")
                or 0
            )
            note.order = max_order + 1
        note.save()
        messages.success(request, "Note added successfully.")
    else:
        messages.error(request, "Unable to add note. Please check the form fields.")

    return redirect("core:topic_detail", pk=topic.pk)


@login_required
@require_http_methods(["POST"])
def update_note_view(request, note_id):
    """Update an existing user-owned note."""
    note = get_object_or_404(Note, pk=note_id, user=request.user)
    form = NoteForm(request.POST, instance=note)

    if form.is_valid():
        form.save()
        messages.success(request, "Note updated successfully.")
        return redirect("core:topic_detail", pk=note.topic_id)

    messages.error(request, "Unable to update note. Please check the form fields.")
    return redirect(f"{reverse('core:topic_detail', kwargs={'pk': note.topic_id})}?edit_note={note.id}")


@login_required
@require_http_methods(["POST"])
def delete_note_view(request, note_id):
    """Delete an existing user-owned note."""
    note = get_object_or_404(Note, pk=note_id, user=request.user)
    topic_id = note.topic_id
    note.delete()
    messages.info(request, "Note deleted.")
    return redirect("core:topic_detail", pk=topic_id)


@login_required
def import_documents_view(request):
    """Upload documents and import their parsed content into topics."""
    parser_factory = ParserFactory()
    imported_documents = ImportedDocument.objects.filter(user=request.user).order_by(
        "-created_at"
    )[:20]

    if request.method == "POST":
        uploaded_files = request.FILES.getlist("documents")
        collection_name = (
            request.POST.get("collection_name", "My Imports").strip() or "My Imports"
        )

        if not uploaded_files:
            messages.error(request, "Please choose at least one document to upload.")
            return redirect("core:import_documents")

        collection, _ = DocumentCollection.objects.get_or_create(
            user=request.user,
            name=collection_name,
            defaults={"description": f"Imported by {request.user.username}"},
        )

        success_count = 0
        fail_count = 0

        for uploaded_file in uploaded_files:
            extension = Path(uploaded_file.name).suffix.lower()
            file_type = extension.lstrip(".")

            if file_type == "md":
                file_type = "txt"

            if file_type not in {"pdf", "epub", "docx", "txt", "xlsx"}:
                fail_count += 1
                messages.warning(
                    request,
                    f"Skipped unsupported file type: {uploaded_file.name}",
                )
                continue

            timestamp = timezone.now().strftime("%Y%m%d%H%M%S%f")
            relative_path = f"documents/{request.user.id}/{timestamp}_{uploaded_file.name}"
            saved_path = default_storage.save(relative_path, uploaded_file)

            imported_document = ImportedDocument.objects.create(
                collection=collection,
                user=request.user,
                title=Path(uploaded_file.name).stem.replace("_", " ").title(),
                file_path=saved_path,
                file_type=file_type,
                file_size=uploaded_file.size,
                status="processing",
            )

            if file_type == "xlsx":
                imported_document.status = "completed"
                imported_document.metadata = {"note": "XLSX upload saved. Use import_docs command for XLSX parsing."}
                imported_document.save(update_fields=["status", "metadata", "updated_at"])
                success_count += 1
                continue

            try:
                parser = parser_factory.get_parser(extension)
                sections = parser.parse(Path(default_storage.path(saved_path)))

                category_name = Path(uploaded_file.name).stem.replace("_", " ").title()
                category = Category.objects.filter(
                    name=category_name,
                    user=request.user,
                    is_default=False,
                ).first()
                if not category:
                    category = Category.add_root(
                        name=category_name,
                        description=f"Imported from {uploaded_file.name}",
                        user=request.user,
                        is_default=False,
                    )

                for order, section in enumerate(sections, start=1):
                    Topic.objects.update_or_create(
                        category=category,
                        source_document=imported_document,
                        title=section.title[:255],
                        defaults={"content": section.content, "order": order},
                    )

                imported_document.status = "completed"
                imported_document.metadata = {
                    "sections": len(sections),
                    "collection": collection.name,
                }
                imported_document.error_message = ""
                imported_document.save(
                    update_fields=["status", "metadata", "error_message", "updated_at"]
                )
                success_count += 1
            except Exception as exc:
                imported_document.status = "failed"
                imported_document.error_message = str(exc)
                imported_document.save(update_fields=["status", "error_message", "updated_at"])
                fail_count += 1

        if success_count:
            messages.success(
                request,
                f"Imported {success_count} document(s) successfully.",
            )
        if fail_count:
            messages.warning(
                request,
                f"{fail_count} document(s) failed to import. See status below.",
            )

        return redirect("core:import_documents")

    return render(
        request,
        "core/import.html",
        {"imported_documents": imported_documents},
    )


@login_required
def collections_view(request):
    """Display user collections and system default collections."""
    my_collections = (
        DocumentCollection.objects.filter(user=request.user, is_default=False)
        .prefetch_related("documents")
        .order_by("name")
    )
    default_collections = (
        DocumentCollection.objects.filter(is_default=True, user__isnull=True)
        .prefetch_related("documents")
        .order_by("name")
    )

    return render(
        request,
        "core/collections.html",
        {
            "my_collections": my_collections,
            "default_collections": default_collections,
        },
    )


def _tokenize_for_semantic_search(text: str) -> set[str]:
    return {token for token in "".join(ch.lower() if ch.isalnum() else " " for ch in text).split() if token}


def _highlight_query(text: str, query: str) -> str:
    if not text:
        return ""
    if not query:
        return escape(text)

    lowered_query = query.lower()
    escaped_text = escape(text)
    idx = escaped_text.lower().find(lowered_query)
    if idx < 0:
        return escaped_text

    end = idx + len(query)
    highlighted = (
        escaped_text[:idx]
        + "<mark>"
        + escaped_text[idx:end]
        + "</mark>"
        + escaped_text[end:]
    )
    return mark_safe(highlighted)


@login_required
def search_view(request):
    """Search topics and notes with full-text or semantic matching."""
    query = request.GET.get("q", "").strip()
    mode = request.GET.get("mode", "fulltext")
    category_id = request.GET.get("category", "").strip()
    note_type = request.GET.get("note_type", "").strip()

    topics_qs = Topic.objects.select_related("category")
    notes_qs = Note.objects.select_related("topic", "topic__category").filter(
        Q(user=request.user) | Q(user__isnull=True)
    )

    if category_id.isdigit():
        topics_qs = topics_qs.filter(category_id=int(category_id))
        notes_qs = notes_qs.filter(topic__category_id=int(category_id))

    allowed_note_types = {"text", "code", "warning", "tip", "example"}
    if note_type in allowed_note_types:
        notes_qs = notes_qs.filter(note_type=note_type)

    results = []

    if query:
        if mode == "semantic":
            query_tokens = _tokenize_for_semantic_search(query)

            for topic in topics_qs[:200]:
                corpus = f"{topic.title} {topic.content}"
                tokens = _tokenize_for_semantic_search(corpus)
                score = len(query_tokens & tokens)
                if score > 0:
                    results.append(
                        {
                            "kind": "topic",
                            "topic_id": topic.id,
                            "note_id": None,
                            "title": topic.title,
                            "category": topic.category.name,
                            "score": score,
                            "snippet": _highlight_query(topic.content[:260], query),
                        }
                    )

            for note in notes_qs[:200]:
                corpus = f"{note.title} {note.content}"
                tokens = _tokenize_for_semantic_search(corpus)
                score = len(query_tokens & tokens)
                if score > 0:
                    results.append(
                        {
                            "kind": "note",
                            "topic_id": note.topic_id,
                            "note_id": note.id,
                            "title": note.title,
                            "category": note.topic.category.name,
                            "score": score,
                            "snippet": _highlight_query(note.content[:260], query),
                        }
                    )

            results.sort(key=lambda item: item["score"], reverse=True)
        else:
            topics = topics_qs.filter(
                Q(title__icontains=query) | Q(content__icontains=query)
            )[:200]
            notes = notes_qs.filter(
                Q(title__icontains=query) | Q(content__icontains=query)
            )[:200]

            for topic in topics:
                results.append(
                    {
                        "kind": "topic",
                        "topic_id": topic.id,
                        "note_id": None,
                        "title": topic.title,
                        "category": topic.category.name,
                        "score": 1,
                        "snippet": _highlight_query(topic.content[:260], query),
                    }
                )

            for note in notes:
                results.append(
                    {
                        "kind": "note",
                        "topic_id": note.topic_id,
                        "note_id": note.id,
                        "title": note.title,
                        "category": note.topic.category.name,
                        "score": 1,
                        "snippet": _highlight_query(note.content[:260], query),
                    }
                )

    facets = {}
    for item in results:
        facets[item["category"]] = facets.get(item["category"], 0) + 1

    categories = Category.objects.order_by("name")
    return render(
        request,
        "core/search.html",
        {
            "query": query,
            "mode": mode,
            "results": results,
            "facets": facets,
            "categories": categories,
            "selected_category": category_id,
            "selected_note_type": note_type,
        },
    )


@login_required
@require_http_methods(["POST"])
def create_collection_view(request):
    """Create a user-owned document collection."""
    name = request.POST.get("name", "").strip()
    description = request.POST.get("description", "").strip()

    if not name:
        messages.error(request, "Collection name is required.")
        return redirect("core:collections")

    collection, created = DocumentCollection.objects.get_or_create(
        user=request.user,
        name=name,
        defaults={"description": description},
    )

    if created:
        messages.success(request, "Collection created successfully.")
    else:
        if description and collection.description != description:
            collection.description = description
            collection.save(update_fields=["description", "updated_at"])
        messages.info(request, "Collection already exists. Updated its description.")

    return redirect("core:collections")


@login_required
@require_http_methods(["POST"])
def delete_collection_view(request, collection_id):
    """Delete a user-owned collection."""
    collection = get_object_or_404(
        DocumentCollection, pk=collection_id, user=request.user, is_default=False
    )
    collection.delete()
    messages.info(request, "Collection deleted.")
    return redirect("core:collections")


@login_required
def collaboration_view(request):
    """Show sharing controls and documents shared with the user."""
    User = get_user_model()

    my_documents = ImportedDocument.objects.filter(user=request.user).select_related(
        "collection"
    ).prefetch_related("shares__shared_with")

    shared_with_me = ImportedDocument.objects.filter(
        Q(is_public=True) | Q(shares__shared_with=request.user)
    ).exclude(user=request.user).select_related("collection", "user").distinct()

    users = User.objects.exclude(pk=request.user.pk).order_by("username")

    return render(
        request,
        "core/collaboration.html",
        {
            "my_documents": my_documents,
            "shared_with_me": shared_with_me,
            "users": users,
        },
    )


@login_required
@require_http_methods(["POST"])
def share_document_view(request, document_id):
    """Share a document with another user."""
    document = get_object_or_404(ImportedDocument, pk=document_id, user=request.user)
    username = request.POST.get("username", "").strip()
    can_edit = request.POST.get("can_edit") == "on"

    if not username:
        messages.error(request, "Please choose a user to share with.")
        return redirect("core:collaboration")

    User = get_user_model()
    target_user = User.objects.filter(username=username).first()

    if not target_user:
        messages.error(request, "Selected user was not found.")
        return redirect("core:collaboration")

    if target_user == request.user:
        messages.warning(request, "You already own this document.")
        return redirect("core:collaboration")

    share, created = DocumentShare.objects.update_or_create(
        document=document,
        shared_with=target_user,
        defaults={"shared_by": request.user, "can_edit": can_edit},
    )

    if created:
        messages.success(request, f"Shared '{document.title}' with {target_user.username}.")
    else:
        messages.info(request, f"Updated sharing settings for {target_user.username}.")

    return redirect("core:collaboration")


@login_required
@require_http_methods(["POST"])
def toggle_document_visibility_view(request, document_id):
    """Toggle document public/private visibility."""
    document = get_object_or_404(ImportedDocument, pk=document_id, user=request.user)
    document.is_public = not document.is_public
    document.save(update_fields=["is_public", "updated_at"])

    state = "public" if document.is_public else "private"
    messages.success(request, f"Document '{document.title}' is now {state}.")
    return redirect("core:collaboration")


def execute_code(request):
    """Execute Python code safely with time and memory limits and return output."""
    import subprocess
    import resource

    if request.method != "POST":
        return HttpResponse(status=405)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except Exception:
        return HttpResponse("Invalid JSON", status=400)

    code = payload.get("code", "")

    if not code:
        return HttpResponse("No code provided", status=400)

    # Memory limit in bytes (256MB)
    MEMORY_LIMIT = 256 * 1024 * 1024

    def _preexec():
        # set resource limits for the child process
        try:
            resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT, MEMORY_LIMIT))
            resource.setrlimit(resource.RLIMIT_DATA, (MEMORY_LIMIT, MEMORY_LIMIT))
        except Exception:
            pass

    try:
        completed = subprocess.run(
            ["python3", "-c", code],
            capture_output=True,
            text=True,
            timeout=3,
            preexec_fn=_preexec,
        )

        result = {
            "returncode": completed.returncode,
            "stdout": completed.stdout,
            "stderr": completed.stderr,
        }
        return HttpResponse(json.dumps(result), content_type="application/json")

    except subprocess.TimeoutExpired:
        return HttpResponse(
            json.dumps({"error": "timeout"}),
            content_type="application/json",
            status=504,
        )
    except Exception:
        return HttpResponse(
            json.dumps({"error": "execution error"}),
            content_type="application/json",
            status=500,
        )


def quiz_view(request, pk):
    """Render the quiz for a given topic (partial for HTMX or full page)."""
    topic = get_object_or_404(Topic, pk=pk)
    questions = topic.questions.prefetch_related("choices").all()
    context = {"topic": topic, "questions": questions}

    if (
        request.headers.get("HX-Request") == "true"
        or request.META.get("HTTP_HX_REQUEST") == "true"
    ):
        return render(request, "core/partials/quiz.html", context)
    return render(request, "core/quiz.html", context)


@require_http_methods(["POST"])
def submit_quiz(request, pk):
    """Evaluate submitted answers, update UserProgress, and return result partial."""
    topic = get_object_or_404(Topic, pk=pk)
    questions = topic.questions.prefetch_related("choices").all()

    total = questions.count()
    if total == 0:
        return JsonResponse({"error": "no questions"}, status=400)

    correct = 0
    feedback = []

    for q in questions:
        qkey = f"q_{q.id}"
        if q.question_type in ("single", "multiple"):
            # choices submitted as choice ids
            submitted = request.POST.getlist(qkey)
            submitted_ids = set(map(int, submitted)) if submitted else set()
            correct_ids = set(
                q.choices.filter(is_correct=True).values_list("id", flat=True)
            )

            if q.question_type == "single":
                # treat correct if the single selected id is in correct_ids
                is_correct = (
                    len(submitted_ids & correct_ids) == 1 and len(submitted_ids) == 1
                )
            else:
                # multiple: require exact match
                is_correct = submitted_ids == correct_ids

            if is_correct:
                correct += 1

            feedback.append(
                {
                    "question_id": q.id,
                    "correct": is_correct,
                    "expected": list(correct_ids),
                }
            )

        elif q.question_type == "text":
            submitted_text = request.POST.get(f"text_{q.id}", "").strip().lower()
            correct_texts = [
                c.choice_text.strip().lower() for c in q.choices.filter(is_correct=True)
            ]
            is_correct = any(submitted_text == ct for ct in correct_texts if ct)
            if is_correct:
                correct += 1
            feedback.append(
                {"question_id": q.id, "correct": is_correct, "expected": correct_texts}
            )

    score = (correct / total) * 100.0

    # Update user progress if authenticated
    if request.user.is_authenticated:
        up, _ = UserProgress.objects.update_or_create(
            user=request.user,
            topic=topic,
            defaults={"quiz_score": score, "is_completed": score >= 70},
        )

    context = {
        "topic": topic,
        "score": score,
        "total": total,
        "correct": correct,
        "feedback": feedback,
    }

    # HTMX request -> return partial
    if (
        request.headers.get("HX-Request") == "true"
        or request.META.get("HTTP_HX_REQUEST") == "true"
    ):
        return render(request, "core/partials/quiz_result.html", context)

    return render(request, "core/quiz_result.html", context)


@login_required
@require_http_methods(["POST"])
def ai_summarize_notes_view(request):
    """Summarize selected notes via AI service."""
    if _rate_limit_exceeded(request.user.id, "summarize"):
        return JsonResponse({"error": "rate_limited"}, status=429)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"error": "invalid_json"}, status=400)

    note_ids = payload.get("note_ids", [])
    length = payload.get("length", "medium")

    notes = []
    if note_ids:
        notes = list(
            Note.objects.filter(user=request.user, id__in=note_ids).values_list(
                "content", flat=True
            )
        )
    else:
        raw_notes = payload.get("notes", [])
        if isinstance(raw_notes, list):
            notes = [str(item) for item in raw_notes]

    result = AIService().summarize_notes(notes, length=length)
    return JsonResponse({"summary": result.text, "provider": result.provider})


@login_required
@require_http_methods(["POST"])
def ai_explain_content_view(request):
    """Explain content with configurable depth via AI service."""
    if _rate_limit_exceeded(request.user.id, "explain"):
        return JsonResponse({"error": "rate_limited"}, status=429)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"error": "invalid_json"}, status=400)

    content = str(payload.get("content", ""))
    level = payload.get("level", "beginner")

    result = AIService().explain_content(content, level=level)
    return JsonResponse({"explanation": result.text, "provider": result.provider})


@login_required
@require_http_methods(["POST"])
def ai_generate_qa_view(request):
    """Generate question/answer pairs from topic content or supplied text."""
    if _rate_limit_exceeded(request.user.id, "qa"):
        return JsonResponse({"error": "rate_limited"}, status=429)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"error": "invalid_json"}, status=400)

    count = int(payload.get("count", 5) or 5)
    topic_id = payload.get("topic_id")
    source_content = str(payload.get("content", "")).strip()

    if topic_id and not source_content:
        topic = get_object_or_404(Topic, pk=topic_id)
        source_content = topic.content

    result = AIService().generate_qa(source_content, count=count)
    return JsonResponse({"qa": result.text, "provider": result.provider})
