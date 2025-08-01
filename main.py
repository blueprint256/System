from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, flash
import os
# database
from models import db, User, Designer, Project, Client
from forms import UserForm, DesignerForm, FeedBack, ClientForm, RegisterForm, LoginForm
from ai_pipline import generate_image, generate_prompt, upload_image_to_cloudinary, save_project
from flask_login import LoginManager, current_user, login_user, login_required, logout_user

load_dotenv()

# flask application
app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("APP_SECRET")
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("DATABASE_URI")

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


## routes
@login_manager.user_loader
def user_loader(user_id):
    return User.query.get(int(user_id))


# Index route used for adding all types of users
@app.route("/")
@login_required
def index():
    form = UserForm()
    designer_form = DesignerForm()
    client_form = ClientForm()
    return render_template("index.html", form=form, designer_form=designer_form, client_form=client_form)


# Handling post requests for users
@app.route("/add_user", methods=["GET", "POST"])
@login_required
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
@login_required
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
@login_required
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
@login_required
def users():
    users = User.query.all()
    return render_template("users.html", users=users)


# handling the feedback from clients
@app.route("/feedback", methods=["GET", "POST"])
@login_required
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


# Dashboard route
@app.route("/dashboard")
@login_required
def dashboard():
    projects = Project.query.all()

    return render_template("dashboard.html", projects=projects)




#project sheet
@app.route("/project_sheet",methods=["GET","POST"])
def project_sheet():

    return render_template("project_sheet.html")






#authentication routes
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(first_name=form.first_name.data, last_name=form.last_name.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        try:
            db.session.commit()

        except Exception as e:
            db.session.rollback()
            flash(f"You encounter and error: {e}")
            return redirect(url_for("register"))

        return redirect(url_for("login"))
    # handle registration...
    return render_template('register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        print(form.email.data)
        user = User.query.filter_by(email=form.email.data).first()
        print(user)
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash("The login was successful")
            return redirect(url_for("index"))
        return redirect(url_for("login"))
    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for('login'))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
