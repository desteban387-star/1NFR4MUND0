from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os
from datetime import datetime

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL:
    app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Program(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    description = db.Column(db.String(300), nullable=False)
    schedule = db.Column(db.String(120), nullable=False)
    location = db.Column(db.String(120), nullable=False)
    benefits = db.Column(db.String(200), nullable=False)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'category': self.category,
            'description': self.description,
            'schedule': self.schedule,
            'location': self.location,
            'benefits': self.benefits,
            'active': self.active,
            'createdAt': self.created_at.strftime('%Y-%m-%d'),
        }

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.String(200), nullable=False)
    timestamp = db.Column(db.String(80), nullable=False)
    seen = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            'id': self.id,
            'message': self.message,
            'timestamp': self.timestamp,
            'seen': self.seen,
        }

with app.app_context():
    db.create_all()

    if Program.query.count() == 0:
        sample_programs = [
            Program(
                title='Yoga y Mindfulness',
                category='Salud física y mental',
                description='Sesiones semanales para reducir estrés y mejorar bienestar emocional.',
                schedule='Lun, Mié • 4:00 PM',
                location='Sala de Bienestar 1',
                benefits='Respiración consciente, calma y equilibrio mental.'
            ),
            Program(
                title='Fútbol Interfacultades',
                category='Deportes',
                description='Participa en torneos deportivos y mejora tu condición física.',
                schedule='Sáb • 10:00 AM',
                location='Cancha Principal',
                benefits='Trabajo en equipo, salud física y diversión.'
            ),
            Program(
                title='Club de Arte Digital',
                category='Cultura y arte',
                description='Taller creativo para diseñar proyectos visuales con herramientas modernas.',
                schedule='Mar, Jue • 6:00 PM',
                location='Laboratorio Creativo',
                benefits='Exploración artística, diseño y expresión cultural.'
            ),
            Program(
                title='Becas de Excelencia Académica',
                category='Becas y apoyos económicos',
                description='Convocatoria para estudiantes con alto desempeño y liderazgo.',
                schedule='Hasta 30 de junio',
                location='Virtual',
                benefits='Apoyo financiero completo y mentores dedicados.'
            ),
            Program(
                title='Acompañamiento Psicológico',
                category='Orientación psicológica',
                description='Citas personalizadas para estudiantes con apoyo profesional.',
                schedule='Agenda abierta',
                location='Centro de Psicología',
                benefits='Atención confidencial y recursos emocionales.'
            ),
            Program(
                title='Semana de Innovación',
                category='Eventos universitarios',
                description='Encuentro de proyectos, charlas y actividades para creativos.',
                schedule='Del 12 al 15 de octubre',
                location='Auditorio Central',
                benefits='Networking, capacitaciones y premios.'
            ),
            Program(
                title='Taller de Técnicas de Estudio',
                category='Talleres académicos',
                description='Aprende metodologías efectivas para mejorar tus resultados académicos.',
                schedule='Vie • 2:00 PM',
                location='Aula 203',
                benefits='Organización, concentración y hábitos saludables.'
            ),
        ]
        db.session.add_all(sample_programs)
        db.session.commit()

    if Notification.query.count() == 0:
        notifications = [
            Notification(message='Nueva convocatoria de becas abierta hasta fin de mes.', timestamp='Hace 2h'),
            Notification(message='Recordatorio: Taller de manejo de estrés mañana a las 4 PM.', timestamp='Hace 1 día'),
            Notification(message='Actualiza tu perfil para recibir recomendaciones personalizadas.', timestamp='Hace 3 días'),
        ]
        db.session.add_all(notifications)
        db.session.commit()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/programs', methods=['GET'])
def get_programs():
    programs = Program.query.filter_by(active=True).all()
    return jsonify([p.to_dict() for p in programs])

@app.route('/api/search', methods=['GET'])
def search_programs():
    query = request.args.get('q', '').lower()
    programs = Program.query.filter(Program.active == True).all()
    if query:
        filtered = [p for p in programs if query in p.title.lower() or query in p.category.lower() or query in p.description.lower()]
    else:
        filtered = programs
    return jsonify([p.to_dict() for p in filtered])

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json or {}
    message = (data.get('message') or '').lower()
    faq = {
        'horario': 'Los programas de bienestar tienen horarios flexibles; revisa la sección de eventos para la agenda completa.',
        'inscripción': 'Puedes inscribirte con un clic desde el módulo de cada programa o desde el panel administrativo si eres staff.',
        'requisitos': 'Los requisitos varían según el programa; normalmente solo necesitas estar matriculado en la IUE.',
        'beneficios': 'InfoBot te conecta con actividades que mejoran tu salud mental, tu formación académica y tu acceso a apoyos económicos.',
        'becas': 'Las becas se entregan por mérito académico y condiciones económicas; revisa la convocatoria actual en la sección de programas.',
        'eventos': 'Consulta el calendario de eventos para ver todas las fechas de actividades, talleres y torneos.',
    }
    response = 'InfoBot está cargando la información...'
    for keyword, answer in faq.items():
        if keyword in message:
            response = answer
            break
    if response == 'InfoBot está cargando la información...':
        response = '¡Hola! Cuéntame qué necesitas: horarios, inscripciones, requisitos o beneficios para programs de bienestar.'
    return jsonify({'reply': response})

@app.route('/api/admin/programs', methods=['POST'])
def add_program():
    data = request.json or {}
    program = Program(
        title=data.get('title', 'Nuevo programa'),
        category=data.get('category', 'General'),
        description=data.get('description', ''),
        schedule=data.get('schedule', 'Pendiente'),
        location=data.get('location', 'IUE'),
        benefits=data.get('benefits', ''),
        active=True
    )
    db.session.add(program)
    db.session.commit()
    return jsonify(program.to_dict()), 201

@app.route('/api/admin/programs/<int:program_id>', methods=['PUT'])
def edit_program(program_id):
    data = request.json or {}
    program = Program.query.get_or_404(program_id)
    program.title = data.get('title', program.title)
    program.category = data.get('category', program.category)
    program.description = data.get('description', program.description)
    program.schedule = data.get('schedule', program.schedule)
    program.location = data.get('location', program.location)
    program.benefits = data.get('benefits', program.benefits)
    program.active = data.get('active', program.active)
    db.session.commit()
    return jsonify(program.to_dict())

@app.route('/api/admin/programs/<int:program_id>', methods=['DELETE'])
def delete_program(program_id):
    program = Program.query.get_or_404(program_id)
    db.session.delete(program)
    db.session.commit()
    return jsonify({'message': 'Programa eliminado'}), 200

@app.route('/api/admin/notifications', methods=['GET'])
def get_notifications():
    notifications = Notification.query.order_by(Notification.id.desc()).all()
    return jsonify([n.to_dict() for n in notifications])

@app.route('/api/dashboard', methods=['GET'])
def dashboard():
    total_programs = Program.query.filter_by(active=True).count()
    total_notifications = Notification.query.count()
    stats = {
        'totalParticipants': 12842,
        'queriesSolved': 45200,
        'botAccuracy': 94.8,
        'avgResponse': 0.8,
        'totalPrograms': total_programs,
        'totalNotifications': total_notifications,
    }
    return jsonify(stats)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
