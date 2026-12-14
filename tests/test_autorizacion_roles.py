"""Pruebas HTTP de permisos RNF-03 y actor autenticado, en SQLite temporal."""
import re
import unittest
from unittest.mock import patch
from app import create_app, db
from app.authorization import PERMISOS
from app.models.producto import Producto
from app.models.sesion_caja import SesionCaja
from app.models.movimiento_caja import MovimientoCaja
from app.services.usuario_service import UsuarioService
from config import Config


class RolesPruebas(unittest.TestCase):
    def setUp(self):
        with patch.object(Config, 'SQLALCHEMY_DATABASE_URI', 'sqlite:///:memory:'):
            self.app = create_app()
        self.app.config.update(TESTING=True, SECRET_KEY='clave-exclusiva-de-pruebas-no-usar-externamente')
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self.http = self.app.test_client()
        self.headers, self.ids = {}, {}
        for rol in ('Administrador', 'Cajero', 'Bodeguero'):
            correo = rol.lower() + '@example.invalid'
            u = UsuarioService.crear(dict(nombre=rol, correo=correo, password='solo-prueba-no-real', rol=rol))
            self.ids[rol] = u.id
            r = self.http.post('/api/auth/login', json=dict(correo=correo, password='solo-prueba-no-real'))
            self.assertEqual(r.status_code, 200)
            self.headers[rol] = {'Authorization': 'Bearer ' + r.get_json()['access_token']}
        p = Producto(codigo='ROLES-01', nombre='Arroz', categoria='Alimentos', precio_compra=2,
                     precio_venta=3, stock_actual=10, stock_minimo=5, estado=True)
        db.session.add(p)
        db.session.commit()
        self.pid = p.id

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def llamar(self, metodo, ruta, rol=None, datos=None, esperado=200):
        r = self.http.open(ruta, method=metodo, headers=self.headers.get(rol, {}), json=datos)
        self.assertEqual(r.status_code, esperado, (metodo, ruta, rol, r.get_data(as_text=True)))
        return r.get_json(silent=True)

    def test_cobertura_y_denegacion_sin_token(self):
        operaciones = {(m, r.rule) for r in self.app.url_map.iter_rules() if r.rule.startswith('/api/')
                       for m in r.methods - {'HEAD', 'OPTIONS'}}
        self.assertEqual(operaciones, set(PERMISOS) | {('POST', '/api/auth/login')})
        for metodo, ruta in PERMISOS:
            with self.subTest(metodo=metodo, ruta=ruta):
                concreta = re.sub(r'<int:[^>]+>', '1', ruta)
                self.llamar(metodo, concreta, esperado=401)
        self.llamar('HEAD', '/api/reportes/inventario', esperado=401)

    def test_permisos_por_rol(self):
        self.llamar('GET', '/api/inventario/productos', 'Cajero')
        self.llamar('GET', '/api/inventario/productos', 'Bodeguero')
        self.llamar('GET', '/api/proveedores/', 'Bodeguero')
        self.llamar('GET', '/api/reportes/inventario', 'Administrador')
        for rol, metodo, ruta in (
            ('Cajero', 'GET', '/api/reportes/inventario'),
            ('Cajero', 'POST', f'/api/inventario/productos/{self.pid}/ajustes'),
            ('Cajero', 'POST', '/api/caja/movimientos'),
            ('Cajero', 'GET', '/api/clientes/1/historial'),
            ('Cajero', 'GET', '/api/proveedores/'),
            ('Bodeguero', 'POST', '/api/ventas/'),
            ('Bodeguero', 'POST', '/api/caja/abrir'),
            ('Bodeguero', 'PATCH', f'/api/inventario/productos/{self.pid}/categoria'),
            ('Cajero', 'PATCH', f'/api/inventario/productos/{self.pid}/stock-minimo'),
            ('Bodeguero', 'GET', '/api/reportes/inventario'),
        ):
            with self.subTest(rol=rol, ruta=ruta):
                self.llamar(metodo, ruta, rol, esperado=403)
        self.assertEqual(db.session.get(Producto, self.pid).stock_actual, 10)

    def test_actualizar_stock_minimo_y_alertas_con_permisos(self):
        ruta = f'/api/inventario/productos/{self.pid}/stock-minimo'
        self.assertEqual(self.llamar('GET', '/api/inventario/alertas', 'Bodeguero'), [])
        actualizado = self.llamar('PATCH', ruta, 'Bodeguero', {'stock_minimo': 10})
        self.assertEqual(actualizado['stock_minimo'], 10)
        self.assertEqual([p['id'] for p in self.llamar('GET', '/api/inventario/alertas', 'Bodeguero')], [self.pid])
        self.llamar('PATCH', ruta, 'Cajero', {'stock_minimo': 20}, 403)
        self.llamar('PATCH', ruta, 'Administrador', {'stock_minimo': -1}, 400)
        self.llamar('PATCH', '/api/inventario/productos/999999/stock-minimo',
                    'Administrador', {'stock_minimo': 10}, 404)
        self.assertEqual(db.session.get(Producto, self.pid).stock_minimo, 10)

    def test_actor_no_suplantable(self):
        self.llamar('POST', '/api/caja/abrir', 'Cajero',
                    {'saldo_inicial': 20, 'usuario_id': self.ids['Administrador']}, 403)
        self.assertEqual(SesionCaja.query.count(), 0)
        sesion = self.llamar('POST', '/api/caja/abrir', 'Cajero', {'saldo_inicial': 20}, 201)
        self.assertEqual(sesion['usuario_apertura_id'], self.ids['Cajero'])
        datos = {'sesion_caja_id': sesion['id'], 'metodo_pago': 'Efectivo',
                 'importe_recibido': 3,
                 'detalles': [{'producto_id': self.pid, 'cantidad': 1}]}
        self.llamar('POST', '/api/ventas/', 'Cajero', dict(datos, usuario_id=self.ids['Administrador']), 403)
        venta = self.llamar('POST', '/api/ventas/', 'Cajero', datos, 201)
        self.assertEqual(venta['usuario_id'], self.ids['Cajero'])
        self.assertEqual(db.session.get(Producto, self.pid).stock_actual, 9)

    def test_movimientos_solo_administrador(self):
        sesion = self.llamar('POST', '/api/caja/abrir', 'Cajero', {'saldo_inicial': 20}, 201)
        datos = dict(sesion_caja_id=sesion['id'], tipo='Egreso', concepto='Prueba', importe=5)
        self.llamar('POST', '/api/caja/movimientos', 'Cajero', datos, 403)
        self.llamar('POST', '/api/caja/movimientos', 'Administrador',
                    dict(datos, usuario_id=self.ids['Cajero']), 403)
        self.assertEqual(MovimientoCaja.query.count(), 0)
        mov = self.llamar('POST', '/api/caja/movimientos', 'Administrador', datos, 201)
        self.assertEqual(mov['usuario_id'], self.ids['Administrador'])
        self.assertEqual(MovimientoCaja.query.count(), 1)

    def test_swagger_seguridad_por_operacion(self):
        spec = self.http.get('/swagger.json').get_json()
        for metodo, ruta in PERMISOS:
            ruta = re.sub(r'<int:([^>]+)>', r'{\1}', ruta)
            op = spec['paths'][ruta][metodo.lower()]
            self.assertIn({'Bearer': []}, op.get('security', []), (metodo, ruta))
            self.assertTrue({'401', '403', '503'}.issubset(op['responses']), (metodo, ruta))
        self.assertFalse(spec['paths']['/api/auth/login']['post'].get('security'))
