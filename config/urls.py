"""FlavorFusion URL configuration."""
from django.contrib import admin
from django.urls import path, include
from recipes import views as recipe_views

handler404 = recipe_views.error_404

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('recipes.urls')),
]
