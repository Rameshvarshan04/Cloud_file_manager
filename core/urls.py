from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('upload/', views.upload_file, name='upload'),
    path('delete/<int:file_id>/', views.delete_file, name='delete_file'),
    path('rename/<int:file_id>/', views.rename_file, name='rename_file'),
    path('search/', views.search_files, name='search_files'),
]