
from flask_migrate import Migrate
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_restx import Api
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

    # Configuracion de la documentacion Swagger
    api = Api(
        app,
        version="1.0",
        title="Sistema de Gestion de Minimercado",
        description="API REST del sistema SGM",
        doc="/swagger",
        authorizations={"Bearer": {"type": "apiKey", "in": "header", "name": "Authorization", "description": "Escriba Bearer seguido de un espacio y el token."}}
    )

    # Registro del modulo Configuracion
    from app.controllers.configuracion_controller import configuracion_ns

    api.add_namespace(
        configuracion_ns,
        path="/api/configuracion"
    )

    from app.controllers.proveedor_controller import proveedor_ns

    api.add_namespace(
        proveedor_ns,
        path="/api/proveedores"
    )

    from app.controllers.pedido_controller import pedido_ns

    api.add_namespace(
        pedido_ns,
        path="/api/pedidos"
    )

    from app.controllers.inventario_controller import inventario_ns
    api.add_namespace(inventario_ns, path="/api/inventario")

    from app.controllers.venta_controller import venta_ns
    api.add_namespace(venta_ns, path="/api/ventas")

    from app.controllers.promocion_controller import promocion_ns
    api.add_namespace(promocion_ns, path="/api/promociones")

    from app.controllers.caja_controller import caja_ns
    api.add_namespace(caja_ns, path="/api/caja")

    from app.controllers.cliente_controller import cliente_ns
    api.add_namespace(cliente_ns, path="/api/clientes")

    from app.controllers.reporte_controller import reporte_ns
    api.add_namespace(reporte_ns, path="/api/reportes")

    from app.controllers.usuario_controller import auth_ns, usuario_ns
    api.add_namespace(auth_ns, path="/api/auth")
    api.add_namespace(usuario_ns, path="/api/usuarios")

    from app.authorization import controlar_acceso
    app.before_request(controlar_acceso)

    @app.route("/")
    def inicio():
        return """
        <h1>Sistema de Gestion de Minimercado</h1>
        <p>Bienvenido al sistema SGM.</p>
        """

    @app.route("/test-db")
    def test_db():
        try:
            with db.engine.connect() as connection:
                connection.execute(text("SELECT 1"))

            return "Conexion con PostgreSQL exitosa."

        except Exception:
            app.logger.exception("Error de conexion a la base de datos")
            return "Error de conexion a la base de datos.", 500

    return app
