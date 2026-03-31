from app import app, celery

# This file is used to start the Celery beat scheduler
# Run with: celery -A celery_beat.celery beat --loglevel=info

if __name__ == '__main__':
    celery.start()