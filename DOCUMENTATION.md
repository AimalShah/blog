# Flask Blog Application - Technical Documentation

## Table of Contents
1. [Application Flow](#application-flow)
2. [Feature Functionality](#feature-functionality)
3. [OOP Concepts Used](#oop-concepts-used)
4. [Class Explanations](#class-explanations)
5. [Blueprint Architecture](#blueprint-architecture)
6. [Database Relationships](#database-relationships)

---

## Application Flow

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER (Browser)                           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Flask Application                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │    Auth     │  │    Posts    │  │    Main     │             │
│  │  Blueprint  │  │  Blueprint  │  │  Blueprint  │             │
│  └─────────────┘  └─────────────┘  └─────────────┘             │
│         │                │                │                      │
│         └────────────────┼────────────────┘                      │
│                          ▼                                       │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    SQLAlchemy ORM                            ││
│  │   User  │  Post  │  Comment  │  Category                    ││
│  └─────────────────────────────────────────────────────────────┘│
│                          │                                       │
└──────────────────────────┼───────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                    SQLite Database                               │
│         users  │  posts  │  comments  │  categories             │
└─────────────────────────────────────────────────────────────────┘
```

### Request-Response Cycle

```
1. User Request → Flask Router
2. Router → Blueprint Handler (auth/posts/main)
3. Handler → Form Validation (Flask-WTF)
4. Handler → Database Operations (SQLAlchemy)
5. Handler → Template Rendering (Jinja2)
6. Response → User Browser
```

---

## Feature Functionality

### 1. User Authentication Flow

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Register   │ ──► │   Validate   │ ──► │  Hash Pass   │
│     Form     │     │    Input     │     │  Save User   │
└──────────────┘     └──────────────┘     └──────────────┘
                                                 │
                                                 ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│    Login     │ ◄── │   Redirect   │ ◄── │   Success    │
│     Page     │     │   to Login   │     │   Message    │
└──────────────┘     └──────────────┘     └──────────────┘
        │
        ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Validate   │ ──► │   Verify     │ ──► │  Create      │
│ Credentials  │     │   Password   │     │  Session     │
└──────────────┘     └──────────────┘     └──────────────┘
        │                                        │
        ▼                                        ▼
┌──────────────┐                          ┌──────────────┐
│    Error     │                          │   Redirect   │
│   Message    │                          │   to Home    │
└──────────────┘                          └──────────────┘
```

**Key Functions:**
- `register()`: Creates new user with hashed password
- `login()`: Validates credentials and creates session
- `logout()`: Destroys user session
- `check_password()`: Verifies password hash

### 2. Post CRUD Flow

```
CREATE:
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  New Post   │ ──► │  Validate   │ ──► │  Generate   │
│    Form     │     │   Fields    │     │    Slug     │
└─────────────┘     └─────────────┘     └─────────────┘
                                               │
                                               ▼
                                        ┌─────────────┐
                                        │  Save Post  │
                                        │  Redirect   │
                                        └─────────────┘

READ:
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Request    │ ──► │   Query     │ ──► │   Render    │
│   /posts    │     │  Database   │     │  Template   │
└─────────────┘     └─────────────┘     └─────────────┘

UPDATE:
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Edit Form  │ ──► │   Check     │ ──► │   Update    │
│  Submission │     │  Ownership  │     │   Record    │
└─────────────┘     └─────────────┘     └─────────────┘

DELETE:
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Delete    │ ──► │   Check     │ ──► │   Remove    │
│   Request   │     │  Ownership  │     │   Record    │
└─────────────┘     └─────────────┘     └─────────────┘
```

### 3. Comment System Flow

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   View Post  │ ──► │   Check if   │ ──► │   Show       │
│    Detail    │     │  Logged In   │     │  Comment Form│
└──────────────┘     └──────────────┘     └──────────────┘
                            │
                     (Not Logged In)
                            │
                            ▼
                     ┌──────────────┐
                     │   Show       │
                     │  Login Link  │
                     └──────────────┘
```

### 4. Search Flow

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Search     │ ──► │   Query      │ ──► │   Filter     │
│    Input     │     │   Parameter  │     │   Posts      │
└──────────────┘     └──────────────┘     └──────────────┘
                                                 │
                                                 ▼
                                          ┌──────────────┐
                                          │   Display    │
                                          │   Results    │
                                          └──────────────┘
```

**Search Query Logic:**
```python
Post.query.filter(
    or_(
        Post.title.ilike(f'%{query}%'),
        Post.content.ilike(f'%{query}%'),
        Post.excerpt.ilike(f'%{query}%')
    )
)
```

---

## OOP Concepts Used

### 1. Encapsulation

**Definition:** Bundling data and methods that operate on that data within a single unit (class).

**Where Used:**

| Class | Encapsulated Data | Methods |
|-------|-------------------|---------|
| `User` | `password_hash`, `email`, `username` | `set_password()`, `check_password()` |
| `Post` | `title`, `content`, `slug` | `generate_slug()`, `get_excerpt()` |

**Example:**
```python
class User(UserMixin, db.Model):
    # Private data (encapsulated)
    password_hash = db.Column(db.String(256), nullable=False)
    
    # Public interface to modify private data
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
```

The `password_hash` is never directly accessed; instead, `set_password()` and `check_password()` provide controlled access.

---

### 2. Inheritance

**Definition:** A mechanism where a new class inherits properties and methods from an existing class.

**Where Used:**

| Child Class | Parent Classes | Inherited Features |
|-------------|----------------|-------------------|
| `User` | `UserMixin`, `db.Model` | Authentication methods, ORM capabilities |
| `Post` | `db.Model` | ORM capabilities (query, save, delete) |
| `Comment` | `db.Model` | ORM capabilities |
| `Category` | `db.Model` | ORM capabilities |
| `RegistrationForm` | `FlaskForm` | Form validation, CSRF protection |
| `LoginForm` | `FlaskForm` | Form validation, CSRF protection |
| `PostForm` | `FlaskForm` | Form validation, CSRF protection |
| `CommentForm` | `FlaskForm` | Form validation, CSRF protection |

**Example:**
```python
# User inherits from TWO parent classes (Multiple Inheritance)
class User(UserMixin, db.Model):
    # From UserMixin: is_authenticated, is_active, get_id()
    # From db.Model: query, save, delete, table mapping
    pass

# Forms inherit from FlaskForm
class RegistrationForm(FlaskForm):
    # Inherits: validate_on_submit(), hidden_tag(), errors
    username = StringField('Username', validators=[...])
```

---

### 3. Polymorphism

**Definition:** The ability for different classes to be treated as instances of the same class through a common interface.

**Where Used:**

| Interface | Implementations | Polymorphic Behavior |
|-----------|-----------------|---------------------|
| `db.Model` | `User`, `Post`, `Comment`, `Category` | All support `.query`, `.save()`, `.delete()` |
| `FlaskForm` | All form classes | All support `validate_on_submit()` |

**Example:**
```python
# All models can be queried the same way (polymorphism)
User.query.filter_by(email=email).first()
Post.query.filter_by(slug=slug).first()
Comment.query.get_or_404(comment_id)
Category.query.filter_by(slug=slug).first()

# All forms validate the same way
if form.validate_on_submit():
    # Works for LoginForm, RegistrationForm, PostForm, CommentForm
```

---

### 4. Abstraction

**Definition:** Hiding complex implementation details and showing only necessary features.

**Where Used:**

| Abstraction Layer | Hides | Exposes |
|-------------------|-------|---------|
| SQLAlchemy ORM | SQL queries, connections | Python objects and methods |
| Flask-Login | Session management, cookies | `current_user`, `login_user()` |
| Flask-WTF | CSRF token generation | `{{ form.hidden_tag() }}` |
| Werkzeug | Password hashing algorithms | `generate_password_hash()` |

**Example:**
```python
# Abstraction: We don't write SQL, we use Python objects
user = User.query.filter_by(email=email).first()

# Instead of:
# cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
# user = cursor.fetchone()
```

---

### 5. Association (Relationships)

**Definition:** A relationship between classes where one class uses or references another.

**Types Used:**

| Type | Relationship | Implementation |
|------|--------------|----------------|
| One-to-Many | User → Posts | `User.posts` (one user has many posts) |
| One-to-Many | User → Comments | `User.comments` (one user has many comments) |
| One-to-Many | Post → Comments | `Post.comments` (one post has many comments) |
| One-to-Many | Category → Posts | `Category.posts` (one category has many posts) |
| Many-to-One | Post → User | `Post.author` (many posts belong to one user) |
| Many-to-One | Post → Category | `Post.category` (many posts belong to one category) |

**Example:**
```python
class Post(db.Model):
    # Many-to-One: Post belongs to User
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # One-to-Many: Post has many Comments
    comments = db.relationship('Comment', backref='post', lazy='dynamic')

class User(db.Model):
    # One-to-Many: User has many Posts
    posts = db.relationship('Post', backref='author', lazy='dynamic')
```

---

### 6. Composition

**Definition:** A class contains objects of other classes as part of its state (strong ownership).

**Where Used:**

| Container | Components | Relationship |
|-----------|------------|--------------|
| Flask App | Blueprints (auth, posts, main) | App owns blueprints |
| Forms | Fields (StringField, PasswordField) | Form owns fields |

**Example:**
```python
class RegistrationForm(FlaskForm):
    # Form is COMPOSED of fields
    username = StringField('Username', validators=[...])  # Component
    email = StringField('Email', validators=[...])        # Component
    password = PasswordField('Password', validators=[...])# Component
```

---

## Class Explanations

### Model Classes

#### `User` Class
```python
class User(UserMixin, db.Model):
```

| Attribute | Type | Purpose |
|-----------|------|---------|
| `id` | Integer | Primary key, unique identifier |
| `username` | String(64) | Display name, unique |
| `email` | String(120) | Login credential, unique |
| `password_hash` | String(256) | Securely stored password |
| `created_at` | DateTime | Account creation timestamp |
| `bio` | Text | Optional user biography |

| Method | Purpose |
|--------|---------|
| `set_password(password)` | Hashes and stores password securely |
| `check_password(password)` | Verifies password against stored hash |
| `get_id()` | (Inherited) Returns user ID for session |
| `is_authenticated` | (Inherited) Returns True if logged in |

---

#### `Post` Class
```python
class Post(db.Model):
```

| Attribute | Type | Purpose |
|-----------|------|---------|
| `id` | Integer | Primary key |
| `title` | String(200) | Post headline |
| `slug` | String(200) | URL-friendly identifier |
| `content` | Text | Full post body |
| `excerpt` | String(500) | Short preview text |
| `created_at` | DateTime | Publication date |
| `updated_at` | DateTime | Last modification date |
| `author_id` | Integer | Foreign key to User |
| `category_id` | Integer | Foreign key to Category |

| Method | Purpose |
|--------|---------|
| `generate_slug(title)` | Creates URL-safe slug from title |
| `get_excerpt(length)` | Returns excerpt or truncated content |

---

#### `Comment` Class
```python
class Comment(db.Model):
```

| Attribute | Type | Purpose |
|-----------|------|---------|
| `id` | Integer | Primary key |
| `content` | Text | Comment text |
| `created_at` | DateTime | Comment timestamp |
| `author_id` | Integer | Foreign key to User |
| `post_id` | Integer | Foreign key to Post |

---

#### `Category` Class
```python
class Category(db.Model):
```

| Attribute | Type | Purpose |
|-----------|------|---------|
| `id` | Integer | Primary key |
| `name` | String(64) | Display name |
| `slug` | String(64) | URL-friendly identifier |
| `description` | String(256) | Category description |

---

### Form Classes

#### `RegistrationForm`
Handles new user registration with validation.

| Field | Validators | Purpose |
|-------|------------|---------|
| `username` | DataRequired, Length(3-64) | User's display name |
| `email` | DataRequired, Email | Account email |
| `password` | DataRequired, Length(min=6) | Account password |
| `confirm_password` | DataRequired, EqualTo('password') | Password confirmation |

| Custom Validator | Purpose |
|------------------|---------|
| `validate_username()` | Checks if username is already taken |
| `validate_email()` | Checks if email is already registered |

---

#### `LoginForm`
Handles user authentication.

| Field | Validators | Purpose |
|-------|------------|---------|
| `email` | DataRequired, Email | Login email |
| `password` | DataRequired | Login password |
| `remember_me` | BooleanField | Persistent session |

---

#### `PostForm`
Handles post creation and editing.

| Field | Validators | Purpose |
|-------|------------|---------|
| `title` | DataRequired, Length(5-200) | Post title |
| `category` | SelectField | Category selection |
| `excerpt` | Length(max=500) | Optional excerpt |
| `content` | DataRequired, Length(min=10) | Post body |

---

#### `CommentForm`
Handles comment submission.

| Field | Validators | Purpose |
|-------|------------|---------|
| `content` | DataRequired, Length(1-1000) | Comment text |

---

## Blueprint Architecture

### What is a Blueprint?
A Blueprint is a way to organize a group of related views and code. It allows modular application design.

```
app/
├── auth/           # Authentication Blueprint
│   ├── __init__.py # Blueprint initialization
│   ├── forms.py    # Auth-specific forms
│   └── routes.py   # Auth routes (/register, /login, /logout)
│
├── posts/          # Posts Blueprint
│   ├── __init__.py # Blueprint initialization
│   ├── forms.py    # Post-specific forms
│   └── routes.py   # Post routes (/posts, /posts/create, etc.)
│
└── main/           # Main Blueprint
    ├── __init__.py # Blueprint initialization
    └── routes.py   # Main routes (/, /search, /about)
```

### Blueprint Registration
```python
# In app/__init__.py
from app.auth import bp as auth_bp
app.register_blueprint(auth_bp, url_prefix='/auth')

from app.posts import bp as posts_bp
app.register_blueprint(posts_bp, url_prefix='/posts')

from app.main import bp as main_bp
app.register_blueprint(main_bp)  # No prefix, handles root routes
```

---

## Database Relationships

### Entity Relationship Diagram

```
┌─────────────────┐         ┌─────────────────┐
│     USERS       │         │   CATEGORIES    │
├─────────────────┤         ├─────────────────┤
│ id (PK)         │         │ id (PK)         │
│ username        │         │ name            │
│ email           │         │ slug            │
│ password_hash   │         │ description     │
│ created_at      │         └────────┬────────┘
│ bio             │                  │
└────────┬────────┘                  │
         │                           │
         │ 1:N                       │ 1:N
         │                           │
         ▼                           ▼
┌─────────────────────────────────────────────┐
│                   POSTS                      │
├─────────────────────────────────────────────┤
│ id (PK)                                      │
│ title                                        │
│ slug                                         │
│ content                                      │
│ excerpt                                      │
│ created_at                                   │
│ updated_at                                   │
│ author_id (FK → users.id)                   │
│ category_id (FK → categories.id)            │
└────────────────────┬────────────────────────┘
                     │
                     │ 1:N
                     │
                     ▼
┌─────────────────────────────────────────────┐
│                  COMMENTS                    │
├─────────────────────────────────────────────┤
│ id (PK)                                      │
│ content                                      │
│ created_at                                   │
│ author_id (FK → users.id)                   │
│ post_id (FK → posts.id)                     │
└─────────────────────────────────────────────┘
```

### Relationship Summary

| Relationship | Type | Description |
|--------------|------|-------------|
| User → Posts | One-to-Many | One user can write many posts |
| User → Comments | One-to-Many | One user can write many comments |
| Category → Posts | One-to-Many | One category contains many posts |
| Post → Comments | One-to-Many | One post can have many comments |
| Post → User | Many-to-One | Many posts belong to one author |
| Post → Category | Many-to-One | Many posts belong to one category |
| Comment → User | Many-to-One | Many comments belong to one author |
| Comment → Post | Many-to-One | Many comments belong to one post |

---

## Decorators Used

### `@login_required`
**Purpose:** Protects routes that require authentication.
**Location:** `flask_login`

```python
@bp.route('/create', methods=['GET', 'POST'])
@login_required  # User must be logged in
def create():
    ...
```

### `@bp.route()`
**Purpose:** Maps URLs to view functions.
**Location:** Blueprint

```python
@bp.route('/login', methods=['GET', 'POST'])
def login():
    ...
```

### `@app.shell_context_processor`
**Purpose:** Makes objects available in Flask shell.
**Location:** `run.py`

```python
@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, ...}
```

---

## Design Patterns Used

### 1. Factory Pattern
**Where:** `create_app()` function in `app/__init__.py`
**Purpose:** Creates and configures Flask application instances.

### 2. Repository Pattern (via ORM)
**Where:** SQLAlchemy models
**Purpose:** Abstracts database operations behind object methods.

### 3. MVC Pattern
**Components:**
- **Model:** `app/models.py`
- **View:** `app/templates/`
- **Controller:** Blueprint route handlers

### 4. Template Method Pattern
**Where:** Form validation with `validate_on_submit()`
**Purpose:** Defines skeleton of validation, subclasses implement specific validators.
