from flask import render_template, redirect, url_for, flash, request, abort, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.posts import bp
from app.posts.forms import PostForm, CommentForm
from app.models import Post, Category, Comment
from app.extensions import db
from datetime import datetime
import os
import uuid


def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_image(file):
    """Save uploaded image and return the filename."""
    if file and allowed_file(file.filename):
        # Generate unique filename
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        
        # Ensure upload directory exists
        upload_dir = os.path.join(current_app.root_path, 'static', 'uploads')
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save file
        file.save(os.path.join(upload_dir, filename))
        return filename
    return None


@bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    posts = Post.query.order_by(Post.created_at.desc()).paginate(
        page=page, per_page=9, error_out=False
    )
    categories = Category.query.all()
    return render_template('posts/index.html', 
                         title='All Posts', 
                         posts=posts, 
                         categories=categories)


@bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    form = PostForm()
    form.category.choices = [(0, 'Select Category')] + [
        (c.id, c.name) for c in Category.query.order_by(Category.name).all()
    ]
    
    if form.validate_on_submit():
        # Generate unique slug
        base_slug = Post.generate_slug(form.title.data)
        slug = base_slug
        counter = 1
        while Post.query.filter_by(slug=slug).first():
            slug = f"{base_slug}-{counter}"
            counter += 1
        
        # Handle image upload
        image_filename = None
        if form.featured_image.data:
            image_filename = save_image(form.featured_image.data)
        
        post = Post(
            title=form.title.data,
            slug=slug,
            content=form.content.data,
            excerpt=form.excerpt.data if form.excerpt.data else None,
            featured_image=image_filename,
            author_id=current_user.id,
            category_id=form.category.data if form.category.data != 0 else None
        )
        db.session.add(post)
        db.session.commit()
        flash('Your post has been published!', 'success')
        return redirect(url_for('posts.detail', slug=post.slug))
    
    return render_template('posts/create.html', title='Create Post', form=form)


@bp.route('/<slug>')
def detail(slug):
    post = Post.query.filter_by(slug=slug).first_or_404()
    form = CommentForm()
    comments = Comment.query.filter_by(post_id=post.id).order_by(Comment.created_at.desc()).all()
    return render_template('posts/detail.html', 
                         title=post.title, 
                         post=post, 
                         form=form,
                         comments=comments)


@bp.route('/<slug>/edit', methods=['GET', 'POST'])
@login_required
def edit(slug):
    post = Post.query.filter_by(slug=slug).first_or_404()
    
    if post.author_id != current_user.id:
        flash('You can only edit your own posts.', 'error')
        abort(403)
    
    form = PostForm()
    form.category.choices = [(0, 'Select Category')] + [
        (c.id, c.name) for c in Category.query.order_by(Category.name).all()
    ]
    
    if form.validate_on_submit():
        post.title = form.title.data
        post.content = form.content.data
        post.excerpt = form.excerpt.data if form.excerpt.data else None
        post.category_id = form.category.data if form.category.data != 0 else None
        post.updated_at = datetime.utcnow()
        
        # Handle image upload
        if form.featured_image.data:
            # Delete old image if exists
            if post.featured_image:
                old_image_path = os.path.join(current_app.root_path, 'static', 'uploads', post.featured_image)
                if os.path.exists(old_image_path):
                    os.remove(old_image_path)
            post.featured_image = save_image(form.featured_image.data)
        
        # Update slug if title changed
        if Post.generate_slug(form.title.data) != post.slug:
            base_slug = Post.generate_slug(form.title.data)
            slug = base_slug
            counter = 1
            while Post.query.filter(Post.slug == slug, Post.id != post.id).first():
                slug = f"{base_slug}-{counter}"
                counter += 1
            post.slug = slug
        
        db.session.commit()
        flash('Your post has been updated!', 'success')
        return redirect(url_for('posts.detail', slug=post.slug))
    
    elif request.method == 'GET':
        form.title.data = post.title
        form.content.data = post.content
        form.excerpt.data = post.excerpt
        form.category.data = post.category_id if post.category_id else 0
    
    return render_template('posts/edit.html', title='Edit Post', form=form, post=post)


@bp.route('/<slug>/delete', methods=['POST'])
@login_required
def delete(slug):
    post = Post.query.filter_by(slug=slug).first_or_404()
    
    if post.author_id != current_user.id:
        flash('You can only delete your own posts.', 'error')
        abort(403)
    
    # Delete featured image if exists
    if post.featured_image:
        image_path = os.path.join(current_app.root_path, 'static', 'uploads', post.featured_image)
        if os.path.exists(image_path):
            os.remove(image_path)
    
    db.session.delete(post)
    db.session.commit()
    flash('Your post has been deleted.', 'info')
    return redirect(url_for('posts.index'))


@bp.route('/<slug>/comment', methods=['POST'])
@login_required
def add_comment(slug):
    post = Post.query.filter_by(slug=slug).first_or_404()
    form = CommentForm()
    
    if form.validate_on_submit():
        comment = Comment(
            content=form.content.data,
            author_id=current_user.id,
            post_id=post.id
        )
        db.session.add(comment)
        db.session.commit()
        flash('Your comment has been added!', 'success')
    
    return redirect(url_for('posts.detail', slug=slug))


@bp.route('/comment/<int:comment_id>/delete', methods=['POST'])
@login_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    post_slug = comment.post.slug
    
    if comment.author_id != current_user.id:
        flash('You can only delete your own comments.', 'error')
        abort(403)
    
    db.session.delete(comment)
    db.session.commit()
    flash('Your comment has been deleted.', 'info')
    return redirect(url_for('posts.detail', slug=post_slug))


@bp.route('/category/<slug>')
def category(slug):
    category = Category.query.filter_by(slug=slug).first_or_404()
    page = request.args.get('page', 1, type=int)
    posts = Post.query.filter_by(category_id=category.id)\
        .order_by(Post.created_at.desc())\
        .paginate(page=page, per_page=9, error_out=False)
    categories = Category.query.all()
    return render_template('posts/index.html', 
                         title=f'Category: {category.name}', 
                         posts=posts, 
                         categories=categories,
                         current_category=category)
