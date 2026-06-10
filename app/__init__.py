from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os

db = SQLAlchemy()

def create_app():
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    
    # Konfigurasi database SQLite
    basedir = os.path.abspath(os.path.dirname(__file__))
    if os.environ.get('VERCEL') or os.environ.get('VERCEL_ENV'):
        # Vercel hanya mengizinkan write ke /tmp
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:////tmp/app.db'
    else:
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, '..', 'app.db')
        
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    with app.app_context():
        from . import models
        db.create_all()
        
        from . import routes
        app.register_blueprint(routes.bp)

    return app
