from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # NEW LINE: Route for deleting a project
    path('delete_project/<int:project_id>/', views.delete_project, name='delete_project'),
    
    path('workspace/<int:project_id>/', views.workspace, name='workspace'),
    path('save_annotation/<int:project_id>/', views.save_annotation, name='save_annotation'),
    path('get_annotations/<int:project_id>/', views.get_annotations, name='get_annotations'),
    path('export_csv/<int:project_id>/', views.export_csv, name='export_csv'),
    path('export_txt/<int:project_id>/', views.export_txt, name='export_txt'),
]