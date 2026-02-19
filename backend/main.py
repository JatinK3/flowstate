from flask import Flask
from flask_cors import CORS

from routes.task_routes import task_bp
import os
from dotenv import load_dotenv

load_dotenv()

from database.db import db, create_database_if_not_exists

def create_app():
    create_database_if_not_exists()

    app = Flask(__name__)
    CORS(app)
    app.json.sort_keys = False
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("POSTGRES_DB_URI")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    
    # Bind db to app
    db.init_app(app)
    
    # Register Blueprints
    app.register_blueprint(task_bp)

    # Create tables
    with app.app_context():
        db.create_all()
        
    return app

app = create_app()

@app.route('/health')
def health():
    return {'status': 'ok'}

@app.route('/initdb', methods=['POST'])
def initdb():
    try:
        with app.app_context():
            db.create_all()
        return {'status': 'ok', 'message': 'Database initialized'}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}, 500

if __name__ == '__main__':
    app.run(debug=True, port=8000)