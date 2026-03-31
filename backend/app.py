from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, User, Doctor, Patient, Appointment, Treatment, Department
from config import Config
from datetime import datetime, timedelta
import jwt
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from cache import cache
from tasks import celery_init_app
import redis
import json

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

db.init_app(app)
cache.init_app(app)
celery = celery_init_app(app)

redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        try:
            if token.startswith('Bearer '):
                token = token.split(' ')[1]
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = User.query.get(data['user_id'])
        except:
            return jsonify({'message': 'Token is invalid'}), 401
        return f(current_user, *args, **kwargs)
    return decorated

def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(current_user, *args, **kwargs):
            if current_user.role not in roles:
                return jsonify({'message': 'Access denied'}), 403
            return f(current_user, *args, **kwargs)
        return decorated_function
    return decorator

# Auth Routes
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': 'Username already exists'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email already exists'}), 400
    
    hashed_password = generate_password_hash(data['password'])
    user = User(
        username=data['username'],
        email=data['email'],
        password=hashed_password,
        role='patient'
    )
    db.session.add(user)
    db.session.flush()
    
    patient = Patient(
        user_id=user.id,
        name=data['name'],
        phone=data['phone'],
        address=data.get('address', ''),
        date_of_birth=datetime.strptime(data['date_of_birth'], '%Y-%m-%d') if data.get('date_of_birth') else None
    )
    db.session.add(patient)
    db.session.commit()
    
    return jsonify({'message': 'Registration successful'}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or not check_password_hash(user.password, data['password']):
        return jsonify({'message': 'Invalid credentials'}), 401
    
    token = jwt.encode({
        'user_id': user.id,
        'role': user.role,
        'exp': datetime.utcnow() + timedelta(days=1)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    user_data = {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'role': user.role
    }
    
    if user.role == 'doctor':
        doctor = Doctor.query.filter_by(user_id=user.id).first()
        user_data['doctor_id'] = doctor.id if doctor else None
    elif user.role == 'patient':
        patient = Patient.query.filter_by(user_id=user.id).first()
        user_data['patient_id'] = patient.id if patient else None
    
    return jsonify({'token': token, 'user': user_data}), 200

# Admin Routes
@app.route('/api/admin/dashboard', methods=['GET'])
@token_required
@role_required(['admin'])
def admin_dashboard(current_user):
    cache_key = 'admin_dashboard'
    cached_data = cache.get(cache_key)
    
    if cached_data:
        return jsonify(cached_data), 200
    
    total_doctors = Doctor.query.count()
    total_patients = Patient.query.count()
    total_appointments = Appointment.query.count()
    upcoming_appointments = Appointment.query.filter(
        Appointment.date >= datetime.now().date(),
        Appointment.status == 'booked'
    ).count()
    
    data = {
        'total_doctors': total_doctors,
        'total_patients': total_patients,
        'total_appointments': total_appointments,
        'upcoming_appointments': upcoming_appointments
    }
    
    cache.set(cache_key, data, timeout=300)
    return jsonify(data), 200

@app.route('/api/admin/doctors', methods=['GET', 'POST'])
@token_required
@role_required(['admin'])
def manage_doctors(current_user):
    if request.method == 'GET':
        doctors = Doctor.query.all()
        return jsonify([{
            'id': d.id,
            'name': d.name,
            'specialization': d.specialization,
            'phone': d.phone,
            'email': d.email,
            'experience': d.experience,
            'department_id': d.department_id
        } for d in doctors]), 200
    
    elif request.method == 'POST':
        data = request.get_json()
        hashed_password = generate_password_hash(data['password'])
        
        user = User(
            username=data['username'],
            email=data['email'],
            password=hashed_password,
            role='doctor'
        )
        db.session.add(user)
        db.session.flush()
        
        doctor = Doctor(
            user_id=user.id,
            name=data['name'],
            specialization=data['specialization'],
            phone=data['phone'],
            email=data['email'],
            experience=data.get('experience', 0),
            department_id=data.get('department_id')
        )
        db.session.add(doctor)
        db.session.commit()
        cache.delete('admin_dashboard')
        
        return jsonify({'message': 'Doctor added successfully', 'id': doctor.id}), 201

@app.route('/api/admin/doctors/<int:doctor_id>', methods=['PUT', 'DELETE'])
@token_required
@role_required(['admin'])
def update_delete_doctor(current_user, doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    
    if request.method == 'PUT':
        data = request.get_json()
        doctor.name = data.get('name', doctor.name)
        doctor.specialization = data.get('specialization', doctor.specialization)
        doctor.phone = data.get('phone', doctor.phone)
        doctor.email = data.get('email', doctor.email)
        doctor.experience = data.get('experience', doctor.experience)
        doctor.department_id = data.get('department_id', doctor.department_id)
        db.session.commit()
        cache.delete('admin_dashboard')
        return jsonify({'message': 'Doctor updated successfully'}), 200
    
    elif request.method == 'DELETE':
        user = User.query.get(doctor.user_id)
        db.session.delete(doctor)
        if user:
            db.session.delete(user)
        db.session.commit()
        cache.delete('admin_dashboard')
        return jsonify({'message': 'Doctor deleted successfully'}), 200

@app.route('/api/admin/appointments', methods=['GET'])
@token_required
@role_required(['admin'])
def admin_appointments(current_user):
    appointments = Appointment.query.all()
    return jsonify([{
        'id': a.id,
        'patient_name': a.patient.name,
        'doctor_name': a.doctor.name,
        'date': a.date.strftime('%Y-%m-%d'),
        'time': a.time.strftime('%H:%M'),
        'status': a.status,
        'reason': a.reason
    } for a in appointments]), 200

@app.route('/api/admin/search/doctors', methods=['GET'])
@token_required
@role_required(['admin'])
def search_doctors(current_user):
    query = request.args.get('q', '')
    doctors = Doctor.query.filter(
        (Doctor.name.ilike(f'%{query}%')) |
        (Doctor.specialization.ilike(f'%{query}%'))
    ).all()
    return jsonify([{
        'id': d.id,
        'name': d.name,
        'specialization': d.specialization,
        'phone': d.phone,
        'email': d.email
    } for d in doctors]), 200

@app.route('/api/admin/search/patients', methods=['GET'])
@token_required
@role_required(['admin'])
def search_patients(current_user):
    query = request.args.get('q', '')
    patients = Patient.query.filter(
        (Patient.name.ilike(f'%{query}%')) |
        (Patient.phone.ilike(f'%{query}%'))
    ).all()
    return jsonify([{
        'id': p.id,
        'name': p.name,
        'phone': p.phone,
        'email': p.user.email if p.user else '',
        'address': p.address
    } for p in patients]), 200

# Doctor Routes
@app.route('/api/doctor/dashboard', methods=['GET'])
@token_required
@role_required(['doctor'])
def doctor_dashboard(current_user):
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if not doctor:
        return jsonify({'message': 'Doctor profile not found'}), 404
    
    today = datetime.now().date()
    week_later = today + timedelta(days=7)
    
    upcoming_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.date >= today,
        Appointment.date <= week_later,
        Appointment.status == 'booked'
    ).all()
    
    patients = Patient.query.join(Appointment).filter(
        Appointment.doctor_id == doctor.id
    ).distinct().all()
    
    return jsonify({
        'upcoming_appointments': [{
            'id': a.id,
            'patient_name': a.patient.name,
            'date': a.date.strftime('%Y-%m-%d'),
            'time': a.time.strftime('%H:%M'),
            'reason': a.reason
        } for a in upcoming_appointments],
        'patients': [{
            'id': p.id,
            'name': p.name,
            'phone': p.phone
        } for p in patients]
    }), 200


@app.route('/api/doctor/availability', methods=['POST'])
@token_required
@role_required(['doctor'])
def set_availability(current_user):
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    data = request.get_json()
    
    doctor.availability = data.get('availability', '')
    db.session.commit()
    
    return jsonify({'message': 'Availability updated'}), 200

@app.route('/api/doctor/patients/<int:patient_id>/history', methods=['GET'])
@token_required
@role_required(['doctor'])
def patient_history(current_user, patient_id):
    appointments = Appointment.query.filter_by(
        patient_id=patient_id,
        status='completed'
    ).all()
    
    return jsonify([{
        'id': a.id,
        'date': a.date.strftime('%Y-%m-%d'),
        'diagnosis': a.treatment.diagnosis if a.treatment else '',
        'prescription': a.treatment.prescription if a.treatment else '',
        'notes': a.treatment.notes if a.treatment else ''
    } for a in appointments]), 200

@app.route('/api/doctor/availability', methods=['GET'])
@token_required
@role_required(['doctor'])
def get_availability(current_user):
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if not doctor:
        return jsonify({'message': 'Doctor profile not found'}), 404
    
    return jsonify({'availability': doctor.availability}), 200

@app.route('/api/doctor/appointments/<int:appointment_id>/complete', methods=['POST'])
@token_required
@role_required(['doctor'])
def complete_appointment(current_user, appointment_id):
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if not doctor:
        return jsonify({'message': 'Doctor profile not found'}), 404
    
    appointment = Appointment.query.get_or_404(appointment_id)
    
    # Verify this appointment belongs to this doctor
    if appointment.doctor_id != doctor.id:
        return jsonify({'message': 'Unauthorized'}), 403
    
    # Check if appointment time has passed
    appointment_datetime = datetime.combine(appointment.date, appointment.time)
    if appointment_datetime > datetime.now():
        return jsonify({'message': 'Cannot complete appointment before scheduled time'}), 400
    
    if appointment.status != 'booked':
        return jsonify({'message': 'Appointment is not in booked status'}), 400
    
    data = request.get_json()
    
    # Update appointment status
    appointment.status = 'completed'
    
    # Create or update treatment record
    treatment = Treatment.query.filter_by(appointment_id=appointment.id).first()
    if treatment:
        treatment.diagnosis = data.get('diagnosis', '')
        treatment.prescription = data.get('prescription', '')
        treatment.notes = data.get('notes', '')
    else:
        treatment = Treatment(
            appointment_id=appointment.id,
            diagnosis=data.get('diagnosis', ''),
            prescription=data.get('prescription', ''),
            notes=data.get('notes', '')
        )
        db.session.add(treatment)
    
    db.session.commit()
    
    return jsonify({'message': 'Appointment completed successfully'}), 200

@app.route('/api/doctor/<int:doctor_id>/availability', methods=['GET'])
@token_required
def get_doctor_availability(current_user, doctor_id):
    """Get availability for a specific doctor (accessible by patients)"""
    doctor = Doctor.query.get_or_404(doctor_id)
    return jsonify({'availability': doctor.availability}), 200

@app.route('/api/doctor/<int:doctor_id>/available-slots', methods=['GET'])
@token_required
def get_available_slots(current_user, doctor_id):
    """Get available time slots for a specific doctor and date"""
    doctor = Doctor.query.get_or_404(doctor_id)
    date_str = request.args.get('date')
    exclude_appointment_id = request.args.get('exclude_appointment_id')  # NEW: exclude current appointment
    
    if not date_str:
        return jsonify({'message': 'Date parameter required'}), 400
    
    try:
        selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'message': 'Invalid date format'}), 400
    
    # Parse doctor's availability
    if not doctor.availability:
        return jsonify({'slots': []}), 200
    
    availability_data = json.loads(doctor.availability) if isinstance(doctor.availability, str) else doctor.availability
    
    # Check if doctor is available on this date
    if date_str not in availability_data or not availability_data[date_str].get('isAvailable'):
        return jsonify({'slots': []}), 200
    
    day_availability = availability_data[date_str]
    start_time = datetime.strptime(day_availability['startTime'], '%H:%M').time()
    end_time = datetime.strptime(day_availability['endTime'], '%H:%M').time()
    slot_duration = int(day_availability.get('slotDuration', 30))
    max_patients = int(day_availability.get('maxPatients', 10))
    
    # Generate all possible slots
    slots = []
    current_time = datetime.combine(selected_date, start_time)
    end_datetime = datetime.combine(selected_date, end_time)
    
    while current_time < end_datetime:
        slot_time = current_time.time()
        
        # Check how many appointments already booked for this slot
        # FIXED: Exclude the appointment being rescheduled
        query = Appointment.query.filter_by(
            doctor_id=doctor_id,
            date=selected_date,
            time=slot_time,
            status='booked'
        )
        
        # Exclude current appointment if rescheduling
        if exclude_appointment_id:
            query = query.filter(Appointment.id != int(exclude_appointment_id))
        
        booked_count = query.count()
        
        slots.append({
            'time': slot_time.strftime('%H:%M'),
            'available': booked_count < max_patients,
            'booked': booked_count,
            'max': max_patients
        })
        
        current_time += timedelta(minutes=slot_duration)
    
    return jsonify({'slots': slots}), 200


@app.route('/api/patient/appointments/<int:appointment_id>', methods=['PUT', 'DELETE'])
@token_required
@role_required(['patient'])
def update_cancel_appointment(current_user, appointment_id):
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    appointment = Appointment.query.get_or_404(appointment_id)
    
    if appointment.patient_id != patient.id:
        return jsonify({'message': 'Unauthorized'}), 403
    
    if request.method == 'PUT':
        data = request.get_json()

        new_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        new_time = datetime.strptime(data['time'], '%H:%M').time()

        # FIXED: Exclude current appointment when checking conflicts
        conflict_count = Appointment.query.filter_by(
            doctor_id=appointment.doctor_id,
            date=new_date,
            time=new_time,
            status='booked'
        ).filter(Appointment.id != appointment_id).count()  # Exclude current appointment

        # Check doctor's availability for this date/time
        doctor = appointment.doctor
        availability_data = json.loads(doctor.availability or "{}")

        day_key = data['date']
        if day_key not in availability_data or not availability_data[day_key].get('isAvailable'):
            return jsonify({'message': 'Doctor is not available on this date'}), 400

        day_avail = availability_data[day_key]
        max_patients = int(day_avail.get('maxPatients', 10))

        if conflict_count >= max_patients:
            return jsonify({'message': 'Time slot fully booked'}), 400

        # All good → update
        appointment.date = new_date
        appointment.time = new_time
        db.session.commit()

        return jsonify({'message': 'Appointment rescheduled'}), 200
    
    elif request.method == 'DELETE':
        appointment.status = 'cancelled'
        db.session.commit()
        return jsonify({'message': 'Appointment cancelled'}), 200

@app.route('/api/patient/dashboard', methods=['GET'])
@token_required
@role_required(['patient'])
def patient_dashboard(current_user):
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    if not patient:
        return jsonify({'message': 'Patient profile not found'}), 404
    
    departments = Department.query.all()
    
    today = datetime.now().date()
    week_later = today + timedelta(days=7)
    doctors = Doctor.query.all()
    
    upcoming_appointments = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.date >= today,
        Appointment.status == 'booked'
    ).all()
    
    return jsonify({
        'departments': [{
            'id': d.id,
            'name': d.name,
            'description': d.description
        } for d in departments],
        'doctors': [{
            'id': d.id,
            'name': d.name,
            'specialization': d.specialization,
            'experience': d.experience,
            'availability': d.availability
        } for d in doctors],
        'upcoming_appointments': [{
            'id': a.id,
            'doctor_name': a.doctor.name,
            'date': a.date.strftime('%Y-%m-%d'),
            'time': a.time.strftime('%H:%M'),
            'status': a.status
        } for a in upcoming_appointments]
    }), 200

@app.route('/api/patient/appointments', methods=['GET', 'POST'])
@token_required
@role_required(['patient'])
def patient_appointments(current_user):
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    
    if request.method == 'GET':
        appointments = Appointment.query.filter_by(patient_id=patient.id).all()
        return jsonify([{
            'id': a.id,
            'doctor_id': a.doctor_id,
            'doctor_name': a.doctor.name,
            'date': a.date.strftime('%Y-%m-%d'),
            'time': a.time.strftime('%H:%M'),
            'status': a.status,
            'reason': a.reason,
            'diagnosis': a.treatment.diagnosis if a.treatment else None,
            'prescription': a.treatment.prescription if a.treatment else None
        } for a in appointments]), 200
    
    elif request.method == 'POST':
        data = request.get_json()
        
        # Check for conflicts
        conflict = Appointment.query.filter_by(
            doctor_id=data['doctor_id'],
            date=datetime.strptime(data['date'], '%Y-%m-%d').date(),
            time=datetime.strptime(data['time'], '%H:%M').time(),
            status='booked'
        ).first()
        
        if conflict:
            return jsonify({'message': 'Time slot already booked'}), 400
        
        appointment = Appointment(
            patient_id=patient.id,
            doctor_id=data['doctor_id'],
            date=datetime.strptime(data['date'], '%Y-%m-%d').date(),
            time=datetime.strptime(data['time'], '%H:%M').time(),
            reason=data.get('reason', ''),
            status='booked'
        )
        db.session.add(appointment)
        db.session.commit()
        
        return jsonify({'message': 'Appointment booked successfully', 'id': appointment.id}), 201


@app.route('/api/patient/profile', methods=['GET', 'PUT'])
@token_required
@role_required(['patient'])
def patient_profile(current_user):
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    
    if request.method == 'GET':
        return jsonify({
            'name': patient.name,
            'phone': patient.phone,
            'address': patient.address,
            'date_of_birth': patient.date_of_birth.strftime('%Y-%m-%d') if patient.date_of_birth else None,
            'email': current_user.email
        }), 200
    
    elif request.method == 'PUT':
        data = request.get_json()
        patient.name = data.get('name', patient.name)
        patient.phone = data.get('phone', patient.phone)
        patient.address = data.get('address', patient.address)
        if data.get('date_of_birth'):
            patient.date_of_birth = datetime.strptime(data['date_of_birth'], '%Y-%m-%d')
        db.session.commit()
        return jsonify({'message': 'Profile updated'}), 200


@app.route('/api/patient/export-treatments', methods=['POST'])
@token_required
@role_required(['patient'])
def export_treatments(current_user):
    from tasks import export_treatment_csv
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    
    task = export_treatment_csv.delay(patient.id, current_user.email)
    return jsonify({'message': 'Export started', 'task_id': task.id}), 202

# Department Routes
@app.route('/api/departments', methods=['GET', 'POST'])
@token_required
def departments(current_user):
    if request.method == 'GET':
        depts = Department.query.all()
        return jsonify([{
            'id': d.id,
            'name': d.name,
            'description': d.description
        } for d in depts]), 200
    
    elif request.method == 'POST':
        if current_user.role != 'admin':
            return jsonify({'message': 'Admin access required'}), 403
        
        data = request.get_json()
        dept = Department(
            name=data['name'],
            description=data.get('description', '')
        )
        db.session.add(dept)
        db.session.commit()
        return jsonify({'message': 'Department created', 'id': dept.id}), 201

# Search Routes
@app.route('/api/search/doctors', methods=['GET'])
@token_required
def search_doctors_public(current_user):
    specialization = request.args.get('specialization', '')
    name = request.args.get('name', '')
    
    query = Doctor.query
    if specialization:
        query = query.filter(Doctor.specialization.ilike(f'%{specialization}%'))
    if name:
        query = query.filter(Doctor.name.ilike(f'%{name}%'))
    
    doctors = query.all()
    return jsonify([{
        'id': d.id,
        'name': d.name,
        'specialization': d.specialization,
        'experience': d.experience,
        'availability': d.availability
    } for d in doctors]), 200

def init_db():
    with app.app_context():
        db.create_all()
        
        # Create admin
        admin = User.query.filter_by(role='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@hospital.com',
                password=generate_password_hash('admin123'),
                role='admin'
            )
            db.session.add(admin)
            db.session.commit()
            print("Admin user created: username='admin', password='admin123'")

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)