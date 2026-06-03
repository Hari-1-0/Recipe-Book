from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, BooleanField, TextAreaField, IntegerField, SelectField, SubmitField
from wtforms.validators import DataRequired, EqualTo, Length, Optional, NumberRange, ValidationError
from .models import User

CATEGORIES = ["Breakfast", "Lunch", "Dinner", "Dessert", "Snack", "Soup", "Other"]


class RegistrationForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=64)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8)])
    password2 = PasswordField("Confirm password", validators=[DataRequired(), EqualTo("password")])
    submit = SubmitField("Create account")

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError("Username already taken.")


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember_me = BooleanField("Remember me")
    submit = SubmitField("Sign in")


class RecipeForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=200)])
    description = StringField("Short description", validators=[Optional(), Length(max=500)])
    category = SelectField("Category", choices=[(c, c) for c in CATEGORIES])
    ingredients = TextAreaField("Ingredients (one per line)", validators=[DataRequired()])
    instructions = TextAreaField("Instructions (one step per line)", validators=[DataRequired()])
    prep_time = IntegerField("Prep time (min)", validators=[Optional(), NumberRange(min=0)])
    cook_time = IntegerField("Cook time (min)", validators=[Optional(), NumberRange(min=0)])
    servings = IntegerField("Servings", validators=[Optional(), NumberRange(min=1)])
    image = FileField("Photo", validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "webp"])])
    submit = SubmitField("Save recipe")