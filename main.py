import io
from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
# from sqlalchemy.orm import backref
from wtforms import StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired
import os
from openai import OpenAI
# cloudinary
import cloudinary
import cloudinary.uploader
# from cloudinary.utils import cloudinary_url
# import os
from huggingface_hub import InferenceClient


load_dotenv()

# from PIL import Image
# HUGGING FACE CLIENT
hugging_client = InferenceClient(
    provider="together",
    api_key=os.getenv("IMAGE_GEN_API_KEY"),
)

# Configuration
cloudinary.config(
    cloud_name=os.getenv("CLOUD_NAME"),
    api_key="434993821864983",
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),  # Click 'View API Keys' above to copy your API secret
    secure=True
)

# end of cloudinary
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

# flask application
app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("APP_SECRET")
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("DATABASE_URI")

db = SQLAlchemy()

db.init_app(app)


# system user model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), index=True, unique=False)
    last_name = db.Column(db.String(50), index=True, unique=False)
    email = db.Column(db.String(150), index=True, unique=False)
    img = db.Column(db.Text, index=True,
                    default="https://thumbs.dreamstime.com/b/user-profile-grey-icon-web-avatar-employee-symbol-user-profile-grey-icon-web-avatar-employee-symbol-sign-illustration-design-191067342.jpg")


# designer model
class Designer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), index=True, unique=False)
    last_name = db.Column(db.String(50), index=True, unique=False)
    email = db.Column(db.String(150), index=True, unique=False)
    img = db.Column(db.Text, index=True,
                    default="https://thumbs.dreamstime.com/b/user-profile-grey-icon-web-avatar-employee-symbol-user-profile-grey-icon-web-avatar-employee-symbol-sign-illustration-design-191067342.jpg")
    # projects=db.relationship("Project",backref="designer",lazy=True)


# client model
class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), index=True, unique=True)
    contact = db.Column(db.String(10), index=True, unique=True)
    email = db.Column(db.String(60), index=True, unique=True)
    img = db.Column(db.Text, index=True,
                    default="https://thumbs.dreamstime.com/b/user-profile-grey-icon-web-avatar-employee-symbol-user-profile-grey-icon-web-avatar-employee-symbol-sign-illustration-design-191067342.jpg")
    # projects = db.relationship('Project',backref="client",lazy=True)


# project model
class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    campaign_name = db.Column(db.String(100), index=True, unique=True)
    details = db.Column(db.Text, index=True, unique=False)
    generated_slogan = db.Column(db.Text, index=True, unique=False)
    image_url = db.Column(db.Text, index=True, unique=True)
    # designer_id=db.Column(db.Integer,db.ForeignKey('designer.id'))
    # client_id = db.Column(db.Integer,db.ForeignKey('client.id'))


# form model
class UserForm(FlaskForm):
    first_name = StringField('First Name', validators=[DataRequired()])
    last_name = StringField('Last Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired()])
    submit = SubmitField('Submit')


# designer form
class DesignerForm(FlaskForm):
    first_name = StringField("First Name", validators=[DataRequired()])
    last_name = StringField("Last Name", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired()])
    submit = SubmitField("Add")


# feedback form
class FeedBack(FlaskForm):
    campaign_name = StringField("Campaign", validators=[DataRequired()])
    details = TextAreaField("Details", validators=[DataRequired()])
    submit = SubmitField("Send")


# Client form
class ClientForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    contact = StringField("Contact", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired()])
    submit = SubmitField("Add")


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
        # Generating chatgpt prompt for rules the designer is supposed to use
        try:
            completion = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        'role': 'user',
                        'content': f'Create for me a social media campaign list of slogans for this: \'{form.details.data}\'. And please remember no emojis allowed.'
                    }
                ]
            )

            prompt = completion.choices[0].message.content

        except Exception as e:
            print(e)
            flash(f"{e}")

        # generating the image assuming the prompt was successful
        try:
            # output is a PIL.Image object
            image = hugging_client.text_to_image(
                f"Generate an image that embodies this text:{prompt} but the image should be just a poster with no text just visuals of the product being explained ",
                model="black-forest-labs/FLUX.1-dev",
            )
        except Exception as e:
            print(e)
            flash(f"{e}")

        # upload of image to cloudinary
        try:
            # Step 4: Upload to Cloudinary
            buffer = io.BytesIO()
            image.save(buffer, format="PNG")
            buffer.seek(0)

            upload_result = cloudinary.uploader.upload(
                buffer,
                folder="ai_images",
                public_id=form.campaign_name.data,
                overwrite=True,
                resource_type="image"
            )
            image_url = upload_result["secure_url"]
            print(image_url)
        except Exception as e:
            flash(f"{e}")
        project = Project(campaign_name=form.campaign_name.data, details=form.details.data, generated_slogan=prompt,
                          image_url=image_url)
        db.session.add(project)
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            flash(f"{e}")
        return redirect(url_for("feedback"))
    return render_template("feedback.html", form=form)


@app.route("/dashboard")
def dashboard():
    projects = Project.query.all()

    return render_template("dashboard.html", projects=projects)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
