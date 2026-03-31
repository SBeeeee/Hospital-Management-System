from app import app, celery

# This file is used to start the Celery worker
# Windows: celery -A celery_worker.celery worker --pool=solo --loglevel=info

if __name__ == '__main__':
    celery.start()