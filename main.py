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
    country: Mapped[str] = mapped_column(String(250), nullable=False)
    city: Mapped[str] = mapped_column(String(250), nullable=False)
    place_name: Mapped[str] = mapped_column(String(250),nullable=True) # opcional no banco
    description: Mapped[str] = mapped_column(String(500),nullable=True) # opcional no banco
    notes: Mapped[str] = mapped_column(String(280),nullable=True) # opcional no banco
    image_url: Mapped[str] = mapped_column(String(250), nullable=True) # opcional no banco
    status: Mapped[str] = mapped_column(String(250),nullable=False)
    priority: Mapped[str] = mapped_column(String(250),nullable=False)
    category: Mapped[str] = mapped_column(String(250),nullable=False)
    planned_date: Mapped[date] = mapped_column(Date,nullable=True) # opcional no banco
    created_at: Mapped[date] = mapped_column(Date,nullable=False) # "Banco, essa coluna guarda valores do tipo Date."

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
    result = db.session.execute(db.select(Place))
    places = result.scalars().all() # retorna uma lista de objetos Place

    total_places = len(places) # como se trata de uma lista de objetos Place, posso fazer len para o total de lugares
    total_wishlist = sum(1 for place in places if place.status == 'wishlist')
    total_visited = sum(1 for place in places if place.status == 'visited')
    total_in_progress = sum(1 for place in places if place.status == 'in_progress')
    total_planned = sum(1 for place in places if place.status == 'planned')

    return render_template("places.html",
                           places=places,
                           total_places=total_places,
                           total_wishlist=total_wishlist,
                           total_visited=total_visited,
                           total_in_progress=total_in_progress,
                           total_planned=total_planned)


@app.route("/places/<int:place_id>")
def place(place_id): # place.html - (PASSO 3)
    place = db.get_or_404(Place,place_id)
    return render_template("place.html",place=place)
    # detalhes de UM lugar -> "a história de um lugar". Aqui sim entra tudo.
    # Na página /places:
    # Clico em Paris. -> abre uma página só daquele lugar(places/id): imagem grande, descrição, notas, data planejada, categoria, prioridade, status, botão Edit.
    # Mostra UM lugar.

@app.route("/places/add",methods=["GET","POST"])
def add_place(): # place_form.html - (PASSO 1)
    form = NewPlaceForm()
    if form.validate_on_submit():
        print("ENTROU NO IF")
        new_place = Place( # não inseri nem id nem created_at porque esses campos devem ser preenchidos automaticamente pelo sistema. Correto?
            place_name = form.place_name.data,
            country = form.country.data,
            city = form.city.data,
            description = form.description.data,
            notes = form.notes.data,
            image_url = form.image_url.data,
            status = form.status.data,
            priority = form.priority.data,
            category = form.category.data,
            planned_date = form.planned_date.data,
            created_at = date.today() # estou fazendo o sistema preencher, esse campo não vem do formulário
        )
        # strftime("%B %d, %Y") transforma numa string a data, mas no meu model, eu tenho DateField, não StringField, devo usar isso só lá no template.
        db.session.add(new_place)
        db.session.commit()
        return redirect(url_for("my_places"))

    return render_template("place_form.html", form=form)

    # GET -> Entregue-me um formulário vazio
    # POST -> Aqui estão os dados preenchidos; processe-os.
    # Antes do commit:
    # Python → tem os dados, não tem o ID gerado
    # Depois do commit:
    # Banco → gerou o ID
    # Python → recebe o ID de volta
    # Esse é justamente o motivo de você não colocar id na rota.
    # O id não é uma informação que o usuário fornece e nem uma decisão da sua lógica de negócio; é uma identidade técnica do registro.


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
