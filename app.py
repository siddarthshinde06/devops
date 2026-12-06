import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-me')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL', f"sqlite:///{os.path.join(basedir, 'grades.db')}"
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    roll_number = db.Column(db.String(20), nullable=False, unique=True)
    math = db.Column(db.Float, nullable=False, default=0)
    science = db.Column(db.Float, nullable=False, default=0)
    english = db.Column(db.Float, nullable=False, default=0)

    @property
    def average(self):
        return round((self.math + self.science + self.english) / 3, 2)

    @property
    def grade(self):
        avg = self.average
        if avg >= 90:
            return 'A'
        elif avg >= 75:
            return 'B'
        elif avg >= 60:
            return 'C'
        elif avg >= 40:
            return 'D'
        else:
            return 'F'


def to_float(value, field_name):
    try:
        v = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a number")
    if v < 0 or v > 100:
        raise ValueError(f"{field_name} must be between 0 and 100")
    return v


@app.route('/')
def index():
    query = request.args.get('q', '').strip()
    if query:
        students = Student.query.filter(
            (Student.name.ilike(f'%{query}%')) | (Student.roll_number.ilike(f'%{query}%'))
        ).order_by(Student.name).all()
    else:
        students = Student.query.order_by(Student.name).all()
    return render_template('index.html', students=students, query=query)


@app.route('/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        try:
            name = request.form['name'].strip()
            roll_number = request.form['roll_number'].strip()
            if not name or not roll_number:
                raise ValueError('Name and roll number are required')

            if Student.query.filter_by(roll_number=roll_number).first():
                raise ValueError('A student with this roll number already exists')

            math = to_float(request.form.get('math'), 'Math')
            science = to_float(request.form.get('science'), 'Science')
            english = to_float(request.form.get('english'), 'English')

            student = Student(
                name=name, roll_number=roll_number,
                math=math, science=science, english=english
            )
            db.session.add(student)
            db.session.commit()
            flash(f'Student "{name}" added successfully.', 'success')
            return redirect(url_for('index'))
        except ValueError as e:
            flash(str(e), 'error')
    return render_template('add.html')


@app.route('/edit/<int:student_id>', methods=['GET', 'POST'])
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)
    if request.method == 'POST':
        try:
            name = request.form['name'].strip()
            roll_number = request.form['roll_number'].strip()
            if not name or not roll_number:
                raise ValueError('Name and roll number are required')

            existing = Student.query.filter_by(roll_number=roll_number).first()
            if existing and existing.id != student.id:
                raise ValueError('Another student already has this roll number')

            student.name = name
            student.roll_number = roll_number
            student.math = to_float(request.form.get('math'), 'Math')
            student.science = to_float(request.form.get('science'), 'Science')
            student.english = to_float(request.form.get('english'), 'English')

            db.session.commit()
            flash(f'Student "{name}" updated successfully.', 'success')
            return redirect(url_for('index'))
        except ValueError as e:
            flash(str(e), 'error')
    return render_template('edit.html', student=student)


@app.route('/delete/<int:student_id>', methods=['POST'])
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash(f'Student "{student.name}" deleted.', 'success')
    return redirect(url_for('index'))


@app.route('/health')
def health():
    return {'status': 'ok'}


with app.app_context():
    db.create_all()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
