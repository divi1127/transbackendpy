class Config:
    # ✅ MySQL Database configuration
    DB_SERVER = "localhost"
    DB_USERNAME = "root"
    DB_PASSWORD = ""
    DB_PORT = "3306"
    DB_NAME = "Transportdb"

    # ✅ SQLAlchemy URI format for MySQL with PyMySQL
    SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://root:@localhost:3306/Transportdb"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
