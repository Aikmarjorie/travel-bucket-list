from datetime import date
from flask import Flask, abort, render_template, redirect, url_for, flash
from flask_bootstrap import Bootstrap5
from flask_login import UserMixin, login_user, LoginManager, current_user, logout_user, login_required
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import relationship, DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Date, ForeignKey
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from forms import NewPlaceForm, RegisterForm, LoginForm, DeleteForm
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
app.config['SECRET_KEY'] = os.environ["FLASK_KEY"]
# os.environ.get("FLASK_KEY") também possível, resulta em None, JÁ [], se não encontrar levanta key erro.

# CREATE DB OBJECT:
db = SQLAlchemy(model_class=Base)

# CONNECT FLASK + SQLALCHEMY
db.init_app(app)

# CONFIGURE APP FLASK-LOGIN:
login_manager = LoginManager() # Creates a LoginManager.
login_manager.init_app(app) # Associates it to Flask app (init_app).

# FLASK-LOGIN USER LOADER CALLBACK:
@login_manager.user_loader
def load_user(user_id):
    return  db.session.get(User, user_id)

# CREATE MODELS:
class Place(db.Model):
    __tablename__ = "place_table" # child

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    country: Mapped[str] = mapped_column(String(250), nullable=False)
    city: Mapped[str] = mapped_column(String(250), nullable=False)
    place_name: Mapped[str | None] = mapped_column(String(250),nullable=True) # opcional no banco
    description: Mapped[str | None] = mapped_column(String(500),nullable=True) # opcional no banco
    notes: Mapped[str | None] = mapped_column(String(280),nullable=True) # opcional no banco
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True) # opcional no banco
    status: Mapped[str] = mapped_column(String(250),nullable=False)
    priority: Mapped[str] = mapped_column(String(250),nullable=False)
    category: Mapped[str] = mapped_column(String(250),nullable=False)
    planned_date: Mapped[date | None] = mapped_column(Date,nullable=True) # opcional no banco
    created_at: Mapped[date] = mapped_column(Date,nullable=False) # "Banco, essa coluna guarda valores do tipo Date."
    # Create foreign key + relationship with User:
    user_id: Mapped[int] = mapped_column(ForeignKey("user_table.id"),nullable=False) # nullable=False garante que um Place não pode existir sem um User associado.
    user: Mapped["User"] = relationship(back_populates="places") # agora Places tem um atributo user (place.user) > com backpopulates ambos são a mesma relação!
                                                                 # places -> "A qual User este Place pertence?".
class User(UserMixin,db.Model):
    __tablename__ = "user_table" # parent
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(250), nullable=False)
    email: Mapped[str] = mapped_column(String(225), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(500),nullable=False)
    # Create relationship with Place:
    places: Mapped[list["Place"]] = relationship(back_populates="user") # agora User tem um atributo Places (user.places) -> com backpopulates ambos são a mesma relação!
    # Sim, é interessante manter relacionamento bidirecional.           # user -> "Quais Places pertencem a este User?"
    # user.places → quais lugares esse usuário possui?
    # place.user → a qual usuário esse lugar pertence?

# CREATE TABLES:
with app.app_context():
    db.create_all()

# ROUTES / OBJECTS:
# Authentication routes:
@app.route("/register",methods=["GET","POST"])
def register(): # register.html
    form = RegisterForm()
    if form.validate_on_submit():

        # Check if user email is already present in the database.
        result = db.session.execute(db.select(User).where(User.email == form.email.data))
        user = result.scalar()

        if user:
            # User already exists
            flash("You've already signed up with that email, log in instead!")
            return redirect(url_for('login'))

        hashed_salted_password = generate_password_hash(form.password.data)

        new_user = User(
            name = form.name.data,
            email = form.email.data,
            password = hashed_salted_password
        )

        db.session.add(new_user)
        db.session.commit()
        # This line will authenticate the user with Flask-Login
        login_user(new_user)
        return redirect(url_for("my_places"))

    return render_template("register.html",form=form)

@app.route("/login",methods=["GET","POST"])
def login(): # login.html
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data
        password = form.password.data

        # Check if the email is already present in the database:
        result = db.session.execute(db.select(User).where(User.email == form.email.data))
        user = result.scalar()

        if not user:
            flash("That email does not exist, please try again.")
            return redirect(url_for("login"))
        elif not check_password_hash(user.password,password):
            flash("Password incorrect, please try again.")
            return redirect(url_for("login"))
        else:
            login_user(user)
            return redirect(url_for("my_places"))

    return render_template("login.html",form=form)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("home"))
    # usuário está logado:
    # clica em logout -> a rota faz logout
    # redireciona para home, fim. Não renderiza HTML, portanto, não precisa de um template.

# Simple CRUD routes:
@app.route("/")
def home(): # index.html
    return render_template("index.html")

@app.route("/places")
@login_required # ele esta logado? verificacao numero 1 OK
def my_places(): # places.html - (PASSO 2)
    # current_user -> quero os places desse usuário -> database -> somente os places pertencentes a ele
    # Filtro de ownership/dados: Quero selecionar Place onde o usuário desse Place é o usuário atualmente logado.
    # # Get only the places belonging to the current user -> esse comentario, deixar.
    result = db.session.execute(db.select(Place).where(Place.user == current_user)) # ou Place.user_id == current_user.id
    user_places = result.scalars().all()
    # current_user é o objeto User que representa a pessoa atualmente autenticada.
    # Place.user: o dono desse place
    # Place.user == current_user significa "o dono do Place é o usuário atualmente logado."

    # Delete form aqui? Porque o places.html precisa desse formulário para renderizar o Delete.
    # Form used by the delete buttons in places.html - > DEIXAR
    form = DeleteForm()

    total_places = len(user_places) # como se trata de uma lista de objetos Place, posso fazer len para o total de lugares
    total_wishlist = sum(1 for place in user_places if place.status == 'wishlist')
    total_visited = sum(1 for place in user_places if place.status == 'visited')
    total_in_progress = sum(1 for place in user_places if place.status == 'in_progress')
    total_planned = sum(1 for place in user_places if place.status == 'planned')

    return render_template("places.html",
                           places=user_places,
                           total_places=total_places,
                           total_wishlist=total_wishlist,
                           total_visited=total_visited,
                           total_in_progress=total_in_progress,
                           total_planned=total_planned,form=form)


@app.route("/places/<int:place_id>")
@login_required
def place(place_id): # place.html - (PASSO 3)
    # Procura o Place com este ID que também pertence a este usuário, ou seja:
    # "Dá-me o Place cujo id é place_id E cujo user_id é o usuário atualmente logado."
    place = db.session.execute(db.select(Place).where(Place.id == place_id,Place.user_id == current_user.id)).scalar_one_or_none()
    if place is None: # Se eu não encontrei esse Place, pare a execução desta rota imediatamente e responda com HTTP 404."
        abort(404)    # return sozinho não sabe qual a resposta eu quero dar (404).
    return render_template("place.html",place=place)


@app.route("/places/add",methods=["GET","POST"])
@login_required # só quem acessa essa rota é quem está logado
def add_place(): # place_form.html - (PASSO 1)
    form = NewPlaceForm()
    if form.validate_on_submit(): # Quando crio o new_place, o novo Place precisa ficar associado ao usuário que está logado.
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
            created_at = date.today(), # estou fazendo o sistema preencher, esse campo não vem do formulário
            user_id = current_user.id # OU user = current_user - O atributo user deste novo Place recebe o objeto User que está logado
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
@login_required
def edit_place(place_id): # place_form.html - (PASSO 4)
    # Procura o place com este ID que também pertence a este utilizador (Filtro ID + ownership):
    place_to_edit = db.session.execute(db.select(Place).where(Place.id == place_id, Place.user_id == current_user.id)).scalar_one_or_none()
    if place_to_edit is None:
        abort(404)
    # Pré-preenchimento do formulário:
    form = NewPlaceForm(
        place_name=place_to_edit.place_name,
        country=place_to_edit.country,
        city=place_to_edit.city,
        description=place_to_edit.description,
        notes=place_to_edit.notes,
        image_url=place_to_edit.image_url,
        status=place_to_edit.status,
        priority=place_to_edit.priority,
        category=place_to_edit.category,
        planned_date=place_to_edit.planned_date,
    )
    # created_at -> se eu colocar no form de edição, corre o risco de a data mudar e não ê o que quero

    # Se o usuário submeteu → pegar .data & Atualizar o objeto
    if form.validate_on_submit():
        place_to_edit.place_name = form.place_name.data # Expected type 'SQLCoreOperations[str] | str' (from '__set__'), got 'tuple[Any]' instead ?
        place_to_edit.country = form.country.data       # sem vírgula, senão vira uma tupla!! e o Model quer stringField
        place_to_edit.city = form.city.data
        place_to_edit.description = form.description.data
        place_to_edit.notes = form.notes.data
        place_to_edit.image_url = form.image_url.data
        place_to_edit.status = form.status.data
        place_to_edit.priority = form.priority.data
        place_to_edit.category = form.category.data
        place_to_edit.planned_date = form.planned_date.data
        # não tem sentido botar os campos gerados pelo sistema automaticamente...

        db.session.commit()
        return redirect(url_for("my_places"))
    return render_template("place_form.html",form=form,place=place_to_edit)

@app.route("/places/<int:place_id>/delete",methods=["POST"]) # ver se get ou post aqui
@login_required
def delete_place(place_id): # (PASSO 5)
    # Filtro + ownership
    place_to_delete = db.session.execute(db.select(Place).where(Place.id == place_id,Place.user_id == current_user.id)).scalar_one_or_none()
    if place_to_delete is None:
        abort(404)
    form = DeleteForm()
    if form.validate_on_submit():
        db.session.delete(place_to_delete)
        db.session.commit()
    return redirect(url_for("my_places"))
    # return render_template("places.html",form=form) -> é places que renderiza o formulário delete, portanto, não preciso renderizar novamente aqui.
    # Recebe o POST -> apaga -> redirect("/places"). Fim. Não precisa de template.
    # “After a successful deletion, I redirect the user back to their places list. If the resource doesn't exist or doesn't
    # belong to the authenticated user, the request is stopped with a 404 before the redirect.”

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
