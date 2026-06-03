import os, uuid
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort, current_app
from flask_login import login_required, current_user
from PIL import Image
from .models import db, Recipe
from .forms import RecipeForm

recipes = Blueprint("recipes", __name__)

def _save_image(file_storage):
    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    dest = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
    img = Image.open(file_storage).convert("RGB")
    if img.width > 800:
        ratio = 800 / img.width
        img = img.resize((800, int(img.height * ratio)), Image.LANCZOS)
    img.save(dest, quality=82, optimize=True)
    return filename

def _delete_image(filename):
    if filename:
        path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
        if os.path.exists(path):
            os.remove(path)

@recipes.route("/")
def browse():
    q = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)
    query = Recipe.query
    if q:
        query = query.filter(Recipe.title.ilike(f"%{q}%"))
    pagination = query.order_by(Recipe.created_at.desc()).paginate(
        page=page, per_page=current_app.config["RECIPES_PER_PAGE"], error_out=False)
    return render_template("recipes/browse.html", recipes=pagination.items,
                           pagination=pagination, q=q)

@recipes.route("/<int:recipe_id>")
def view(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)
    return render_template("recipes/view.html", recipe=recipe)

@recipes.route("/new", methods=["GET", "POST"])
@login_required
def create():
    form = RecipeForm()
    if form.validate_on_submit():
        image_filename = None
        if form.image.data and form.image.data.filename:
            image_filename = _save_image(form.image.data)
        recipe = Recipe(
            title=form.title.data.strip(),
            description=form.description.data.strip() or None,
            category=form.category.data,
            ingredients=form.ingredients.data.strip(),
            instructions=form.instructions.data.strip(),
            prep_time=form.prep_time.data,
            cook_time=form.cook_time.data,
            servings=form.servings.data,
            image_filename=image_filename,
            user_id=current_user.id,
        )
        db.session.add(recipe)
        db.session.commit()
        flash("Recipe added!", "success")
        return redirect(url_for("recipes.view", recipe_id=recipe.id))
    return render_template("recipes/form.html", form=form, title="New recipe")

@recipes.route("/<int:recipe_id>/edit", methods=["GET", "POST"])
@login_required
def edit(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)
    if recipe.user_id != current_user.id:
        abort(403)
    form = RecipeForm(obj=recipe)
    if form.validate_on_submit():
        if form.image.data and form.image.data.filename:
            _delete_image(recipe.image_filename)
            recipe.image_filename = _save_image(form.image.data)
        recipe.title = form.title.data.strip()
        recipe.description = form.description.data.strip() or None
        recipe.category = form.category.data
        recipe.ingredients = form.ingredients.data.strip()
        recipe.instructions = form.instructions.data.strip()
        recipe.prep_time = form.prep_time.data
        recipe.cook_time = form.cook_time.data
        recipe.servings = form.servings.data
        db.session.commit()
        flash("Recipe updated!", "success")
        return redirect(url_for("recipes.view", recipe_id=recipe.id))
    return render_template("recipes/form.html", form=form, recipe=recipe, title="Edit recipe")

@recipes.route("/<int:recipe_id>/delete", methods=["POST"])
@login_required
def delete(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)
    if recipe.user_id != current_user.id:
        abort(403)
    _delete_image(recipe.image_filename)
    db.session.delete(recipe)
    db.session.commit()
    flash("Recipe deleted.", "info")
    return redirect(url_for("main.profile"))