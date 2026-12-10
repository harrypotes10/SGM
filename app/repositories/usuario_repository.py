from app import db
from app.models.usuario import Usuario


class UsuarioRepository:
    @staticmethod
    def por_correo(correo):
        return Usuario.query.filter_by(correo=correo).first()

    @staticmethod
    def por_id(usuario_id):
        return db.session.get(Usuario, usuario_id)

    @staticmethod
    def listar():
        return Usuario.query.order_by(Usuario.id).all()

    @staticmethod
    def agregar(usuario):
        db.session.add(usuario)
        db.session.flush()
        return usuario
