from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, FileField
from wtforms.validators import DataRequired, Length, EqualTo


class LoginForm(FlaskForm):
    username = StringField('Brukernavn', validators=[DataRequired()])
    password = PasswordField('Passord', validators=[DataRequired()])
    submit = SubmitField('Logg inn')


class RegistrationForm(FlaskForm):
    username = StringField(
        'Brukernavn',
        validators=[DataRequired(), Length(min=3, max=50)],
    )
    password = PasswordField(
        'Passord',
        validators=[DataRequired(), Length(min=6)],
    )
    confirm_password = PasswordField(
        'Bekreft passord',
        validators=[DataRequired(), EqualTo('password')],
    )
    submit = SubmitField('Registrer')


class UploadForm(FlaskForm):
    photos = FileField('Velg bilder', validators=[DataRequired()])
    submit = SubmitField('Last opp')
