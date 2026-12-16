
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db.models import Q

from .models import Project, Task, Comment


# CHECK PROJECT ACCESS
def user_can_access_project(project, user):
    return (
        project.owner_id == user.id
        or project.members.filter(id=user.id).exists()
    )


# USER REGISTRATION
def register(request):
    error = ''

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:
            error = 'Please fill all fields.'
        elif User.objects.filter(username=username).exists():
            error = 'Username already exists.'
        else:
            User.objects.create_user(
                username=username,
                password=password
            )
            return redirect('login')

    return render(request, 'register.html', {'error': error})


# USER LOGIN
def user_login(request):
    error = ''

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            error = 'Invalid username or password.'

    return render(request, 'login.html', {'error': error})


# USER LOGOUT
@login_required
def user_logout(request):
    logout(request)
    return redirect('login')


# DASHBOARD - OWNER AND TEAM MEMBER PROJECTS
@login_required
def home(request):
    projects = Project.objects.filter(
        Q(owner=request.user) | Q(members=request.user)
    ).distinct().order_by('-created_at')

    tasks = Task.objects.filter(project__in=projects)

    context = {
        'projects': projects,
        'total_projects': projects.count(),
        'total_tasks': tasks.count(),
        'completed_tasks': tasks.filter(
            status='completed'
        ).count(),
        'pending_tasks': tasks.exclude(
            status='completed'
        ).count(),
    }

    return render(request, 'index.html', context)


# CREATE PROJECT WITH TEAM MEMBERS
@login_required
def create_project(request):
    users = User.objects.exclude(
        id=request.user.id
    ).order_by('username')

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        due_date = request.POST.get('due_date') or None
        member_ids = request.POST.getlist('members')

        if name:
            project = Project.objects.create(
                name=name,
                description=description,
                owner=request.user,
                due_date=due_date
            )

            members = User.objects.filter(id__in=member_ids)
            project.members.set(members)

            return redirect('home')

    return render(request, 'create_project.html', {
        'users': users
    })


# CREATE TASK - PROJECT OWNER
@login_required
def create_task(request, project_id):
    project = get_object_or_404(
        Project,
        id=project_id,
        owner=request.user
    )

    users = User.objects.filter(
        Q(id=project.owner_id) | Q(team_projects=project)
    ).distinct().order_by('username')

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        priority = request.POST.get('priority', 'medium')
        due_date = request.POST.get('due_date') or None
        assigned_id = request.POST.get('assigned_to')

        valid_priorities = ['low', 'medium', 'high']

        if title and priority in valid_priorities:
            assigned_user = None

            if assigned_id:
                assigned_user = get_object_or_404(
                    users,
                    id=assigned_id
                )

            Task.objects.create(
                project=project,
                title=title,
                description=description,
                priority=priority,
                due_date=due_date,
                assigned_to=assigned_user
            )

            return redirect('project_board', project_id=project.id)

    return render(request, 'create_task.html', {
        'project': project,
        'users': users
    })


# UPDATE TASK STATUS - OWNER OR TEAM MEMBER
@login_required
def update_task_status(request, task_id):
    task = get_object_or_404(Task, id=task_id)

    if not user_can_access_project(task.project, request.user):
        return redirect('home')

    if request.method == 'POST':
        new_status = request.POST.get('status')

        valid_statuses = [
            'todo',
            'progress',
            'review',
            'completed'
        ]

        if new_status in valid_statuses:
            task.status = new_status
            task.save()

    return redirect('project_board', project_id=task.project.id)


# ADD TASK COMMENT - OWNER OR TEAM MEMBER
@login_required
def add_comment(request, task_id):
    task = get_object_or_404(Task, id=task_id)

    if not user_can_access_project(task.project, request.user):
        return redirect('home')

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()

        if content:
            Comment.objects.create(
                task=task,
                user=request.user,
                content=content
            )

    return redirect('home')


# PROJECT KANBAN BOARD - OWNER OR TEAM MEMBER
@login_required
def project_board(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if not user_can_access_project(project, request.user):
        return redirect('home')

    context = {
        'project': project,
        'todo_tasks': project.tasks.filter(status='todo'),
        'progress_tasks': project.tasks.filter(status='progress'),
        'review_tasks': project.tasks.filter(status='review'),
        'completed_tasks': project.tasks.filter(status='completed'),
    }

    return render(request, 'board.html', context)
