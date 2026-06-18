from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, Optional

class PasswordForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), Length(max=100)])
    username = StringField('Username', validators=[DataRequired(), Length(max=100)])
    password = PasswordField('Password', validators=[DataRequired()])
    url = StringField('URL', validators=[Optional(), Length(max=255)])
    notes = TextAreaField('Notes', validators=[Optional()])
    category = SelectField('Category', choices=[
        ('general', 'General'),
        ('social', 'Social Media'),
        ('email', 'Email'),
        ('banking', 'Banking'),
        ('shopping', 'Shopping'),
        ('work', 'Work')
    ], default='general')
    submit = SubmitField('Save Password')
