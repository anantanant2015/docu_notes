from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from .models import Category, Topic


def index(request):
    """Render the main learning page with sidebar and content pane."""
    root_categories = Category.get_root_nodes()
    first_topic = None
    # Try to find a topic to display by default
    try:
        first_topic = Topic.objects.order_by("created_at").first()
    except Exception:
        first_topic = None

    return render(
        request,
        "core/index.html",
        {"categories": root_categories, "first_topic": first_topic},
    )


def topic_detail(request, pk):
    """Return topic detail; if HTMX request, return partial content only."""
    topic = get_object_or_404(Topic, pk=pk)
    context = {"topic": topic}

    if (
        request.headers.get("HX-Request") == "true"
        or request.META.get("HTTP_HX_REQUEST") == "true"
    ):
        return render(request, "core/partials/topic_detail.html", context)
    return render(request, "core/topic_detail.html", context)


def sidebar_partial(request):
    """Return the sidebar partial (useful for HTMX swaps)."""
    categories = Category.get_root_nodes().order_by('name')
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
