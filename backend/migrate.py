import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.environ.get('DATABASE_URL')

def run_migration():
    if not DATABASE_URL:
        print("DATABASE_URL not found!")
        return
        
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        with conn.begin():
            try:
                # Add first_name and last_name to users
                conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS first_name VARCHAR;"))
                conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS last_name VARCHAR;"))
                
                # Update patients table
                conn.execute(text("ALTER TABLE patients ADD COLUMN IF NOT EXISTS date_of_birth DATE;"))
                
                # Populate date_of_birth backwards from age
                # For age = 21, birth_year = extract(year from current_date) - 21
                conn.execute(text("""
                    UPDATE patients 
                    SET date_of_birth = make_date(
                        (extract(year from current_date) - age)::int, 
                        1, 
                        1
                    )
                    WHERE date_of_birth IS NULL;
                """))
                
                # Optional: Ensure it's not null going forward
                conn.execute(text("ALTER TABLE patients ALTER COLUMN date_of_birth SET NOT NULL;"))
                
                # Drop age column safely
                conn.execute(text("ALTER TABLE patients DROP COLUMN IF EXISTS age;"))
                
                # Update conditions and medications
                conn.execute(text("ALTER TABLE conditions ADD COLUMN IF NOT EXISTS created_by_name VARCHAR;"))
                conn.execute(text("ALTER TABLE medications ADD COLUMN IF NOT EXISTS created_by_name VARCHAR;"))
                
                print("Migration successful! 🚀")
            except Exception as e:
                print(f"Migration failed: {e}")

if __name__ == "__main__":
    run_migration()
