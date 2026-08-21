from datetime import date
from flask import Flask, abort, render_template, redirect, url_for, flash
from flask_bootstrap import Bootstrap5
from flask_login import UserMixin, login_user, LoginManager, current_user, logout_user, login_required
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import relationship, DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Date, ForeignKey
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
# DB_URI can be changed through an environment variable for deployment.
# SQLite is used locally by default.
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get("DB_URI","sqlite:///travel_bucketlist.db")
app.config['SECRET_KEY'] = os.environ["FLASK_KEY"]

# CREATE DB OBJECT:
db = SQLAlchemy(model_class=Base)

# CONNECT FLASK + SQLALCHEMY:
db.init_app(app)

# CONFIGURE APP FLASK-LOGIN:
login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.login_message = "Please log in to continue."
login_manager.init_app(app)

# FLASK-LOGIN USER LOADER CALLBACK:
# Flask-Login uses this function to reload the logged-in user from the database.
@login_manager.user_loader
def load_user(user_id):
    return  db.session.get(User, user_id)

# CREATE MODELS:
class Place(db.Model):
    __tablename__ = "place_table"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    country: Mapped[str] = mapped_column(String(250), nullable=False)
    city: Mapped[str] = mapped_column(String(250), nullable=False)
    place_name: Mapped[str | None] = mapped_column(String(250),nullable=True)
    description: Mapped[str | None] = mapped_column(String(500),nullable=True)
    notes: Mapped[str | None] = mapped_column(String(280),nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    status: Mapped[str] = mapped_column(String(250),nullable=False)
    priority: Mapped[str] = mapped_column(String(250),nullable=False)
    category: Mapped[str] = mapped_column(String(250),nullable=False)
    planned_date: Mapped[date | None] = mapped_column(Date,nullable=True)
    created_at: Mapped[date] = mapped_column(Date,nullable=False)

    # Each Place belongs to exactly one User.
    user_id: Mapped[int] = mapped_column(ForeignKey("user_table.id"),nullable=False)
    user: Mapped["User"] = relationship(back_populates="places")

class User(UserMixin,db.Model):
    __tablename__ = "user_table"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(250), nullable=False)
    email: Mapped[str] = mapped_column(String(225), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(500),nullable=False)

    # One User can have multiple Places.
    places: Mapped[list["Place"]] = relationship(back_populates="user")

# CREATE TABLES:
# Creates missing tables automatically when the application starts.
with app.app_context():
    db.create_all()

# ROUTES:
@app.route("/register",methods=["GET","POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("my_places"))

    form = RegisterForm()
    if form.validate_on_submit():

        # Prevent duplicate accounts using the same email.
        result = db.session.execute(db.select(User).where(User.email == form.email.data))
        user = result.scalar()

        if user:
            flash("You've already signed up with that email, log in instead!")
            return redirect(url_for('login'))

        # Store a password hash instead of the user's plain-text password.
        hashed_salted_password = generate_password_hash(form.password.data)

        new_user = User(
            name = form.name.data,
            email = form.email.data,
            password = hashed_salted_password
        )

        db.session.add(new_user)
        db.session.commit()

        # Log the user in immediately after successful registration.
        login_user(new_user)
        return redirect(url_for("my_places"))

    return render_template("register.html",form=form)

@app.route("/login",methods=["GET","POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("my_places"))

    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data
        password = form.password.data

        # Find the user by email, then verify the submitted password against its stored hash.
        result = db.session.execute(db.select(User).where(User.email == email))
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

# Simple CRUD routes:
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/places")
@login_required
def my_places():
    # Get only the places belonging to the current user
    result = db.session.execute(db.select(Place).where(Place.user == current_user))
    user_places = result.scalars().all()

    form = DeleteForm()

    total_places = len(user_places)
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
def place(place_id):
    # Check both the place ID and ownership to prevent users from accessing
    # another user's destination by changing the URL.
    place = db.session.execute(db.select(Place).where(Place.id == place_id,Place.user_id == current_user.id)).scalar_one_or_none()
    if place is None:
        abort(404)

    return render_template("place.html",place=place)


@app.route("/places/add",methods=["GET","POST"])
@login_required
def add_place():
    form = NewPlaceForm()
    if form.validate_on_submit():
        new_place = Place(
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

            # These fields are controlled by the application, not submitted by the user.
            created_at = date.today(),
            user_id = current_user.id
        )

        db.session.add(new_place)
        db.session.commit()
        return redirect(url_for("my_places"))

    return render_template("place_form.html", form=form)


@app.route("/places/<int:place_id>/edit",methods=["GET","POST"])
@login_required
def edit_place(place_id):
    # Check both the place ID and ownership before allowing access.
    place_to_edit = db.session.execute(db.select(Place).where(Place.id == place_id, Place.user_id == current_user.id)).scalar_one_or_none()
    if place_to_edit is None:
        abort(404)

    # Pre-fill the form with the existing destination data.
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

    # Only user-editable fields are updated.
    # System-controlled fields such as user_id and created_at remain unchanged.
    if form.validate_on_submit():
        place_to_edit.place_name = form.place_name.data
        place_to_edit.country = form.country.data
        place_to_edit.city = form.city.data
        place_to_edit.description = form.description.data
        place_to_edit.notes = form.notes.data
        place_to_edit.image_url = form.image_url.data
        place_to_edit.status = form.status.data
        place_to_edit.priority = form.priority.data
        place_to_edit.category = form.category.data
        place_to_edit.planned_date = form.planned_date.data

        db.session.commit()
        return redirect(url_for("my_places"))

    return render_template("place_form.html",form=form,place=place_to_edit)

@app.route("/places/<int:place_id>/delete",methods=["POST"])
@login_required
def delete_place(place_id):
    # Check both the place ID and ownership before deleting the destination.
    place_to_delete = db.session.execute(db.select(Place).where(Place.id == place_id,Place.user_id == current_user.id)).scalar_one_or_none()
    if place_to_delete is None:
        abort(404)
    form = DeleteForm()
    if form.validate_on_submit():
        db.session.delete(place_to_delete)
        db.session.commit()
    return redirect(url_for("my_places"))


if __name__ == "__main__":
    app.run(debug=False, port=5001)


