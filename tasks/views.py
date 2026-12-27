from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import RegisterForm, TaskForm
from .models import Task


@login_required
def task_list(request):
    """Display only the logged-in user's tasks with filters and summary counts."""
    user_tasks = Task.objects.filter(user=request.user)
    total_count = user_tasks.count()
    completed_count = user_tasks.filter(is_completed=True).count()
    pending_count = total_count - completed_count

    status_filter = request.GET.get("status", "all")
    priority_filter = request.GET.get("priority", "all")
    query = request.GET.get("q", "").strip()

    filtered_tasks = user_tasks
    if status_filter == "pending":
        filtered_tasks = filtered_tasks.filter(is_completed=False)
    elif status_filter == "completed":
        filtered_tasks = filtered_tasks.filter(is_completed=True)

    if priority_filter in (Task.PRIORITY_LOW, Task.PRIORITY_MEDIUM, Task.PRIORITY_HIGH):
        filtered_tasks = filtered_tasks.filter(priority=priority_filter)

    if query:
        filtered_tasks = filtered_tasks.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )

    context = {
        "tasks": filtered_tasks,
        "total_count": total_count,
        "pending_count": pending_count,
        "completed_count": completed_count,
        "status_filter": status_filter,
        "priority_filter": priority_filter,
        "query": query,
    }
    return render(request, "tasks/task_list.html", context)


@login_required
def task_create(request):
    """Create a new task owned by the logged-in user."""
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, f'Task "{task.title}" created.')
            return redirect("tasks:task_list")
    else:
        form = TaskForm()

    return render(
        request,
        "tasks/task_form.html",
        {"form": form, "title": "Add New Task", "submit_label": "Create Task"},
    )


@login_required
def task_update(request, pk):
    """Edit an existing task owned by the logged-in user."""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, f'Task "{task.title}" updated.')
            return redirect("tasks:task_list")
    else:
        form = TaskForm(instance=task)

    return render(
        request,
        "tasks/task_form.html",
        {"form": form, "task": task, "title": "Edit Task", "submit_label": "Save Changes"},
    )


@login_required
def task_delete(request, pk):
    """Confirm and delete a task owned by the logged-in user."""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        title = task.title
        task.delete()
        messages.success(request, f'Task "{title}" deleted.')
        return redirect("tasks:task_list")

    return render(request, "tasks/task_confirm_delete.html", {"task": task})


@login_required
@require_POST
def task_toggle(request, pk):
    """Toggle completion status for a task owned by the logged-in user."""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.toggle_completed()
    state = "done" if task.is_completed else "pending"
    messages.success(request, f'Marked "{task.title}" as {state}.')
    return redirect("tasks:task_list")


def register_view(request):
    """Register a new user account and sign them in."""
    if request.user.is_authenticated:
        return redirect("tasks:task_list")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome! Your account is ready.")
            return redirect("tasks:task_list")
    else:
        form = RegisterForm()

    return render(request, "tasks/register.html", {"form": form})
