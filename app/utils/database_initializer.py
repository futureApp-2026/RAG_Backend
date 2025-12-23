import logging
from sqlalchemy import create_engine, text

from app.core.config import settings
from app.core.security import get_password_hash
from app.models.user import User
from app.db.database import SessionLocal

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_database_if_not_exists():
    """
    Create the database if it doesn't exist.
    """
    try:
        # Extract database name from URL
        db_url = settings.DATABASE_URL
        if "postgresql://" in db_url:
            # For PostgreSQL
            temp_url = db_url.rsplit('/', 1)[0] + "/postgres"
            db_name = db_url.rsplit('/', 1)[1]
            
            engine = create_engine(temp_url)
            conn = engine.connect()
            
            # Check if database exists
            result = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :db_name"),
                {"db_name": db_name}
            )
            
            exists = result.scalar() is not None
            
            if not exists:
                logger.info(f"Creating database: {db_name}")
                conn.execute(text(f"CREATE DATABASE {db_name}"))
                logger.info(f"Database {db_name} created successfully")
            else:
                logger.info(f"Database {db_name} already exists")
            
            conn.close()
            engine.dispose()
    except Exception as e:
        logger.error(f"Error creating database: {e}")
        raise


def create_tables():
    """
    Create all tables defined in models.
    """
    try:
        from app.db.database import engine
        from app.models.user import Base
        
        logger.info("Creating tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("Tables created successfully")
    except Exception as e:
        logger.error(f"Error creating tables: {e}")
        raise


def create_default_users():
    """
    Create default admin, doctor, and patient users if they don't exist.
    """
    db = SessionLocal()
    try:
        # Default users data
        default_users = [
            {
                "name": "admin",
                "username": "admin",
                "password": "Admin123!",
                "role": "admin",
                "isactive": True,
                "isdeleted": False
            },
            {
                "name": "doctor",
                "username": "doctor",
                "password": "Doctor123!",
                "role": "doctor",
                "isactive": True,
                "isdeleted": False
            },
            {
                "name": "patient",
                "username": "patient",
                "password": "Patient123!",
                "role": "patient",
                "isactive": True,
                "isdeleted": False
            }
        ]
        
        for user_data in default_users:
            # Check if user exists
            existing_user = db.query(User).filter(
                User.username == user_data["username"]
            ).first()
            
            if not existing_user:
                # Hash password
                hashed_password = get_password_hash(user_data["password"])
                user_data["password"] = hashed_password
                
                # Create user
                db_user = User(**user_data)
                db.add(db_user)
                logger.info(f"Created default user: {user_data['username']}")
            else:
                logger.info(f"User already exists: {user_data['username']}")
        
        db.commit()
        logger.info("Default users created/verified successfully")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating default users: {e}")
        raise
    finally:
        db.close()


def initialize_database():
    """
    Initialize the database: create if not exists, create tables, add default users.
    """
    try:
        logger.info("Starting database initialization...")
        
        # Create database if not exists
        create_database_if_not_exists()
        
        # Create tables
        create_tables()
        
        # Create default users
        create_default_users()
        
        logger.info("Database initialization completed successfully")
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise