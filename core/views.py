from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from .models import Category, Topic


def index(request):
	"""Render the main learning page with sidebar and content pane."""
	root_categories = Category.get_root_nodes()
	first_topic = None
	# Try to find a topic to display by default
	try:
		first_topic = Topic.objects.order_by('created_at').first()
	except Exception:
		first_topic = None

	return render(request, 'core/index.html', {'categories': root_categories, 'first_topic': first_topic})


def topic_detail(request, pk):
	"""Return topic detail; if HTMX request, return partial content only."""
	topic = get_object_or_404(Topic, pk=pk)
	context = {'topic': topic}

	if request.headers.get('HX-Request') == 'true' or request.META.get('HTTP_HX_REQUEST') == 'true':
		return render(request, 'core/partials/topic_detail.html', context)
	return render(request, 'core/topic_detail.html', context)


def sidebar_partial(request):
	"""Return the sidebar partial (useful for HTMX swaps)."""
	categories = Category.get_root_nodes()
	return render(request, 'core/partials/sidebar.html', {'categories': categories})
