from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db =SQLAlchemy()



# system user model
class User(UserMixin,db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), index=True, unique=False)
    last_name = db.Column(db.String(50), index=True, unique=False)
    email = db.Column(db.String(150), index=True, unique=False)
    password_hash = db.Column(db.String(300))
    img = db.Column(db.Text, index=True,
                    default="https://thumbs.dreamstime.com/b/user-profile-grey-icon-web-avatar-employee-symbol-user-profile-grey-icon-web-avatar-employee-symbol-sign-illustration-design-191067342.jpg")

    def set_password(self,password):
        self.password_hash= generate_password_hash(password)

    def check_password(self,password):
        return check_password_hash(self.password_hash,password)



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
