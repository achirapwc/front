import os
import requests
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from src.extensions import db




def startup_health_check(flask_app):
    """
    Perform startup checks:
    - Database connectivity
    - Backend availability
    - Backend health endpoint validation.
    """

    with flask_app.app_context():

        flask_app.logger.info(" Starting application health check")

        # ==================================
        #  Database Check
        # ==================================

        flask_app.logger.info("Checking database connection...")

        try:
            db.session.execute(text("SELECT 1"))
            db.session.commit()
            flask_app.logger.info("Database connection successful")

        except SQLAlchemyError as e:
            db.session.rollback()
            flask_app.logger.exception("Database connection failed")
            raise RuntimeError("Database connection failed") from e

        finally:
            db.session.remove()  




        # ==================================
        # Backend URL Check
        # ==================================

        backend_url = os.getenv("BACKEND_API_URL")

        if not backend_url:
            raise RuntimeError("BACKEND_API_URL is not set")

        if os.getenv("SKIP_BACKEND_HEALTHCHECK", "0") == "1":
            flask_app.logger.warning(
                " Skipping backend healthcheck (SKIP_BACKEND_HEALTHCHECK=1)"
            )
            return

        flask_app.logger.info(f"Checking backend reachability: {backend_url}")

        try:
            with requests.Session() as session:
                resp = session.get(backend_url, timeout=5)
                resp.raise_for_status()

        except requests.RequestException as e:
            flask_app.logger.exception("Backend base URL not reachable")
            raise RuntimeError("Backend not reachable") from e



        # ==================================
        #  Backend Health Endpoint
        # ==================================
        
        health_url = f"{backend_url.rstrip('/')}/health"
        flask_app.logger.info(f"Checking backend health endpoint: {health_url}")

        try:
            with requests.Session() as session:
                resp = session.get(health_url, timeout=5)
                resp.raise_for_status()
                health_data = resp.json()

        except requests.RequestException as e:
            flask_app.logger.exception("Health endpoint request failed")
            raise RuntimeError("Health endpoint failed") from e

        except ValueError:
            flask_app.logger.exception("Invalid JSON in health response")
            raise RuntimeError("Invalid health endpoint response")

        if health_data.get("status") != "ok":
            flask_app.logger.error(
                f"Unexpected health response: {health_data}"
            )
            raise RuntimeError(
                f"Unexpected health response: {health_data}"
            )

        flask_app.logger.info("Startup health check passed successfully")
