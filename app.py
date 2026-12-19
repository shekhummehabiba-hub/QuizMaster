import os, random
from datetime import datetime, timezone
from functools import wraps
from flask import Flask, render_template, redirect, url_for, request, flash, session, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
os.makedirs(os.path.join(BASE_DIR, 'instance'), exist_ok=True)
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'change-this-development-secret')
# SQLite works immediately for local evaluation. Set DATABASE_URL to a MySQL URL for MySQL.
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///' + os.path.join(BASE_DIR, 'instance', 'quizmaster.db'))
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {'pool_pre_ping': True}
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    def set_password(self, password): self.password_hash = generate_password_hash(password)
    def check_password(self, password): return check_password_hash(self.password_hash, password)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255), default='')
    duration_minutes = db.Column(db.Integer, default=10)
    question_count = db.Column(db.Integer, default=10)
    is_active = db.Column(db.Boolean, default=True)
    questions = db.relationship('Question', backref='category', cascade='all, delete-orphan')

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    text = db.Column(db.Text, nullable=False)
    difficulty = db.Column(db.String(10), nullable=False, default='easy')
    topic = db.Column(db.String(100), default='General')
    explanation = db.Column(db.Text, default='')
    is_active = db.Column(db.Boolean, default=True)
    options = db.relationship('Option', backref='question', cascade='all, delete-orphan', order_by='Option.id')

class Option(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('question.id'), nullable=False)
    text = db.Column(db.String(500), nullable=False)
    is_correct = db.Column(db.Boolean, default=False)

class QuizAttempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    total = db.Column(db.Integer, default=0)
    correct = db.Column(db.Integer, default=0)
    wrong = db.Column(db.Integer, default=0)
    percentage = db.Column(db.Float, default=0)
    passed = db.Column(db.Boolean, default=False)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    final_level = db.Column(db.String(10), default='easy')
    user = db.relationship('User', backref='attempts')
    category = db.relationship('Category')
    answers = db.relationship('StudentAnswer', backref='attempt', cascade='all, delete-orphan')

class StudentAnswer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey('quiz_attempt.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('question.id'), nullable=False)
    selected_option_id = db.Column(db.Integer, db.ForeignKey('option.id'))
    is_correct = db.Column(db.Boolean, default=False)
    question = db.relationship('Question')
    selected_option = db.relationship('Option')

@login_manager.user_loader
def load_user(user_id): return db.session.get(User, int(user_id))

def admin_required(fn):
    @wraps(fn)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != 'admin': abort(403)
        return fn(*args, **kwargs)
    return wrapped

def get_level(correct, answered):
    if answered == 0: return 'easy'
    accuracy = correct / answered
    return 'hard' if accuracy >= .75 else ('medium' if accuracy >= .45 else 'easy')

def choose_questions(category_id, count):
    pool = Question.query.filter_by(category_id=category_id, is_active=True).all()
    if not pool: return []
    # A balanced starting set: easy first, then medium/hard as performance allows.
    random.shuffle(pool)
    by_level = {level: [q for q in pool if q.difficulty == level] for level in ('easy','medium','hard')}
    chosen = []
    for level in ('easy','medium','hard'):
        for q in by_level[level]:
            if len(chosen) < count: chosen.append(q)
    random.shuffle(chosen[:])
    return chosen

@app.route('/')
def home():
    categories = Category.query.filter_by(is_active=True).all()
    return render_template('index.html', categories=categories)

@app.route('/register', methods=['GET','POST'])
def register():
    if current_user.is_authenticated: return redirect(url_for('dashboard'))
    if request.method == 'POST':
        name, email, password = request.form.get('name','').strip(), request.form.get('email','').strip().lower(), request.form.get('password','')
        if not name or not email or len(password) < 8:
            flash('Name, valid email and password of at least 8 characters are required.', 'error')
        elif User.query.filter_by(email=email).first(): flash('This email is already registered.', 'error')
        else:
            user = User(name=name, email=email); user.set_password(password); db.session.add(user); db.session.commit()
            login_user(user); flash('Account created successfully!', 'success'); return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('dashboard'))
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form.get('email','').strip().lower()).first()
        if user and user.check_password(request.form.get('password','')):
            login_user(user); return redirect(url_for('admin_dashboard' if user.role == 'admin' else 'dashboard'))
        flash('Incorrect email or password.', 'error')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout(): logout_user(); session.clear(); flash('You have been logged out.', 'success'); return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'admin': return redirect(url_for('admin_dashboard'))
    categories = Category.query.filter_by(is_active=True).all()
    attempts = QuizAttempt.query.filter_by(user_id=current_user.id).order_by(QuizAttempt.completed_at.desc()).limit(5).all()
    total = QuizAttempt.query.filter_by(user_id=current_user.id).count()
    avg = db.session.query(db.func.avg(QuizAttempt.percentage)).filter_by(user_id=current_user.id).scalar() or 0
    return render_template('dashboard.html', categories=categories, attempts=attempts, total=total, avg=round(avg,1))

@app.route('/quiz/start/<int:category_id>', methods=['POST'])
@login_required
def start_quiz(category_id):
    if current_user.role != 'student': abort(403)
    category = db.session.get(Category, category_id)
    if not category or not category.is_active: abort(404)
    pool = Question.query.filter_by(category_id=category_id, is_active=True).all()
    if not pool: flash('No active questions are available in this category yet.', 'error'); return redirect(url_for('dashboard'))
    target = min(category.question_count, len(pool))
    easy = [q for q in pool if q.difficulty == 'easy'] or pool
    first = random.choice(easy)
    attempt = QuizAttempt(user_id=current_user.id, category_id=category.id, total=target)
    db.session.add(attempt); db.session.commit()
    session['quiz'] = {'attempt_id': attempt.id, 'question_ids': [first.id], 'answers': {}, 'started': datetime.utcnow().timestamp(), 'target': target}
    return redirect(url_for('take_quiz', position=0))

@app.route('/quiz/<int:position>', methods=['GET','POST'])
@login_required
def take_quiz(position):
    data = session.get('quiz')
    if not data: flash('Start a quiz first.', 'error'); return redirect(url_for('dashboard'))
    attempt = db.session.get(QuizAttempt, data['attempt_id'])
    if not attempt or attempt.user_id != current_user.id: session.pop('quiz',None); abort(403)
    ids = data['question_ids']; total = data['target']
    if position < 0 or position >= len(ids): abort(404)
    if request.method == 'POST':
        qid = ids[position]; selected = request.form.get('option_id')
        option = db.session.get(Option, int(selected)) if selected and selected.isdigit() else None
        question = db.session.get(Question, qid)
        if option and option.question_id != qid: option = None
        data['answers'][str(qid)] = option.id if option else None
        if request.form.get('action') == 'previous': session['quiz'] = data; return redirect(url_for('take_quiz', position=max(0, position-1)))
        should_finish = request.form.get('action') == 'finish' or position >= total - 1
        if should_finish: session['quiz'] = data; return redirect(url_for('submit_quiz'))
        if position + 1 < len(ids): session['quiz'] = data; return redirect(url_for('take_quiz', position=position+1))
        # Adapt from the student's running accuracy, not just the last answer.
        chosen_option = db.session.get(Option, option.id) if option else None
        is_current_correct = bool(chosen_option and chosen_option.is_correct)
        answered_options = [db.session.get(Option, value) for value in data['answers'].values() if value]
        answered_options = [item for item in answered_options if item is not None]
        answered_count = len(data['answers'])
        correct_count = sum(1 for item in answered_options if item.is_correct)
        accuracy = correct_count / answered_count if answered_count else 0
        levels = ['easy', 'medium', 'hard']
        current_level = data.get('level', 'easy')
        level_index = levels.index(current_level) if current_level in levels else 0
        target_index = 0 if accuracy < .45 else (1 if accuracy < .75 else 2)
        # Avoid a dramatic jump on the first answer; move one level at a time.
        if answered_count < 3:
            level_index += 1 if is_current_correct else -1
            level_index = max(0, min(2, level_index))
        else:
            level_index = target_index
        level = levels[level_index]
        data['level'] = level
        used = set(ids)
        candidates = Question.query.filter_by(category_id=attempt.category_id, is_active=True, difficulty=level).all()
        candidates = [candidate for candidate in candidates if candidate.id not in used]
        if not candidates:
            remaining = Question.query.filter_by(category_id=attempt.category_id, is_active=True).all()
            candidates = [candidate for candidate in remaining if candidate.id not in used]
        if not candidates: session['quiz'] = data; return redirect(url_for('submit_quiz'))
        data['question_ids'].append(random.choice(candidates).id)
        session['quiz'] = data
        return redirect(url_for('take_quiz', position=position+1))
    question = db.session.get(Question, ids[position])
    # Persist a per-attempt option order so refreshing or going back does not reshuffle it.
    option_orders = data.setdefault('option_orders', {})
    order = option_orders.get(str(question.id))
    valid_ids = {option.id for option in question.options}
    if not order or set(order) != valid_ids:
        order = [option.id for option in question.options]
        random.shuffle(order)
        option_orders[str(question.id)] = order
        session['quiz'] = data
    options_by_id = {option.id: option for option in question.options}
    ordered_options = [options_by_id[option_id] for option_id in order]
    selected_id = data['answers'].get(str(question.id))
    elapsed = max(0, int(datetime.utcnow().timestamp() - data['started']))
    remaining = max(0, attempt.category.duration_minutes * 60 - elapsed)
    return render_template('quiz.html', question=question, ordered_options=ordered_options, position=position, total=total, selected_id=selected_id, remaining=remaining, category=attempt.category)

@app.route('/quiz/submit', methods=['GET','POST'])
@login_required
def submit_quiz():
    data = session.get('quiz')
    if not data: return redirect(url_for('dashboard'))
    attempt = db.session.get(QuizAttempt, data['attempt_id'])
    if not attempt or attempt.user_id != current_user.id: session.pop('quiz',None); abort(403)
    answers = data['answers']; correct = 0
    for qid in data['question_ids']:
        raw = answers.get(str(qid)); option = db.session.get(Option, raw) if raw else None
        question = db.session.get(Question, qid)
        is_correct = bool(option and option.question_id == qid and option.is_correct)
        correct += int(is_correct)
        db.session.add(StudentAnswer(attempt_id=attempt.id, question_id=qid, selected_option_id=option.id if option and option.question_id == qid else None, is_correct=is_correct))
    attempt.total = len(data['question_ids']); attempt.correct = correct; attempt.wrong = attempt.total-correct
    attempt.percentage = round(correct/attempt.total*100,2) if attempt.total else 0
    attempt.passed = attempt.percentage >= 40
    attempt.final_level = get_level(correct, attempt.total)
    attempt.completed_at = datetime.utcnow(); db.session.commit()
    session.pop('quiz',None)
    return redirect(url_for('result', attempt_id=attempt.id))

@app.route('/result/<int:attempt_id>')
@login_required
def result(attempt_id):
    attempt = db.session.get(QuizAttempt, attempt_id)
    if not attempt or (attempt.user_id != current_user.id and current_user.role != 'admin'): abort(404)
    return render_template('result.html', attempt=attempt)

@app.route('/history')
@login_required
def history():
    attempts = QuizAttempt.query.filter_by(user_id=current_user.id).order_by(QuizAttempt.completed_at.desc()).all()
    return render_template('history.html', attempts=attempts)

@app.route('/admin')
@admin_required
def admin_dashboard():
    return render_template('admin.html', categories=Category.query.order_by(Category.name).all(), questions=Question.query.order_by(Question.id.desc()).all(), attempts=QuizAttempt.query.order_by(QuizAttempt.completed_at.desc()).limit(20).all(), students=User.query.filter_by(role='student').count())

@app.route('/admin/category', methods=['POST'])
@admin_required
def add_category():
    name=request.form.get('name','').strip(); desc=request.form.get('description','').strip()
    try: duration=max(1,min(180,int(request.form.get('duration',10)))); count=max(1,min(100,int(request.form.get('count',10))))
    except ValueError: flash('Duration and question count must be numbers.', 'error'); return redirect(url_for('admin_dashboard'))
    if not name: flash('Category name is required.', 'error')
    elif Category.query.filter_by(name=name).first(): flash('Category already exists.', 'error')
    else: db.session.add(Category(name=name,description=desc,duration_minutes=duration,question_count=count)); db.session.commit(); flash('Category created.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/category/<int:cid>/toggle', methods=['POST'])
@admin_required
def toggle_category(cid):
    c=db.session.get(Category,cid)
    if c: c.is_active=not c.is_active; db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/question', methods=['POST'])
@admin_required
def add_question():
    try:
        cid=int(request.form.get('category_id')); correct=int(request.form.get('correct_index')); texts=[request.form.get(f'option{i}','').strip() for i in range(4)]
        category=db.session.get(Category,cid)
        if not category or not request.form.get('text','').strip() or any(not x for x in texts) or correct not in range(4): raise ValueError()
        q=Question(category_id=cid,text=request.form['text'].strip(),difficulty=request.form.get('difficulty','easy'),topic=request.form.get('topic','General').strip(),explanation=request.form.get('explanation','').strip())
        if q.difficulty not in ('easy','medium','hard'): raise ValueError()
        q.options=[Option(text=t,is_correct=(i==correct)) for i,t in enumerate(texts)]; db.session.add(q); db.session.commit(); flash('Question added successfully.', 'success')
    except (ValueError,TypeError): db.session.rollback(); flash('Please complete all question fields correctly.', 'error')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/question/<int:qid>/edit', methods=['GET','POST'])
@admin_required
def edit_question(qid):
    question = db.session.get(Question, qid)
    if not question: abort(404)
    if request.method == 'POST':
        try:
            category_id = int(request.form.get('category_id')); correct = int(request.form.get('correct_index'))
            options = [request.form.get(f'option{i}', '').strip() for i in range(4)]
            category = db.session.get(Category, category_id)
            difficulty = request.form.get('difficulty', 'easy')
            text_value = request.form.get('text', '').strip()
            if not category or not text_value or any(not value for value in options) or correct not in range(4) or difficulty not in ('easy','medium','hard'):
                raise ValueError()
            question.category_id = category_id; question.text = text_value; question.difficulty = difficulty
            question.topic = request.form.get('topic', 'General').strip(); question.explanation = request.form.get('explanation', '').strip()
            question.options.clear(); db.session.flush()
            question.options = [Option(text=value, is_correct=(i == correct)) for i, value in enumerate(options)]
            db.session.commit(); flash('Question updated successfully.', 'success'); return redirect(url_for('admin_dashboard'))
        except (ValueError, TypeError):
            db.session.rollback(); flash('Please complete all question fields correctly.', 'error')
    categories = Category.query.order_by(Category.name).all()
    return render_template('edit_question.html', question=question, categories=categories)

@app.route('/admin/question/<int:qid>/delete', methods=['POST'])
@admin_required
def delete_question(qid):
    q=db.session.get(Question,qid)
    if q:
        if StudentAnswer.query.filter_by(question_id=qid).first(): q.is_active=False; flash('Question used in results was deactivated.', 'info')
        else: db.session.delete(q); flash('Question deleted.', 'success')
        db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.errorhandler(403)
def forbidden(_): return render_template('message.html', title='Access denied', message='You do not have permission to view this page.'),403

@app.cli.command('init-db')
def init_db():
    db.create_all(); print('Database tables created.')

@app.cli.command('create-admin')
def create_admin():
    db.create_all(); email=os.getenv('ADMIN_EMAIL','admin@quizmaster.com').lower(); password=os.getenv('ADMIN_PASSWORD','Admin@12345')
    if User.query.filter_by(email=email).first(): print('Admin already exists.'); return
    user=User(name='Administrator',email=email,role='admin'); user.set_password(password); db.session.add(user); db.session.commit(); print(f'Admin created: {email} (set ADMIN_PASSWORD before running in production)')


@app.cli.command('seed-demo')
def seed_demo():
    """Create sample categories and questions for a first-time demonstration."""
    db.create_all()
    if Category.query.first():
        print('Categories already exist; demo data was not added.')
        return
    samples = [
        ('Python Basics', 'Python fundamentals and programming logic', [
            ('Which keyword defines a function in Python?', 'easy', ['func','def','function','define'], 1, 'The def keyword starts a function definition.'),
            ('Which data type is immutable?', 'easy', ['list','dictionary','tuple','set'], 2, 'Tuples cannot be changed after creation.'),
            ('What does len([1, 2, 3]) return?', 'easy', ['2','3','4','Error'], 1, 'len returns the number of elements.'),
            ('Which statement handles exceptions?', 'medium', ['catch','try/except','error','final'], 1, 'Python uses try and except blocks.'),
            ('What is a list comprehension?', 'medium', ['A loop syntax for creating lists','A class','A package','A decorator'], 0, 'It creates a list from an iterable expression.'),
            ('What is the output of bool([])?', 'medium', ['True','False','None','Error'], 1, 'An empty list is falsy.'),
            ('Which method returns an iterator over key-value pairs?', 'hard', ['keys()','values()','items()','pairs()'], 2, 'dict.items() returns key-value pairs.'),
            ('What is the purpose of __init__?', 'hard', ['Destroy an object','Initialize an instance','Import a module','Declare a loop'], 1, 'It initializes a newly created instance.'),
        ]),
        ('Web Development', 'HTML, CSS and JavaScript concepts', [
            ('Which HTML tag creates a hyperlink?', 'easy', ['<link>','<a>','<href>','<url>'], 1, 'The anchor tag creates hyperlinks.'),
            ('Which CSS property changes text color?', 'easy', ['font-style','background','color','text-size'], 2, 'The color property sets text color.'),
            ('Which language adds interactivity to web pages?', 'easy', ['HTML','CSS','JavaScript','SQL'], 2, 'JavaScript is commonly used for browser interactivity.'),
            ('What does CSS stand for?', 'medium', ['Computer Style Sheets','Cascading Style Sheets','Creative Styling System','Colorful Style Syntax'], 1, 'CSS means Cascading Style Sheets.'),
            ('Which array method creates a new array by transforming items?', 'medium', ['forEach','map','push','pop'], 1, 'map returns a transformed array.'),
            ('What does HTTP status 404 mean?', 'hard', ['Success','Unauthorized','Not Found','Server Error'], 2, '404 indicates that the requested resource was not found.'),
        ])
    ]
    for name, description, questions in samples:
        category = Category(name=name, description=description, duration_minutes=10, question_count=8)
        db.session.add(category); db.session.flush()
        for text_value, level, choices, answer, explanation in questions:
            q = Question(category_id=category.id, text=text_value, difficulty=level, topic=name, explanation=explanation)
            q.options = [Option(text=choice, is_correct=(i == answer)) for i, choice in enumerate(choices)]
            db.session.add(q)
    db.session.commit()
    print('Demo categories and questions added.')



@app.cli.command('seed-bank')
def seed_bank():
    """Add the built-in 300-question MCA/IT bank; safe to run more than once."""
    from question_bank import build_questions
    db.create_all()
    questions = build_questions()
    created = 0
    for subject in sorted({item['category'] for item in questions}):
        category = Category.query.filter_by(name=subject).first()
        if not category:
            category = Category(name=subject,
                description=f"Adaptive MCQ practice: {subject}",
                duration_minutes=20, question_count=15)
            db.session.add(category)
            db.session.flush()
        existing_texts = {q.text for q in Question.query.filter_by(category_id=category.id).all()}
        for item in (q for q in questions if q['category'] == subject):
            if item['text'] in existing_texts:
                continue
            question = Question(category_id=category.id, text=item['text'],
                difficulty=item['difficulty'], topic=item['topic'],
                explanation=item['explanation'])
            question.options = [Option(text=choice, is_correct=(i == item['answer']))
                                for i, choice in enumerate(item['options'])]
            db.session.add(question)
            created += 1
    db.session.commit()
    total = Question.query.filter(Question.category_id.in_(
        db.session.query(Category.id).filter(Category.name.in_(list({q['category'] for q in questions})))
    ), Question.is_active.is_(True)).count()
    print(f"Question bank ready: {total} active questions across 10 subjects ({created} newly added).")


if __name__ == '__main__':
    with app.app_context(): db.create_all()
    app.run(debug=os.getenv('FLASK_DEBUG','0')=='1')
