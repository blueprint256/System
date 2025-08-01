from flask_wtf import FlaskForm
from wtforms import StringField,SubmitField,TextAreaField
from wtforms.validators import DataRequired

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

