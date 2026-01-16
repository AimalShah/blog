from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, SelectField, SubmitField, HiddenField
from wtforms.validators import DataRequired, Length, Optional


class PostForm(FlaskForm):
    title = StringField('Title', validators=[
        DataRequired(message='Title is required'),
        Length(min=5, max=200, message='Title must be between 5 and 200 characters')
    ])
    category = SelectField('Category', coerce=int)
    excerpt = TextAreaField('Excerpt (optional)', validators=[
        Optional(),
        Length(max=500, message='Excerpt must be less than 500 characters')
    ])
    featured_image = FileField('Featured Image', validators=[
        Optional(),
        FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'webp'], 'Only images are allowed!')
    ])
    content = HiddenField('Content', validators=[
        DataRequired(message='Content is required')
    ])
    submit = SubmitField('Publish Post')


class CommentForm(FlaskForm):
    content = TextAreaField('Your Comment', validators=[
        DataRequired(),
        Length(min=1, max=1000, message='Comment must be between 1 and 1000 characters')
    ])
    submit = SubmitField('Post Comment')
