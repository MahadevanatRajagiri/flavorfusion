"""Recipe app views."""
import io
import re
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.views.decorators.http import require_POST
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit

from .models import User, SearchHistory, SavedRecipe
from .forms import RecipeSearchForm, RegisterForm, SaveRecipeForm
from .services import get_recipes


def home(request):
    """Home view - recipe search and generation."""
    recipes = []
    if request.method == 'POST':
        form = RecipeSearchForm(request.POST)
        if form.is_valid():
            ingredients_str = form.cleaned_data['ingredients'].strip()
            spice_level = form.cleaned_data['spicy']
            meal_type = form.cleaned_data['meal_type']
            ingredients_list = [i.strip() for i in ingredients_str.split(',') if i.strip()]
            if ingredients_list:
                recipes = get_recipes(ingredients_list, spice_level, meal_type)
                if request.user.is_authenticated:
                    SearchHistory.objects.create(
                        user=request.user,
                        ingredients=ingredients_str,
                        spice_level=spice_level,
                        meal_type=meal_type,
                    )
    else:
        form = RecipeSearchForm()

    return render(request, 'recipes/index.html', {'recipes': recipes, 'form': form})


def login_view(request):
    """User login."""
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=email, password=password)
        if user:
            login(request, user)
            messages.success(request, 'Login successful! Welcome back.')
            return redirect('home')
        messages.error(request, 'Invalid email or password. Please try again.')
    return render(request, 'recipes/login.html')


def register_view(request):
    """User registration."""
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='recipes.backends.EmailBackend')
            messages.success(request, 'Registration successful! You can now log in.')
            return redirect('home')
        for field, errors in form.errors.items():
            for err in errors:
                messages.error(request, err)
    else:
        form = RegisterForm()
    return render(request, 'recipes/register.html', {'form': form})


@require_POST
def logout_view(request):
    """User logout."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


@login_required
@require_POST
def save_recipe(request):
    """Save recipe for logged-in user."""
    if request.method == 'POST':
        recipe_content = request.POST.get('recipe_content', '').strip()
        if recipe_content:
            SavedRecipe.objects.create(user=request.user, recipe_content=recipe_content)
            messages.success(request, 'Recipe saved successfully!')
        else:
            messages.warning(request, 'Recipe content cannot be empty.')
    return redirect('home')


@login_required
def saved_recipes(request):
    """List user's saved recipes."""
    saved = SavedRecipe.objects.filter(user=request.user)
    return render(request, 'recipes/saved.html', {'saved_recipes': saved})


@login_required
@require_POST
def delete_recipe(request, recipe_id):
    """Delete a saved recipe."""
    recipe = get_object_or_404(SavedRecipe, id=recipe_id, user=request.user)
    recipe.delete()
    messages.success(request, 'Recipe deleted successfully!')
    return redirect('saved_recipes')


@login_required
def search_history(request):
    """List user's search history."""
    history = SearchHistory.objects.filter(user=request.user)
    return render(request, 'recipes/history.html', {'history': history})


@login_required
@require_POST
def delete_history(request, history_id):
    """Delete a search history entry."""
    entry = get_object_or_404(SearchHistory, id=history_id, user=request.user)
    entry.delete()
    messages.success(request, 'Search history deleted!')
    return redirect('search_history')


@login_required
@require_POST
def clear_history(request):
    """Clear all search history."""
    SearchHistory.objects.filter(user=request.user).delete()
    messages.success(request, 'All search history cleared!')
    return redirect('search_history')


@login_required
def rerun(request):
    """Re-run a search from history."""
    if request.method == 'POST':
        ingredients = request.POST.get('ingredients', '')
        spice_level = request.POST.get('spice_level', 'Medium')
        meal_type = request.POST.get('meal_type', 'Snack')
        return render(request, 'recipes/rerun.html', {
            'history': {
                'ingredients': ingredients,
                'spice_level': spice_level,
                'meal_type': meal_type,
            }
        })
    return redirect('search_history')


def about(request):
    """About page."""
    return render(request, 'recipes/about.html')


@login_required
def export_pdf(request, recipe_id):
    """Export saved recipe as PDF."""
    recipe = get_object_or_404(SavedRecipe, id=recipe_id, user=request.user)
    clean_text = re.sub(r'<[^>]+>', '', recipe.recipe_content)
    clean_text = clean_text.replace('Ingredients:', '-INGREDIENTS:').replace('Steps:', '-STEPS:')

    pdf_buffer = io.BytesIO()
    pdf = canvas.Canvas(pdf_buffer, pagesize=letter)
    pdf.setTitle('Recipe Export')
    pdf.setFont('Helvetica', 12)

    y_position = 750
    for line in simpleSplit(clean_text, 'Helvetica', 12, 500):
        pdf.drawString(50, y_position, line)
        y_position -= 20

    pdf.save()
    pdf_buffer.seek(0)

    response = HttpResponse(pdf_buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="recipe.pdf"'
    return response


def error_404(request, exception=None):
    """404 error handler."""
    return render(request, 'recipes/error.html', status=404)
