from sqlalchemy import create_engine, inspect
import os
from dotenv import load_dotenv

load_dotenv()
engine = create_engine(os.environ.get('DATABASE_URL'))
inspector = inspect(engine)

print("Patients columns:", [col['name'] for col in inspector.get_columns('patients')])
print("Users columns:", [col['name'] for col in inspector.get_columns('users')])
print("Conditions columns:", [col['name'] for col in inspector.get_columns('conditions')])
