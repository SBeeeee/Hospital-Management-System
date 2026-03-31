from celery import Celery, Task
from celery.schedules import crontab
from flask import Flask
import csv
import io
from datetime import datetime, timedelta
import requests
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Attachment, FileContent, FileName, FileType, Disposition, Content
import base64

def celery_init_app(app: Flask) -> Celery:
    class FlaskTask(Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery_app = Celery(app.name, task_cls=FlaskTask)
    celery_app.config_from_object(app.config, namespace='CELERY')
    celery_app.set_default()
    app.extensions['celery'] = celery_app
    
    # Configure periodic tasks
    celery_app.conf.beat_schedule = {
        'daily-reminders': {
            'task': 'tasks.send_daily_reminders',
            'schedule': crontab(hour=8, minute=35),  # 8 AM daily
        },
        'monthly-reports': {
            'task': 'tasks.send_monthly_reports',
            'schedule': crontab(day_of_month=1, hour=9, minute=0),  # 9 AM on 1st of month
        },
    }
    
    return celery_app

# Import models here to avoid circular imports
from models import db, Appointment, Patient, Doctor, Treatment

# Create a temporary celery app for task registration
temp_celery = Celery('tasks')

@temp_celery.task(name='tasks.send_daily_reminders', bind=True)
def send_daily_reminders(self):
    """Send daily reminders to patients with appointments today"""
    from app import app
    
    with app.app_context():
        today = datetime.now().date()
        appointments = Appointment.query.filter_by(
            date=today,
            status='booked'
        ).all()
        
        sent_count = 0
        failed_count = 0
        
        for appointment in appointments:
            try:
                patient = appointment.patient
                doctor = appointment.doctor
                
                message = f"""
Reminder: You have an appointment today!

Patient: {patient.name}
Doctor: {doctor.name}
Specialization: {doctor.specialization}
Time: {appointment.time.strftime('%I:%M %p')}
Reason: {appointment.reason}

Please arrive 10 minutes early.

Hospital Contact: {doctor.phone}
                """
                
                # Try sending via Google Chat Webhook first
                if app.config.get('GOOGLE_CHAT_WEBHOOK'):
                    try:
                        response = requests.post(
                            app.config['GOOGLE_CHAT_WEBHOOK'],
                            json={'text': message},
                            timeout=10
                        )
                        if response.status_code == 200:
                            print(f"✅ Sent Google Chat reminder to {patient.name}")
                    except Exception as e:
                        print(f"⚠️  Google Chat failed for {patient.name}: {e}")
                
                # Send via email (primary method)
                if patient.user and patient.user.email:
                    try:
                        send_email(
                            to_email=patient.user.email,
                            subject='Appointment Reminder - Today',
                            body=message
                        )
                        sent_count += 1
                        print(f"✅ Sent email reminder to {patient.name}")
                    except Exception as e:
                        failed_count += 1
                        print(f"❌ Email failed for {patient.name}: {e}")
                else:
                    print(f"⚠️  No email found for {patient.name}")
                    
            except Exception as e:
                failed_count += 1
                print(f"❌ Error processing reminder for appointment {appointment.id}: {e}")
        
        result = f"Reminders: {sent_count} sent, {failed_count} failed (Total: {len(appointments)} appointments)"
        print(result)
        return result

@temp_celery.task(name='tasks.send_monthly_reports', bind=True)
def send_monthly_reports(self):
    """Send monthly activity reports to all doctors"""
    from app import app
    
    with app.app_context():
        doctors = Doctor.query.all()
        
        # Get last month's date range
        today = datetime.now()
        first_day_last_month = (today.replace(day=1) - timedelta(days=1)).replace(day=1)
        last_day_last_month = today.replace(day=1) - timedelta(days=1)
        
        sent_count = 0
        failed_count = 0
        
        for doctor in doctors:
            try:
                appointments = Appointment.query.filter(
                    Appointment.doctor_id == doctor.id,
                    Appointment.date >= first_day_last_month.date(),
                    Appointment.date <= last_day_last_month.date(),
                    Appointment.status == 'completed'
                ).all()
                
                if len(appointments) == 0:
                    print(f"ℹ️  No appointments for Dr. {doctor.name} last month, skipping report")
                    continue
                
                # Generate HTML report
                html_report = generate_monthly_report_html(
                    doctor, 
                    appointments, 
                    first_day_last_month, 
                    last_day_last_month
                )
                
                # Send via email
                send_email(
                    to_email=doctor.email,
                    subject=f'Monthly Activity Report - {first_day_last_month.strftime("%B %Y")}',
                    body=html_report,
                    html=True
                )
                sent_count += 1
                print(f"✅ Sent monthly report to Dr. {doctor.name}")
                
            except Exception as e:
                failed_count += 1
                print(f"❌ Failed to send report to Dr. {doctor.name}: {e}")
        
        result = f"Monthly reports: {sent_count} sent, {failed_count} failed (Total: {len(doctors)} doctors)"
        print(result)
        return result

@temp_celery.task(name='tasks.export_treatment_csv', bind=True)
def export_treatment_csv(self, patient_id, email):
    """Export patient treatment history as CSV and email it"""
    from app import app
    
    with app.app_context():
        try:
            patient = Patient.query.get(patient_id)
            if not patient:
                return {'status': 'error', 'message': 'Patient not found'}
            
            appointments = Appointment.query.filter_by(
                patient_id=patient_id,
                status='completed'
            ).order_by(Appointment.date.desc()).all()
            
            if not appointments:
                return {'status': 'error', 'message': 'No treatment history found'}
            
            # Create CSV
            output = io.StringIO()
            writer = csv.writer(output)
            
            # Write header
            writer.writerow([
                'Patient ID',
                'Patient Name',
                'Doctor Name',
                'Doctor Specialization',
                'Appointment Date',
                'Appointment Time',
                'Diagnosis',
                'Prescription',
                'Notes'
            ])
            
            # Write data
            for appointment in appointments:
                treatment = appointment.treatment
                writer.writerow([
                    patient.id,
                    patient.name,
                    appointment.doctor.name,
                    appointment.doctor.specialization,
                    appointment.date.strftime('%Y-%m-%d'),
                    appointment.time.strftime('%H:%M'),
                    treatment.diagnosis if treatment else 'N/A',
                    treatment.prescription if treatment else 'N/A',
                    treatment.notes if treatment else 'N/A'
                ])
            
            csv_content = output.getvalue()
            output.close()
            
            # Create email body (HTML)
            email_body = f"""
<h2>Dear {patient.name},</h2>

<p>Your treatment history export is ready!</p>

<h3>Summary:</h3>
<ul>
    <li><strong>Total Completed Appointments:</strong> {len(appointments)}</li>
    <li><strong>Export Date:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M')}</li>
</ul>

<p>Please find your complete treatment history attached as a CSV file.</p>

<p>Best regards,<br>
<strong>Hospital Management System</strong></p>
            """
            
            # Send email with CSV attachment
            send_email_with_attachment(
                to_email=email,
                subject='Your Treatment History - CSV Export',
                body=email_body,
                filename=f'treatment_history_{patient.id}_{datetime.now().strftime("%Y%m%d")}.csv',
                content=csv_content
            )
            
            result = {
                'status': 'success',
                'message': f'CSV exported and sent to {email}',
                'records': len(appointments)
            }
            print(f"✅ {result['message']} ({result['records']} records)")
            return result
            
        except Exception as e:
            error_msg = f'Failed to export CSV: {str(e)}'
            print(f"❌ {error_msg}")
            return {'status': 'error', 'message': error_msg}

def generate_monthly_report_html(doctor, appointments, start_date, end_date):
    """Generate HTML report for monthly activity"""
    total_appointments = len(appointments)
    
    diagnoses = {}
    prescriptions = {}
    
    for appointment in appointments:
        if appointment.treatment:
            diagnosis = appointment.treatment.diagnosis
            if diagnosis:
                diagnoses[diagnosis] = diagnoses.get(diagnosis, 0) + 1
            
            prescription = appointment.treatment.prescription
            if prescription:
                prescriptions[prescription] = prescriptions.get(prescription, 0) + 1
    
    html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ 
            font-family: Arial, sans-serif; 
            margin: 20px; 
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{ 
            color: #2c3e50; 
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        h2 {{ 
            color: #34495e; 
            margin-top: 30px; 
            border-left: 4px solid #3498db;
            padding-left: 10px;
        }}
        table {{ 
            border-collapse: collapse; 
            width: 100%; 
            margin-top: 15px; 
        }}
        th, td {{ 
            border: 1px solid #ddd; 
            padding: 12px; 
            text-align: left; 
        }}
        th {{ 
            background-color: #3498db; 
            color: white; 
            font-weight: bold;
        }}
        tr:nth-child(even) {{
            background-color: #f9f9f9;
        }}
        .summary {{ 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px; 
            border-radius: 8px; 
            margin-bottom: 20px;
        }}
        .summary p {{
            margin: 8px 0;
            font-size: 16px;
        }}
        .stat-box {{
            display: inline-block;
            background-color: rgba(255,255,255,0.2);
            padding: 10px 15px;
            border-radius: 5px;
            margin-right: 10px;
        }}
        .footer {{
            margin-top: 30px;
            text-align: center;
            color: #7f8c8d;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Monthly Activity Report</h1>
        <div class="summary">
            <p><strong>Doctor:</strong> {doctor.name}</p>
            <p><strong>Specialization:</strong> {doctor.specialization}</p>
            <p><strong>Period:</strong> {start_date.strftime('%B %d, %Y')} - {end_date.strftime('%B %d, %Y')}</p>
            <div style="margin-top: 15px;">
                <span class="stat-box">
                    <strong>Total Appointments:</strong> {total_appointments}
                </span>
            </div>
        </div>
        
        <h2>📅 Appointment Details</h2>
        <table>
            <tr>
                <th>Date</th>
                <th>Patient</th>
                <th>Diagnosis</th>
                <th>Treatment</th>
            </tr>
    """
    
    for appointment in appointments:
        html += f"""
            <tr>
                <td>{appointment.date.strftime('%Y-%m-%d')}</td>
                <td>{appointment.patient.name}</td>
                <td>{appointment.treatment.diagnosis if appointment.treatment else 'N/A'}</td>
                <td>{appointment.treatment.prescription if appointment.treatment else 'N/A'}</td>
            </tr>
        """
    
    html += """
        </table>
    """
    
    if diagnoses:
        html += """
        <h2>📋 Common Diagnoses</h2>
        <table>
            <tr>
                <th>Diagnosis</th>
                <th>Count</th>
            </tr>
        """
        for diagnosis, count in sorted(diagnoses.items(), key=lambda x: x[1], reverse=True)[:5]:
            html += f"""
            <tr>
                <td>{diagnosis}</td>
                <td>{count}</td>
            </tr>
            """
        html += "</table>"
    
    html += f"""
        <div class="footer">
            <p>Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
            <p>Hospital Management System</p>
        </div>
    </div>
</body>
</html>
    """
    
    return html

# =============================================
# SENDGRID EMAIL FUNCTIONS
# =============================================

def send_email(to_email, subject, body, html=False):
    """Send email using SendGrid API"""
    from app import app
    
    if not app.config.get('SENDGRID_API_KEY'):
        raise Exception("SENDGRID_API_KEY not configured in .env file")
    
    try:
        message = Mail(
            from_email=app.config['MAIL_DEFAULT_SENDER'],
            to_emails=to_email,
            subject=subject
        )
        
        if html:
            message.content = Content("text/html", body)
        else:
            message.content = Content("text/plain", body)
        
        sg = SendGridAPIClient(app.config['SENDGRID_API_KEY'])
        response = sg.send(message)
        
        print(f"✅ SendGrid email sent: Status {response.status_code}")
        return response
        
    except Exception as e:
        print(f"❌ SendGrid email failed: {e}")
        raise

def send_email_with_attachment(to_email, subject, body, filename, content):
    """Send email with CSV attachment using SendGrid"""
    from app import app
    
    if not app.config.get('SENDGRID_API_KEY'):
        raise Exception("SENDGRID_API_KEY not configured in .env file")
    
    try:
        message = Mail(
            from_email=app.config['MAIL_DEFAULT_SENDER'],
            to_emails=to_email,
            subject=subject,
            html_content=body  # Body is HTML for CSV exports
        )
        
        # Encode CSV content to base64
        encoded_content = base64.b64encode(content.encode()).decode()
        
        # Create attachment
        attached_file = Attachment(
            FileContent(encoded_content),
            FileName(filename),
            FileType('text/csv'),
            Disposition('attachment')
        )
        
        message.attachment = attached_file
        
        sg = SendGridAPIClient(app.config['SENDGRID_API_KEY'])
        response = sg.send(message)
        
        print(f"✅ SendGrid email with attachment sent: Status {response.status_code}")
        return response
        
    except Exception as e:
        print(f"❌ SendGrid email with attachment failed: {e}")
        raise