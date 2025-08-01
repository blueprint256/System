import io
from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, flash
import os
import cloudinary.uploader
from utils import hugging_client,client,cloudinary
#database
from models import db,User,Designer,Project,Client
from forms import UserForm,DesignerForm,FeedBack,ClientForm
from ai_pipline import generate_image,generate_prompt,upload_image_to_cloudinary,save_project

load_dotenv()

# flask application
app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("APP_SECRET")
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("DATABASE_URI")

db.init_app(app)

## routes

# Index route used for adding all types of users
@app.route("/")
def index():
    form = UserForm()
    designer_form = DesignerForm()
    client_form = ClientForm()
    return render_template("index.html", form=form, designer_form=designer_form, client_form=client_form)


# Handling post requests for users
@app.route("/add_user", methods=["GET", "POST"])
def add_user():
    form = UserForm()
    if form.validate_on_submit():
        user = User(first_name=form.first_name.data, last_name=form.last_name.data, email=form.email.data)
        db.session.add(user)
        try:
            db.session.commit()
        except Exception as e:
            print(e)
            db.session.rollback()
    print(form.first_name.data, form.last_name.data, form.email.data)

    return redirect(url_for('index'))


# Designers route, handling post requests
@app.route("/designers", methods=["GET", "POST"])
def designers():
    form = DesignerForm()
    designers = Designer.query.all()
    if form.validate_on_submit():
        print(form.first_name.data, form.last_name.data, form.email.data)
        designer = Designer(first_name=form.first_name.data, last_name=form.last_name.data, email=form.email.data)
        db.session.add(designer)
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            flash(f"You encountered: {e}")
        return redirect(url_for("index"))
    return render_template("designers.html", designers=designers)


# getting clients and displaying them as well as handling post requests
@app.route("/clients", methods=["GET", "POST"])
def clients():
    form = ClientForm()
    clients = Client.query.all()
    if form.validate_on_submit():
        print(form.name.data, form.contact.data, form.email.data)
        client = Client(name=form.name.data, contact=form.contact.data, email=form.email.data)
        db.session.add(client)
        try:
            db.session.commit()
        except Exception as e:
            print(e)
            db.session.rollback()
            flash(f"You encountered :{e}")

        return redirect(url_for("index"))
    return render_template("clients.html", clients=clients)


# Getting users and displaying them
@app.route("/users")
def users():
    users = User.query.all()
    return render_template("users.html", users=users)


# handling the feedback from clients
@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    form = FeedBack()

    if form.validate_on_submit():
        try:
            prompt = generate_prompt(form.details.data)
            image = generate_image(prompt)
            image_url = upload_image_to_cloudinary(image, form.campaign_name.data)
            save_project(form.campaign_name.data, form.details.data, prompt, image_url)
            flash("Project created successfully!")
            return redirect(url_for("feedback"))

        except RuntimeError as e:
            flash(str(e))
            print(e)

    return render_template("feedback.html", form=form)

#Dashboard route
@app.route("/dashboard")
def dashboard():
    projects = Project.query.all()

    return render_template("dashboard.html", projects=projects)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
