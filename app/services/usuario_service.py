import hashlib
from flask import current_app
from itsdangerous import URLSafeTimedSerializer, BadData
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models.usuario import Usuario
from app.models.auditoria import Auditoria
from app.repositories.usuario_repository import UsuarioRepository as Repo


ROLES = {'administrador': 'Administrador', 'cajero': 'Cajero', 'bodeguero': 'Bodeguero'}
TOKEN_MAX_AGE = 3600


class ErrorUsuario(Exception):
    def __init__(self, mensaje, codigo):
        super().__init__(mensaje)
        self.codigo = codigo


def serializer():
    clave = current_app.config.get('SECRET_KEY')
    if not isinstance(clave, str) or len(clave) < 32 or clave == 'clave-desarrollo-sgm':
        raise ErrorUsuario('Configure una SECRET_KEY segura antes de autenticar.', 503)
    return URLSafeTimedSerializer(clave, salt='sgm-auth-v1')


def huella(usuario):
    return hashlib.sha256((usuario.password_hash + ':' + usuario.rol).encode()).hexdigest()


class UsuarioService:
    @staticmethod
    def datos_publicos(u):
        return dict(id=u.id, nombre=u.nombre, correo=u.correo, rol=u.rol, estado=u.estado)

    @staticmethod
    def crear(datos, actor=None):
        nombre = datos.get('nombre', '')
        correo = datos.get('correo', '')
        password = datos.get('password', '')
        rol = datos.get('rol', '')
        if not all(isinstance(v, str) for v in (nombre, correo, password, rol)):
            raise ErrorUsuario('Datos invalidos.', 400)
        nombre, correo = nombre.strip(), correo.strip().lower()
        rol = ROLES.get(rol.strip().lower())
        if not nombre or len(nombre) > 100 or len(correo) > 120 or correo.count('@') != 1 or any(c.isspace() for c in correo) or not all(correo.split('@')) or not rol or not 12 <= len(password) <= 128:
            raise ErrorUsuario('Nombre, correo, rol o password invalidos (12 a 128 caracteres).', 400)
        if Repo.por_correo(correo):
            raise ErrorUsuario('Correo ya registrado.', 409)
        try:
            usuario = Repo.agregar(Usuario(nombre=nombre, correo=correo, password_hash=generate_password_hash(password), rol=rol, estado=True))
            if actor:
                db.session.add(Auditoria(usuario_id=actor.id, accion='crear_usuario', entidad='usuarios', entidad_id=usuario.id))
            db.session.commit()
            return usuario
        except IntegrityError as exc:
            db.session.rollback()
            raise ErrorUsuario('No se pudo registrar la cuenta por conflicto de datos.', 409) from exc

    @staticmethod
    def login(datos):
        correo, password = datos.get('correo'), datos.get('password')
        if not isinstance(correo, str) or not isinstance(password, str) or len(correo) > 120 or len(password) > 128:
            raise ErrorUsuario('Credenciales invalidas.', 401)
        u = Repo.por_correo(correo.strip().lower())
        if not u or not u.estado or not check_password_hash(u.password_hash, password):
            raise ErrorUsuario('Credenciales invalidas o cuenta inactiva.', 401)
        token = serializer().dumps({'uid': u.id, 'v': huella(u), 'tv': u.token_version})
        return {'access_token': token, 'token_type': 'Bearer', 'expires_in': TOKEN_MAX_AGE, 'usuario': UsuarioService.datos_publicos(u)}

    @staticmethod
    def autenticar(header):
        partes = (header or '').split()
        if len(partes) != 2 or partes[0].lower() != 'bearer':
            raise ErrorUsuario('Autenticacion requerida.', 401)
        try:
            datos = serializer().loads(partes[1], max_age=TOKEN_MAX_AGE)
            if not isinstance(datos, dict) or not isinstance(datos.get('uid'), int):
                raise ValueError('Token invalido')
            u = Repo.por_id(datos['uid'])
        except (BadData, ValueError):
            raise ErrorUsuario('Token invalido o vencido.', 401) from None
        if not u or not u.estado or datos.get('v') != huella(u) or datos.get('tv') != u.token_version:
            raise ErrorUsuario('Cuenta inactiva o token invalido.', 401)
        return u

    @staticmethod
    def cambiar_estado(usuario_id, estado, actor):
        if not isinstance(estado, bool):
            raise ErrorUsuario('El estado debe ser booleano.', 400)
        u = Repo.por_id(usuario_id)
        if not u:
            raise ErrorUsuario('Usuario no encontrado.', 404)
        if u.id == actor.id and not estado:
            raise ErrorUsuario('No puede desactivar su propia cuenta.', 400)
        if u.estado != estado:
            u.estado = estado
            u.token_version += 1
            db.session.add(Auditoria(usuario_id=actor.id, accion='activar_usuario' if estado else 'desactivar_usuario', entidad='usuarios', entidad_id=u.id))
            db.session.commit()
        return u
