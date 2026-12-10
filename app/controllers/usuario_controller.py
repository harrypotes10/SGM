from functools import wraps
from flask import request, g
from flask_restx import Namespace, Resource, fields
from app.services.usuario_service import UsuarioService, ErrorUsuario
from app.repositories.usuario_repository import UsuarioRepository


auth_ns = Namespace('Autenticacion', description='Inicio de sesion RF-01')
usuario_ns = Namespace('Usuarios', description='Gestion de cuentas RF-01')
login_model = auth_ns.model('InicioSesion', {
    'correo': fields.String(required=True, example='admin@example.invalid'),
    'password': fields.String(required=True, example='CLAVE_DE_PRUEBA')
})
crear_model = usuario_ns.model('CrearUsuario', {
    'nombre': fields.String(required=True, example='Cajero prueba'),
    'correo': fields.String(required=True, example='cajero@example.invalid'),
    'password': fields.String(required=True, example='CLAVE_DE_PRUEBA'),
    'rol': fields.String(required=True, enum=['Administrador', 'Cajero', 'Bodeguero'])
})
estado_model = usuario_ns.model('EstadoUsuario', {'estado': fields.Boolean(required=True)})


def requiere_admin(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            g.usuario = UsuarioService.autenticar(request.headers.get('Authorization'))
            if g.usuario.rol.lower() != 'administrador':
                raise ErrorUsuario('Permiso insuficiente.', 403)
            return fn(*args, **kwargs)
        except ErrorUsuario as exc:
            return {'message': str(exc)}, exc.codigo
    return wrapper


@auth_ns.route('/login')
class Login(Resource):
    @auth_ns.response(200, "Inicio de sesion exitoso")
    @auth_ns.response(400, "Solicitud invalida")
    @auth_ns.response(401, "Credenciales invalidas o cuenta inactiva")
    @auth_ns.response(503, "Configuracion de autenticacion no disponible")
    @auth_ns.expect(login_model, validate=True)
    def post(self):
        try:
            return UsuarioService.login(request.get_json()), 200
        except ErrorUsuario as exc:
            return {'message': str(exc)}, exc.codigo


@usuario_ns.route('/')
class Usuarios(Resource):

    @usuario_ns.response(200, "Consulta exitosa")
    @usuario_ns.response(401, 'Autenticacion requerida o invalida')
    @usuario_ns.response(403, 'Permiso insuficiente')
    @usuario_ns.response(503, 'Configuracion de autenticacion no disponible')
    @usuario_ns.doc(security='Bearer')
    @requiere_admin
    def get(self):
        return [
            UsuarioService.datos_publicos(u)
            for u in UsuarioRepository.listar()
        ], 200

    @usuario_ns.response(201, "Usuario creado")
    @usuario_ns.response(400, "Solicitud invalida")
    @usuario_ns.response(401, 'Autenticacion requerida o invalida')
    @usuario_ns.response(403, 'Permiso insuficiente')
    @usuario_ns.response(409, "Correo duplicado o conflicto de datos")
    @usuario_ns.response(503, 'Configuracion de autenticacion no disponible')
    @usuario_ns.doc(security='Bearer')
    @usuario_ns.expect(crear_model, validate=True)
    @requiere_admin
    def post(self):
        u = UsuarioService.crear(
            request.get_json(),
            actor=g.usuario
        )
        return UsuarioService.datos_publicos(u), 201


@usuario_ns.route('/<int:usuario_id>/estado')
class EstadoUsuario(Resource):
    @usuario_ns.response(200, "Estado actualizado correctamente")
    @usuario_ns.response(401, 'Autenticacion requerida o invalida')
    @usuario_ns.response(403, 'Permiso insuficiente')
    @usuario_ns.response(503, 'Configuracion de autenticacion no disponible')
    @usuario_ns.doc(security='Bearer')
    @usuario_ns.response(400, "Estado invalido o accion no permitida")
    @usuario_ns.response(404, "Usuario no encontrado")
    @usuario_ns.expect(estado_model, validate=True)
    @requiere_admin
    def patch(self, usuario_id):
        u = UsuarioService.cambiar_estado(usuario_id, request.get_json().get('estado'), g.usuario)
        return UsuarioService.datos_publicos(u), 200
