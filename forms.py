from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, TextAreaField, DateField, PasswordField, SelectField
from wtforms.validators import DataRequired, Email, URL

class NewPlaceForm(FlaskForm):
    place_name = StringField("Place Name")
    country = StringField("Country",validators=[DataRequired()])
    city = StringField("City",validators=[DataRequired()])
    description = TextAreaField("Description")
    notes = TextAreaField("Notes")
    image_url = StringField("Image") # URL(): Essa string precisa parecer uma URL - isso ,validators=[URL()] fez o codigo quebrar, add depois isso.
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
    planned_date = DateField("Date",format="%Y-%m-%d")
    submit = SubmitField()

class DeleteForm(FlaskForm):
    submit = SubmitField()

# Uma regra prática que uso é: nos SelectFields... choices= ("valor_salvo", "texto_mostrado")
# Código, banco de dados e variáveis → minúsculas (snake_case quando tiver mais de uma palavra).
# Texto que o usuário vê → com maiúsculas e formatação agradável.

# Colocando format na date, depois eu não preciso mais me preocupar com isso, quando eu criar o meu objeto evito dores de cabeça na
# hora de salvar no banco.

# Create a form to register new users
class RegisterForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(),Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Sign Me Up!")

# Create a form to login existing users
class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(),Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Let Me In!")