"""Pruebas de RF-01 en SQLite temporal."""
import unittest
from unittest.mock import patch
from app import create_app, db
from config import Config
from app.services.usuario_service import UsuarioService
from app.models.usuario import Usuario
from app.models.auditoria import Auditoria


class UsuariosPruebas(unittest.TestCase):
    def setUp(self):
        with patch.object(Config, 'SQLALCHEMY_DATABASE_URI', 'sqlite:///:memory:'):
            self.app = create_app()
        self.app.config.update(TESTING=True, SECRET_KEY='clave-exclusiva-de-pruebas-no-usar-externamente')
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self.http = self.app.test_client()
        UsuarioService.crear(dict(nombre='Admin', correo='admin@example.invalid', password='prueba-admin-2026', rol='Administrador'))
        self.datos = dict(nombre='Cajero', correo='caja@example.invalid', password='prueba-caja-2026', rol='Cajero')
        self.admin = self.login('admin@example.invalid', 'prueba-admin-2026')

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def login(self, correo, password, esperado=200):
        r = self.http.post('/api/auth/login', json=dict(correo=correo, password=password))
        self.assertEqual(r.status_code, esperado, r.get_data(as_text=True))
        return {'Authorization': 'Bearer ' + r.get_json()['access_token']} if esperado == 200 else None

    def crear(self):
        r = self.http.post('/api/usuarios/', json=self.datos, headers=self.admin)
        self.assertEqual(r.status_code, 201, r.get_data(as_text=True))
        self.assertNotIn('password_hash', r.get_json())
        return r.get_json()['id']

    def test_crear_desactivar_y_denegar_login(self):
        uid = self.crear()
        caja = self.login(self.datos['correo'], self.datos['password'])
        r = self.http.patch(f'/api/usuarios/{uid}/estado', json={'estado': False}, headers=self.admin)
        self.assertEqual(r.status_code, 200)
        self.login(self.datos['correo'], self.datos['password'], 401)
        self.assertEqual(self.http.get('/api/usuarios/', headers=caja).status_code, 401)
        self.assertEqual(Auditoria.query.filter_by(entidad_id=uid).count(), 2)

    def test_hash_y_duplicados(self):
        uid = self.crear()
        self.assertNotEqual(db.session.get(Usuario, uid).password_hash, self.datos['password'])
        self.assertEqual(self.http.post('/api/usuarios/', json=self.datos, headers=self.admin).status_code, 409)
        self.login('admin@example.invalid', 'incorrecta', 401)

    def test_restricciones_usuarios(self):
        self.crear()
        caja = self.login(self.datos['correo'], self.datos['password'])
        self.assertEqual(self.http.get('/api/usuarios/').status_code, 401)
        self.assertEqual(self.http.get('/api/usuarios/', headers=caja).status_code, 403)
        self.assertEqual(self.http.get('/api/usuarios/', headers=self.admin).status_code, 200)
        self.assertEqual(self.http.get('/api/usuarios/', headers={'Authorization': 'Bearer invalido'}).status_code, 401)

    def test_token_revocado_tras_reactivacion(self):
        uid = self.crear()
        antiguo = self.login(self.datos['correo'], self.datos['password'])
        ruta = f'/api/usuarios/{uid}/estado'
        for estado in (False, True):
            r = self.http.patch(ruta, json={'estado': estado}, headers=self.admin)
            self.assertEqual(r.status_code, 200)
            self.assertEqual(self.http.get('/api/usuarios/', headers=antiguo).status_code, 401)
        nuevo = self.login(self.datos['correo'], self.datos['password'])
        self.assertNotEqual(antiguo, nuevo)
        self.assertEqual(self.http.get('/api/usuarios/', headers=nuevo).status_code, 403)

    def test_swagger_documenta_errores_auth(self):
        rutas = self.http.get('/swagger.json').get_json()['paths']
        for ruta, metodo, codigos in (
            ('/api/auth/login', 'post', ('400', '401', '503')),
            ('/api/usuarios/', 'get', ('401', '403')),
            ('/api/usuarios/', 'post', ('201', '400', '409')),
            ('/api/usuarios/{usuario_id}/estado', 'patch', ('400', '404')),
        ):
            self.assertTrue(set(codigos).issubset(rutas[ruta][metodo]['responses']))
