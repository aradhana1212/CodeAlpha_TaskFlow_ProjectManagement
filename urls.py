
from django.contrib import admin
from django.urls import path
from projects import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Dashboard
    path('', views.home, name='home'),

    # Authentication
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Projects
    path('project/create/', views.create_project, name='create_project'),

    # Create Task
    path(
        'project/<int:project_id>/task/create/',
        views.create_task,
        name='create_task'
    ),

    # Update Task Status
    path(
        'task/<int:task_id>/update-status/',
        views.update_task_status,
        name='update_task_status'
    ),

    # Add Task Comment
    path(
        'task/<int:task_id>/comment/',
        views.add_comment,
        name='add_comment'
    ),
    path(
    'project/<int:project_id>/board/',
    views.project_board,
    name='project_board'
),
]
