"""Recipe app models."""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user with email as unique identifier."""
    username = models.CharField(max_length=150)
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']


class SearchHistory(models.Model):
    """User search history for recipes."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='search_history')
    ingredients = models.TextField()
    spice_level = models.CharField(max_length=20, default='Medium')
    meal_type = models.CharField(max_length=50, default='Snack')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class SavedRecipe(models.Model):
    """User saved recipes."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_recipes')
    recipe_content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
