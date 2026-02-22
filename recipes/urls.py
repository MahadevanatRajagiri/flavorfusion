"""Recipe app URL configuration."""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('save/', views.save_recipe, name='save_recipe'),
    path('saved/', views.saved_recipes, name='saved_recipes'),
    path('delete/<int:recipe_id>/', views.delete_recipe, name='delete_recipe'),
    path('history/', views.search_history, name='search_history'),
    path('delete_history/<int:history_id>/', views.delete_history, name='delete_history'),
    path('clear_history/', views.clear_history, name='clear_history'),
    path('rerun/', views.rerun, name='rerun'),
    path('about/', views.about, name='about'),
    path('export_pdf/<int:recipe_id>/', views.export_pdf, name='export_pdf'),
]
