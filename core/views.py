from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_http_methods
from .models import Category, Topic, Question, Choice, UserProgress


def _sort_categories(categories):
    def lesson_sort_key(name):
        lowered = name.lower().strip()
        if "py" in lowered and "note" in lowered:
            return (0, 0, "")
        if lowered.startswith("lesson"):
            parts = lowered.replace("lesson", "").strip()
            number = ""
            suffix = ""
            for ch in parts:
                if ch.isdigit():
                    number += ch
                elif ch.isalpha():
                    suffix += ch
            return (1, int(number or 9999), suffix)
        return (2, 9999, lowered)

    return sorted(categories, key=lambda c: lesson_sort_key(c.name))


def index(request):
    """Render the main learning page with sidebar and content pane."""
    root_categories = _sort_categories(Category.get_root_nodes())
    
    # Load all topics in order for single-document view
    all_topics = []
    prev_category_id = None
    for category in root_categories:
        topics = list(category.topics.order_by("order", "id"))
        for i, topic in enumerate(topics):
            # Mark first topic of each category
            topic.is_first_in_category = (topic.category_id != prev_category_id)
            prev_category_id = topic.category_id
            all_topics.append(topic)

    return render(
        request,
        "core/index.html",
        {"categories": root_categories, "all_topics": all_topics},
    )


def chapter_detail(request, pk):
    """Render a chapter/topic view optimized for reading."""
    topic = get_object_or_404(Topic, pk=pk)

    context = {"topic": topic}

    if (
        request.headers.get("HX-Request") == "true"
        or request.META.get("HTTP_HX_REQUEST") == "true"
    ):
        return render(request, "core/partials/chapter_detail.html", context)
    return render(request, "core/chapter_detail.html", context)


def topic_detail(request, pk):
    """Return topic detail; if HTMX request, return partial content only."""
    topic = get_object_or_404(Topic, pk=pk)
    # include user progress if available
    user_progress = None
    if request.user.is_authenticated:
        user_progress = UserProgress.objects.filter(user=request.user, topic=topic).first()

    context = {"topic": topic, "user_progress": user_progress}

    if (
        request.headers.get("HX-Request") == "true"
        or request.META.get("HTTP_HX_REQUEST") == "true"
    ):
        return render(request, "core/partials/topic_detail.html", context)
    return render(request, "core/topic_detail.html", context)


def sidebar_partial(request):
    """Return the sidebar partial (useful for HTMX swaps)."""
    categories = _sort_categories(Category.get_root_nodes())
    return render(request, "core/partials/sidebar.html", {"categories": categories})


def execute_code(request):
    """Execute Python code safely with time and memory limits and return output."""
    import json
    import subprocess
    import resource

    if request.method != 'POST':
        return HttpResponse(status=405)

    try:
        payload = json.loads(request.body.decode('utf-8'))
    except Exception:
        return HttpResponse('Invalid JSON', status=400)

    code = payload.get('code', '')

    if not code:
        return HttpResponse('No code provided', status=400)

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
            ['python3', '-c', code],
            capture_output=True,
            text=True,
            timeout=3,
            preexec_fn=_preexec,
        )

        result = {
            'returncode': completed.returncode,
            'stdout': completed.stdout,
            'stderr': completed.stderr,
        }
        return HttpResponse(json.dumps(result), content_type='application/json')

    except subprocess.TimeoutExpired:
        return HttpResponse(json.dumps({'error': 'timeout'}), content_type='application/json', status=504)
    except Exception:
        return HttpResponse(json.dumps({'error': 'execution error'}), content_type='application/json', status=500)


def quiz_view(request, pk):
    """Render the quiz for a given topic (partial for HTMX or full page)."""
    topic = get_object_or_404(Topic, pk=pk)
    questions = topic.questions.prefetch_related('choices').all()
    context = {"topic": topic, "questions": questions}

    if request.headers.get("HX-Request") == "true" or request.META.get("HTTP_HX_REQUEST") == "true":
        return render(request, "core/partials/quiz.html", context)
    return render(request, "core/quiz.html", context)


@require_http_methods(["POST"])
def submit_quiz(request, pk):
    """Evaluate submitted answers, update UserProgress, and return result partial."""
    topic = get_object_or_404(Topic, pk=pk)
    questions = topic.questions.prefetch_related('choices').all()

    is_htmx = request.headers.get("HX-Request") == "true" or request.META.get("HTTP_HX_REQUEST") == "true"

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
            correct_ids = set(q.choices.filter(is_correct=True).values_list('id', flat=True))

            if q.question_type == "single":
                # treat correct if the single selected id is in correct_ids
                is_correct = len(submitted_ids & correct_ids) == 1 and len(submitted_ids) == 1
            else:
                # multiple: require exact match
                is_correct = submitted_ids == correct_ids

            if is_correct:
                correct += 1

            feedback.append({"question_id": q.id, "correct": is_correct, "expected": list(correct_ids)})

        elif q.question_type == "text":
            submitted_text = request.POST.get(f"text_{q.id}", "").strip().lower()
            correct_texts = [c.choice_text.strip().lower() for c in q.choices.filter(is_correct=True)]
            is_correct = any(submitted_text == ct for ct in correct_texts if ct)
            if is_correct:
                correct += 1
            feedback.append({"question_id": q.id, "correct": is_correct, "expected": correct_texts})

    score = (correct / total) * 100.0

    # Update user progress if authenticated
    if request.user.is_authenticated:
        up, _ = UserProgress.objects.update_or_create(
            user=request.user, topic=topic, defaults={"quiz_score": score, "is_completed": score >= 70}
        )

    context = {
        "topic": topic,
        "score": score,
        "total": total,
        "correct": correct,
        "feedback": feedback,
        "is_htmx": is_htmx,
    }

    # HTMX request -> return partial
    if is_htmx:
        return render(request, "core/partials/quiz_result.html", context)

    return render(request, "core/quiz_result.html", context)
