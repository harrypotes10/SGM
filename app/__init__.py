from flask_migrate import Migrate
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from config import Config

db = SQLAlchemy()
migrate = Migrate()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    from app import models

    @app.route("/")
    def inicio():
        return """
        <h1>Sistema de Gestión de Minimercado</h1>
        <p>Bienvenido al sistema SGM.</p>
        """

    @app.route("/test-db")
    def test_db():
        try:
            with db.engine.connect() as connection:
                connection.execute(text("SELECT 1"))

            return "Conexion con PostgreSQL exitosa."

        except Exception as e:
            return f"Error de conexion: {str(e)}", 500

    return app
