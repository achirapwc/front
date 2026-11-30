import os
from dotenv import load_dotenv
from pathlib import Path
from flask import current_app
from src.extensions import db




env_path = Path(__file__).resolve().parents[1] / '.env'
load_dotenv(dotenv_path=env_path)


###### CONFIG CLASS FOR .env VARS ACCESS

class Config:


    ###### TODO: to be removed after SSO validation #########
    ENV = os.getenv("ENV", "dev").lower()
    IS_LOCAL = ENV in ("dev", "local")
    SKIP_SSO = os.getenv("SKIP_SSO", "False") == "True"
    #########################################################

    DB_HOST = os.getenv("DB_HOST", "localhost") 
    DB_PORT = os.getenv("DB_PORT", "5432") 
    POSTGRES_DB = os.getenv("POSTGRES_DB", "mydb") 
    POSTGRES_USER = os.getenv("POSTGRES_USER", "auger") 
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "1234") 
    DB_SCHEMA = os.getenv("DB_SCHEMA", "public") 

    SQLALCHEMY_DATABASE_URI = (
        f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{DB_HOST}:{DB_PORT}/{POSTGRES_DB}"
        f"?options=-csearch_path%3D{DB_SCHEMA}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_size": 5,
        "max_overflow": 10,
        "pool_timeout": 30,
        "pool_recycle": 1800,
        "pool_pre_ping": True,
    }


    LOG_FILE_PATH =  os.getenv("LOG_FILE_PATH", "utils/app.log")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "DEBUG")

    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_REGION = os.getenv("AWS_REGION")
    S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")


    # S3 VARS
    FOLDER_INPUT_S3 = os.getenv("FOLDER_INPUT_S3","IN") 
    FOLDER_OUTPUT_S3 = os.getenv("FOLDER_OUTPUT_S3", "OUT") 

    SUBFOLDER_S3_RIESGOS = os.getenv("SUBFOLDER_S3_RIESGOS","RIESGOS")
    SUBFOLDER_S3_SGR = os.getenv("SUBFOLDER_S3_SGR","SGR")
    SUBFOLDER_S3_PWC = os.getenv("SUBFOLDER_S3_PWC","PWC")



    @staticmethod
    def set_additional_bd_config(server)-> None:

        @server.teardown_appcontext
        def teardown_db(exception=None):
            if exception:
                current_app.logger.error("Error during database teardown: %s", exception)
            try:
                db.session.remove()  # Properly close/rollback session
                current_app.logger.debug("Database session closed successfully.")
            except Exception as e:
                current_app.logger.error("Failed to close database session: %s", e)