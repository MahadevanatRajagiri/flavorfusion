"""AI recipe generation service."""
import os
import logging
import markdown
from django.utils.safestring import mark_safe
from django.conf import settings

logger = logging.getLogger(__name__)

try:
    from google import genai
    _client = genai.Client(api_key=os.environ.get('GEMINI_API_KEY', ''))
except ImportError:
    genai = None
    _client = None


def get_recipes(ingredients, spice_level='Medium', meal_type='Snack', num_recipes=3):
    """Fetch multiple recipe suggestions using Gemini AI."""
    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key or not api_key.strip():
        return [mark_safe('<p class="recipe-error">GEMINI_API_KEY is not set. Add it to your .env file.</p>')]
    if genai is None or _client is None:
        return [mark_safe('<p class="recipe-error">google-genai package is not installed.</p>')]

    spice_levels = {'Mild', 'Medium', 'Very Spicy'}
    meal_types = {'Breakfast', 'Lunch', 'Dinner', 'Appetizer', 'Dessert', 'Beverage', 'Snack'}
    if spice_level not in spice_levels:
        spice_level = 'Medium'
    if meal_type not in meal_types:
        meal_type = 'Snack'

    common_ingredients = (
        'Salt, Sugar, Flour, Black Pepper, Turmeric, Chili Powder, '
        'Cumin, Coriander, Garam Masala, Cooking Oil, Butter, Ghee, '
        'Milk, Soy Sauce, Vinegar, Ketchup, Mustard'
    )

    prompt = (
        f'Suggest {num_recipes} {meal_type} recipes using only the following ingredients: '
        f"{', '.join(ingredients)}. You may use common ingredients like {common_ingredients}, but they are not necessary. "
        f'Make the spice level **{spice_level}**. The recipe should be for **one person**. '
        f'Include the estimated **nutritional values** (calories, protein, carbs, fats) per serving. '
        f'Specify the **cooking type** (e.g., boiling, frying, baking). Do not add any note. '
        f'Format each recipe with a Markdown heading (## Recipe Title), then ingredients, cooking type, nutrients, and steps.'
    )

    try:
        response = _client.models.generate_content(
            model='gemini-2.0-flash',
            contents=prompt,
        )
        if not response or not response.text:
            return [mark_safe('<p class="recipe-error">Empty response from AI. Please try again.</p>')]

        text = response.text.strip()
        parts = text.split('## ')[1:]
        if not parts:
            parts = [text]
        recipes = parts[:num_recipes]
        return [mark_safe(markdown.markdown('## ' + r.strip())) for r in recipes]
    except Exception as e:
        logger.exception("Gemini API error")
        err_msg = str(e)
        if "API key" in err_msg.lower() or "invalid" in err_msg.lower() or "403" in err_msg:
            user_msg = "Invalid or missing API key. Get a free key at <a href='https://aistudio.google.com/apikey' target='_blank'>Google AI Studio</a> and add GEMINI_API_KEY to your .env file."
        elif "quota" in err_msg.lower() or "429" in err_msg:
            user_msg = "API rate limit reached. Please try again later."
        else:
            user_msg = err_msg if settings.DEBUG else "Recipe generation failed. Please check your API key and try again."
        return [mark_safe(f'<p class="recipe-error">{user_msg}</p>')]
