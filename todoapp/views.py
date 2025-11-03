from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .forms import RegisterForm, TaskForm
from .models import Task
from django.db import models
from django.utils import timezone

# Registration
def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f"🎉 Account created successfully for {username}! Please login.")
            return redirect('login')
        else:
            messages.error(request, "⚠️ Registration failed. Please check your details.")
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})

# Login
def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        if not User.objects.filter(username=username).exists():
            messages.error(request, "❌ User not registered. Please sign up first.")
            return redirect('login')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f"👋 Welcome back, {username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "❌ Invalid password. Please try again.")
            return redirect('login')

    return render(request, 'login.html')

# Logout
def logout_view(request):
    logout(request)
    messages.success(request, "👋 You have been logged out successfully.")
    return redirect('login')

# Dashboard
@login_required
def dashboard_view(request):
    tasks = Task.objects.filter(user=request.user).order_by(
        models.Case(
            models.When(priority='High', then=1),
            models.When(priority='Medium', then=2),
            models.When(priority='Low', then=3),
            default=4,
            output_field=models.IntegerField()
        ),
        'due_date'
    )

    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, "✅ Task added successfully!")
            return redirect('dashboard')
    else:
        form = TaskForm()

    return render(request, 'dashboard.html', {'tasks': tasks, 'form': form})

# Delete Task
@login_required
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.delete()
    messages.success(request, "🗑 Task deleted successfully!")
    return redirect('dashboard')

# Toggle Task Complete / Undo
@login_required
def toggle_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.completed = not task.completed
    task.save()

    # Optional: Create next recurring task
    if task.completed and task.recurrence != 'None' and task.due_date:
        new_task = Task(
            user=task.user,
            title=task.title,
            completed=False,
            due_date=calculate_next_due_date(task),
            priority=task.priority,
            recurrence=task.recurrence,
            subtasks=task.subtasks
        )
        new_task.save()

    return redirect('dashboard')

def calculate_next_due_date(task):
    if task.recurrence == 'Daily':
        return task.due_date + timezone.timedelta(days=1)
    elif task.recurrence == 'Weekly':
        return task.due_date + timezone.timedelta(weeks=1)
    elif task.recurrence == 'Monthly':
        return task.due_date + timezone.timedelta(days=30)
    return task.due_date


