from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine, text
from sqlalchemy.exc import ProgrammingError
import os

db = SQLAlchemy()

def create_database_if_not_exists():
    if os.environ.get('TESTING') == 'True':
        return

    db_uri = os.getenv("POSTGRES_DB_URI")
    if not db_uri:
        return
    try:
        if 'postgresql' in db_uri:
            base_uri = db_uri.rsplit('/', 1)[0] + '/postgres'
            db_name = db_uri.rsplit('/', 1)[1]
            
            engine = create_engine(base_uri, isolation_level="AUTOCOMMIT")
            
            with engine.connect() as conn:
                result = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'"))
                if not result.fetchone():
                    print(f"Database '{db_name}' does not exist. Creating...")
                    conn.execute(text(f"CREATE DATABASE {db_name}"))
                    print(f"Database '{db_name}' created successfully.")
                else:
                    print(f"Database '{db_name}' already exists.")
                    
    except Exception as e:
        print(f"Warning: Could not check/create database: {e}")
        pass