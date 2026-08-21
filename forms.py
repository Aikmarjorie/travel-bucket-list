from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, TextAreaField, DateField, PasswordField, SelectField
from wtforms.validators import DataRequired, Email, URL, Length, Optional

class NewPlaceForm(FlaskForm):
    place_name = StringField("Place Name", validators=[Optional(),Length(max=250)])
    country = StringField("Country",validators=[DataRequired(),Length(max=250)])
    city = StringField("City",validators=[DataRequired(),Length(max=250)])
    description = TextAreaField("Description", validators=[Optional(),Length(max=500)])
    notes = TextAreaField("Notes", validators=[Optional(),Length(max=280)])
    image_url = StringField("Image", validators=[Optional(),Length(max=500),URL()])
    status = SelectField("Status",
                         choices=[("wishlist", "Wishlist"),
                                  ("planned", "Planned"),
                                  ("in_progress", "In Progress"),
                                  ("visited", "Visited")],
                         validators=[DataRequired()])
    priority = SelectField("Priority",
                           choices=[("high", "High"),
                                    ("medium", "Medium"),
                                    ("low", "Low")],
                                    validators=[DataRequired()])
    category = SelectField("Category",
                           choices=[("nature", "Nature"),
                                    ("culture", "Culture"),
                                    ("food", "Food"),
                                    ("adventure", "Adventure"),
                                    ("beach", "Beach"),
                                    ("history", "History")]
                           ,validators=[DataRequired()])
    planned_date = DateField("Date",format="%Y-%m-%d",validators=[Optional()])
    submit = SubmitField()


class DeleteForm(FlaskForm):
    # Used to provide CSRF protection for the delete POST request.
    submit = SubmitField()


class RegisterForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(),Length(max=250)])
    email = StringField("Email", validators=[DataRequired(),Email(),Length(max=225)])
    password = PasswordField("Password", validators=[DataRequired(),Length(min=8)])
    submit = SubmitField("Sign Me Up!")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(),Email(),Length(max=225)])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Let Me In!")