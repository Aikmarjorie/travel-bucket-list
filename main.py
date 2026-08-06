from datetime import date
from flask import Flask, abort, render_template, redirect, url_for, flash, request
from flask_bootstrap import Bootstrap5
from flask_login import UserMixin, login_user, LoginManager, current_user, logout_user
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import relationship, DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Text, Date, ForeignKey
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from forms import NewPlaceForm, RegisterForm, LoginForm
import os
from dotenv import load_dotenv

load_dotenv()

# CREATE FLASK APP & BOOTSTRAP OBJECTS:
app = Flask(__name__)
Bootstrap5(app)

# CREATE BASE ORM:
class Base(DeclarativeBase):
    pass

# CONFIGURE DATABASE:
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get("DB_URI","sqlite:///travel_bucketlist.db")
app.config['SECRET_KEY'] = os.environ.get("FLASK_KEY")

# CREATE DB OBJECT:
db = SQLAlchemy(model_class=Base)

# CONNECT FLASK + SQLALCHEMY
db.init_app(app)

# CONFIGURE APP FLASK-LOGIN:
# login_manager = LoginManager() # Creates a LoginManager.
# login_manager.init_app(app) # Associates it to Flask app (init_app).
#
# # FLASK-LOGIN USER LOADER CALLBACK:
# @login_manager.user_loader
# def load_user(user_id):
#     return  db.session.get(User, user_id)

# CREATE MODELS:
class Place(db.Model):
    __tablename__ = "place_table" # child

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(250),nullable=False)
    country: Mapped[str] = mapped_column(String(250),nullable=False)
    city: Mapped[str] = mapped_column(String(250),nullable=False)
    description: Mapped[str] = mapped_column(String(500),nullable=True) # opcional no banco
    notes: Mapped[str] = mapped_column(String(280),nullable=True) # opcional no banco
    image_url: Mapped[str] = mapped_column(String(250), nullable=True) # opcional no banco
    status: Mapped[str] = mapped_column(String(250),nullable=False)
    priority: Mapped[str] = mapped_column(String(250),nullable=False)
    category: Mapped[str] = mapped_column(String(250),nullable=False)
    planned_date: Mapped[date] = mapped_column(Date,nullable=True) # opcional no banco
    created_at: Mapped[date] = mapped_column(Date,nullable=False)

class User(UserMixin,db.Model):
    __tablename__ = "user_table" # parent
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(250), nullable=False)
    email: Mapped[str] = mapped_column(String(225), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(500),nullable=False)
    created_at: Mapped[date] = mapped_column(Date,nullable=False)

# CREATE TABLES:
with app.app_context():
    db.create_all()

# ROUTES / OBJECTS:
# Authentication routes:
@app.route("/register",methods=["GET","POST"])
def register(): # register.html
    pass

@app.route("/login",methods=["GET","POST"])
def login(): # login.html
    pass

@app.route("/logout")
def logout():
    pass
    # usuário está logado:
    # clica em logout -> a rota faz logout
    # redireciona para home, fim. Não renderiza HTML, portanto, não precisa de um template.


# Simple CRUD routes:
@app.route("/")
def home(): # index.html
    # e os botões vêm daonde? humm...
    return render_template("index.html") # voltar aqui quando register e login já estiverem funcionando.
    # eu vou ter que ter alguma pagina principal onde alguem nao logado / registrado possa 'acessar'e seja apresentavel.
    # Tela bonita com uma frase.
    # Start building your dream travel bucket list.
    # Botão
    # Register & Login

@app.route("/places")
def my_places(): # places.html - (PASSO 2)

    pass
    # lista de lugares
    # Depois de fazer o login, venho para cá:
    # My Travel Bucket List
    # Total Places: 24
    # Visited: 9
    # In Progress: 2
    # Planned: 13

    # + Add Place

    # e abaixo... os cartões:
    # 📷 Paris
    # 🇫🇷 France
    # Status: Planned
    #
    # Outro cartão.
    # 📷 Kyoto
    # 🇯🇵 Japan
    # Visited

    # Essas informações fazem sentido aqui porque ajudam a pessoa a decidir:
    # "quero abrir Paris?"
    # "quero ver os lugares que ainda não visitei?"
    # "quantos lugares já completei?"

@app.route("/places/<int:place_id>")
def place(place_id): # place.html - (PASSO 3)
    pass # detalhes de UM lugar -> "a história de um lugar". Aqui sim entra tudo.
    # Na página /places:
    # Clico em Paris. -> abre uma página só daquele lugar(places/id): imagem grande, descrição, notas, data planejada, categoria, prioridade, status, botão Edit.
    # Mostra UM lugar.
    # Por exemplo:
    # Paris
    # imagem
    # descrição
    # notas
    # categoria
    # prioridade
    # status
    # Botão Edit

@app.route("/places/add",methods=["GET","POST"])
def add_place(): # place_form.html - (PASSO 1)
    pass
    # Clico em Add Place.
    # Preencho o formulário.
    # Salvo.
    # Volto para minha lista.
    # Vejo Machu Picchu aparecendo lá.
    # Dois meses depois eu viajo:
    # Volto para a app:
    # Abro Machu Picchu.
    # Mudo o status para Visited.
    # Talvez escreva uma nota:
    # "Valeu muito a pena acordar às 5h."

@app.route("/places/<int:place_id>/edit",methods=["GET","POST"])
def edit_place(place_id): # place_form.html - (PASSO 4)
    pass

@app.route("/places/<int:place_id>/delete",methods=["POST"]) # ver se get ou post aqui
def delete_place(place_id): # (PASSO 5)
    pass
    # Recebe o POST -> apaga -> redirect("/places"). Fim. Não precisa de template.


if __name__ == "__main__":
    app.run(debug=False, port=5001)

# Funcionalidades:
# Registrar utilizador.
# Login.
# Criar um lugar.
# Editar um lugar.
# Remover um lugar.
# Listar apenas os próprios lugares.
# Filtrar por:
# status
# categoria
# prioridade
# Adicionar notas.
