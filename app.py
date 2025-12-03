from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_migrate import Migrate

# Initialize Flask extensions
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()

def create_app():
    app = Flask(__name__)
    app.secret_key = 'supersecretkey'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///medicines.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Initialize Flask extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    login_manager.login_view = 'login'

    # Define Models
    class Medicine(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(100), nullable=True)
        dosage = db.Column(db.String(100), nullable=True)
        time = db.Column(db.String(100), nullable=False)

    class Appointment(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        patient_name = db.Column(db.String(100), nullable=False)
        doctor_name = db.Column(db.String(100), nullable=False)
        date = db.Column(db.String(10), nullable=False)
        time = db.Column(db.String(10), nullable=False)

    class User(UserMixin, db.Model):
        id = db.Column(db.Integer, primary_key=True)
        username = db.Column(db.String(100), nullable=False, unique=True)
        password = db.Column(db.String(100), nullable=False)
        email = db.Column(db.String(120), nullable=False, unique=True)
        phone = db.Column(db.String(15), nullable=False)
        role = db.Column(db.String(10))
        patient_name = db.Column(db.String(100))

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.context_processor
    def inject_user():
        return {'current_user': current_user}

    # Routes
    @app.route('/')
    def home():
        return redirect(url_for('login'))

    @app.route('/medicine')
    def index():
        medicines = Medicine.query.all()
        return render_template('index.html', medicines=medicines)

    @app.route('/add', methods=['POST'])
    def add_medicine():
        name = request.form.get('medicine_name')
        dosage = request.form.get('dosage')
        time = request.form.get('time')

        if not name or not dosage or not time:
            return "Bad Request: Missing required fields", 400

        new_medicine = Medicine(name=name, dosage=dosage, time=time)
        db.session.add(new_medicine)
        db.session.commit()
        return redirect(url_for('index'))

    @app.route('/delete/<int:id>', methods=['POST'])
    def delete_medicine(id):
        medicine = Medicine.query.get(id)
        if medicine:
            db.session.delete(medicine)
            db.session.commit()
        return redirect(url_for('index'))

    @app.route('/appointments')
    def appointments():
        all_appointments = Appointment.query.all()
        return render_template('appointments.html', appointments=all_appointments)

    @app.route('/add_appointment', methods=['POST'])
    def add_appointment():
        patient_name = request.form.get('patient_name')
        doctor_name = request.form.get('doctor_name')
        date = request.form.get('date')
        time = request.form.get('time')

        if not patient_name or not doctor_name or not date or not time:
            return "Bad Request: Missing required fields", 400

        new_appointment = Appointment(
            patient_name=patient_name, doctor_name=doctor_name, date=date, time=time
        )
        db.session.add(new_appointment)
        db.session.commit()
        return redirect(url_for('appointments'))

    @app.route('/delete_appointment/<int:id>', methods=['POST'])
    def delete_appointment(id):
        appointment = Appointment.query.get(id)
        if appointment:
            db.session.delete(appointment)
            db.session.commit()
        return redirect(url_for('appointments'))

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            username = request.form['username']
            password = request.form['password']
            role = request.form['role']

            user = User.query.filter_by(username=username, password=password, role=role).first()
            if user:
                login_user(user)
                if user.role == 'doctor':
                    return redirect(url_for('doctor_dashboard'))
                else:
                    return redirect(url_for('individual_dashboard'))
            else:
                flash('Invalid credentials. Please try again.', 'danger')

        return render_template('login.html')

    @app.route('/signup', methods=['GET', 'POST'])
    def signup():
        if request.method == 'POST':
            username = request.form['username']
            password = request.form['password']
            email = request.form['email']
            phone = request.form['phone']
            role = request.form['role']
            patient_name = request.form.get('patient_name', '')

            if User.query.filter_by(username=username).first() or User.query.filter_by(email=email).first():
                flash('Username or email already exists.', 'danger')
                return redirect(url_for('signup'))

            new_user = User(
                username=username, password=password, email=email, phone=phone, role=role, patient_name=patient_name
            )
            db.session.add(new_user)
            db.session.commit()
            flash('Account created successfully. Please log in.', 'success')
            return redirect(url_for('login'))

        return render_template('signup.html')

    @app.route('/doctor_dashboard')
    @login_required
    def doctor_dashboard():
        if current_user.role != 'doctor':
            return redirect(url_for('unauthorized'))
        return render_template('doctor_dashboard.html')

    @app.route('/individual_dashboard')
    @login_required
    def individual_dashboard():
        return render_template('individual_dashboard.html')

    @app.route('/patient/<int:patient_id>')
    @login_required
    def patient_detail(patient_id):
        if current_user.role != 'doctor':
            return redirect(url_for('unauthorized'))
        return render_template('patient_detail.html', patient_id=patient_id)

    @app.route('/unauthorized')
    def unauthorized():
        return "Unauthorized access", 403

    # Create the database tables
    with app.app_context():
        db.create_all()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)