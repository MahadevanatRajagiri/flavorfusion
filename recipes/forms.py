"""Recipe app forms."""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RecipeSearchForm(forms.Form):
    """Form for recipe search."""
    ingredients = forms.CharField(
        max_length=500,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. chicken, rice, tomatoes...',
            'class': 'ff-input',
        })
    )
    spicy = forms.ChoiceField(
        choices=[
            ('Mild', 'Mild 🌶'),
            ('Medium', 'Medium 🌶🌶'),
            ('Very Spicy', 'Very Spicy 🌶🌶🌶'),
        ],
        initial='Medium',
        widget=forms.Select(attrs={'class': 'ff-select'}),
    )
    meal_type = forms.ChoiceField(
        choices=[
            ('Breakfast', 'Breakfast'),
            ('Lunch', 'Lunch'),
            ('Dinner', 'Dinner'),
            ('Appetizer', 'Appetizer'),
            ('Dessert', 'Dessert'),
            ('Beverage', 'Beverage'),
            ('Snack', 'Snack'),
        ],
        initial='Snack',
        widget=forms.Select(attrs={'class': 'ff-select'}),
    )


class RegisterForm(UserCreationForm):
    """User registration form."""
    full_name = forms.CharField(max_length=150, label='Full Name')
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('full_name', 'email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['full_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class SaveRecipeForm(forms.Form):
    """Form to save recipe content."""
    recipe_content = forms.CharField(widget=forms.HiddenInput(), required=True)
