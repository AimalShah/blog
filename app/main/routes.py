from flask import render_template, request
from app.main import bp
from app.models import Post, Category
from sqlalchemy import or_


@bp.route('/')
def home():
    # Get featured/recent posts
    featured_posts = Post.query.order_by(Post.created_at.desc()).limit(3).all()
    recent_posts = Post.query.order_by(Post.created_at.desc()).offset(3).limit(6).all()
    categories = Category.query.all()
    
    return render_template('main/home.html', 
                         title='Home',
                         featured_posts=featured_posts,
                         recent_posts=recent_posts,
                         categories=categories)


@bp.route('/search')
def search():
    query = request.args.get('q', '', type=str)
    page = request.args.get('page', 1, type=int)
    
    if query:
        posts = Post.query.filter(
            or_(
                Post.title.ilike(f'%{query}%'),
                Post.content.ilike(f'%{query}%'),
                Post.excerpt.ilike(f'%{query}%')
            )
        ).order_by(Post.created_at.desc()).paginate(
            page=page, per_page=9, error_out=False
        )
    else:
        posts = Post.query.filter(False).paginate(page=1, per_page=9, error_out=False)
    
    categories = Category.query.all()
    
    return render_template('main/search.html', 
                         title=f'Search: {query}' if query else 'Search',
                         posts=posts,
                         query=query,
                         categories=categories)


@bp.route('/about')
def about():
    return render_template('main/about.html', title='About')
