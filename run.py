from app import create_app, db
from app.models import User, Post, Comment, Category

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Post': Post,
        'Comment': Comment,
        'Category': Category
    }

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Create default categories if they don't exist
        if Category.query.count() == 0:
            categories = [
                Category(name='Technology', slug='technology', description='Tech news and tutorials'),
                Category(name='Lifestyle', slug='lifestyle', description='Life tips and experiences'),
                Category(name='Travel', slug='travel', description='Travel stories and guides'),
                Category(name='Food', slug='food', description='Recipes and food reviews'),
                Category(name='Programming', slug='programming', description='Coding tutorials and tips'),
            ]
            for cat in categories:
                db.session.add(cat)
            db.session.commit()
            print('Default categories created!')
    
    app.run(debug=True, host='0.0.0.0', port=5000)
