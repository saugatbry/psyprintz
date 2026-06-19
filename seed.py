from app import create_app
from printshop.models import db, User
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='psyflowz').first():
        admin = User(
            username='psyflowz',
            password_hash=generate_password_hash('shreya')
        )
        db.session.add(admin)
        db.session.commit()
        print('Default admin user created: psyflowz / shreya')
    else:
        print('Admin user already exists.')
