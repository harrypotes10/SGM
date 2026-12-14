"""Pruebas HTTP sobre SQLite en memoria, sin tocar PostgreSQL del grupo."""
import unittest
from datetime import datetime
from decimal import Decimal
from unittest.mock import patch
from werkzeug.security import generate_password_hash
from config import Config
from app import create_app, db
from app.models.usuario import Usuario
from app.models.producto import Producto


class SGMPruebas(unittest.TestCase):
    def setUp(self):
        with patch.object(Config, 'SQLALCHEMY_DATABASE_URI', 'sqlite:///:memory:'):
            self.app = create_app()
        self.app.config.update(TESTING=True, SECRET_KEY='clave-exclusiva-de-pruebas-no-usar-externamente')
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        u = Usuario(nombre='Cajero prueba', correo='caja@example.invalid',
                    password_hash=generate_password_hash('solo-prueba-no-real'), rol='Cajero', estado=True)
        p = Producto(codigo='TEST-01', nombre='Arroz', categoria='Alimentos', precio_compra=2,
                     precio_venta=3, stock_actual=10, stock_minimo=5, estado=True)
        admin = Usuario(nombre='Admin prueba', correo='admin@example.invalid',
                        password_hash=generate_password_hash('solo-prueba-no-real'), rol='Administrador', estado=True)
        db.session.add_all([u, p, admin]); db.session.commit()
        self.admin_id = admin.id
        self.uid, self.pid = u.id, p.id
        self.http = self.app.test_client()
        self.caja = self.login(u.correo)
        self.admin = self.login(admin.correo)
        self.fecha = datetime.utcnow().date().isoformat()
        self.filtro = {'inicio': self.fecha, 'fin': self.fecha}

    def tearDown(self):
        db.session.remove(); db.drop_all(); self.ctx.pop()

    def login(self, correo):
        r = self.http.post('/api/auth/login', json={'correo': correo, 'password': 'solo-prueba-no-real'})
        self.assertEqual(r.status_code, 200)
        return {'Authorization': 'Bearer ' + r.get_json()['access_token']}

    def post(self, ruta, datos, esperado=201):
        headers = self.admin if ruta == 'caja/movimientos' else self.caja
        r = self.http.post('/api/' + ruta, json=datos, headers=headers)
        self.assertEqual(r.status_code, esperado, r.get_data(as_text=True))
        return r.get_json()

    def get(self, ruta, esperado=200, filtro=None):
        headers = self.admin if ruta.startswith('reportes/') or ruta.endswith('/historial') else self.caja
        r = self.http.get('/api/' + ruta, query_string=filtro, headers=headers)
        self.assertEqual(r.status_code, esperado, r.get_data(as_text=True))
        return r.get_json()

    def abrir(self):
        return self.post('caja/abrir', {'usuario_id': self.uid, 'saldo_inicial': 20})['id']

    def venta(self, sid, cantidad, metodo, cid=None, esperado=201):
        data = {'usuario_id': self.uid, 'sesion_caja_id': sid, 'metodo_pago': metodo,
                'importe_recibido': 3 * cantidad,
                'detalles': [{'producto_id': self.pid, 'cantidad': cantidad}]}
        if cid is not None:
            data['cliente_id'] = cid
        return self.post('ventas/', data, esperado)

    def test_clientes_validacion(self):
        datos = {'nombre': 'Cliente A', 'identificacion': 'TEST-A'}
        cid = self.post('clientes/', datos)['id']
        self.post('clientes/', datos, 409)
        self.post('clientes/', {'nombre': ' ', 'identificacion': 'X'}, 400)
        self.assertEqual(self.get(f'clientes/{cid}')['nombre'], 'Cliente A')
        self.get('clientes/999', 404)
        self.get(f'clientes/{cid}/historial', 400, {'inicio': '2026-12-31', 'fin': '2026-12-01'})

    def test_historial_y_reportes(self):
        cid = self.post('clientes/', {'nombre': 'A', 'identificacion': 'A'})['id']
        otro = self.post('clientes/', {'nombre': 'B', 'identificacion': 'B'})['id']
        sid = self.abrir()
        self.venta(sid, 2, 'Efectivo', cid)
        self.venta(sid, 1, 'Tarjeta', cid)
        self.venta(sid, 1, 'Transferencia')
        self.venta(sid, 1, 'Efectivo', otro)
        historial = self.get(f'clientes/{cid}/historial', filtro=self.filtro)
        self.assertEqual(len(historial), 2)
        self.assertEqual(sum(x['total'] for x in historial), 9)
        inv = self.get('reportes/inventario')[0]
        self.assertEqual(inv['stock_actual'], 5)
        self.assertTrue(inv['stock_bajo'])
        v = self.get('reportes/ventas', filtro=self.filtro)
        self.assertEqual(v['por_producto'][0]['unidades'], 5)
        self.assertEqual(v['por_categoria'][0]['monto_neto'], 15)
        frecuencia = self.get('reportes/clientes-frecuentes', filtro=self.filtro)
        self.assertEqual([(x['cliente_id'], x['compras']) for x in frecuencia], [(cid, 2), (otro, 1)])
        self.get('reportes/ventas', 400, {'inicio': 'mal', 'fin': self.fecha})

    def test_caja(self):
        sid = self.abrir()
        self.post('caja/abrir', {'usuario_id': self.uid, 'saldo_inicial': 20}, 400)
        self.venta(sid, 2, 'Efectivo')
        self.venta(sid, 1, 'Tarjeta')
        self.venta(sid, 1, 'Transferencia')
        base = {'sesion_caja_id': sid, 'usuario_id': self.admin_id, 'concepto': 'Prueba'}
        self.post('caja/movimientos', dict(base, tipo='Ingreso', importe=10))
        self.post('caja/movimientos', dict(base, tipo='Egreso', importe=5))
        self.post('caja/movimientos', dict(base, tipo='Egreso', importe=100), 400)
        self.get(f'reportes/caja/{sid}', 409)
        cierre = self.post('caja/cerrar', {'sesion_caja_id': sid, 'usuario_id': self.uid, 'saldo_contado': 29}, 200)
        self.assertEqual(cierre['saldo_esperado'], 31)
        self.assertEqual(cierre['diferencia'], -2)
        reporte = self.get(f'reportes/caja/{sid}')
        self.assertEqual(reporte['ventas_efectivo'], 6)
        self.assertEqual(reporte['ingresos'], 10)
        self.assertEqual(reporte['egresos'], 5)
        self.assertEqual(reporte['diferencia'], -2)
        self.venta(sid, 1, 'Efectivo', esperado=400)
        self.post('caja/movimientos', dict(base, tipo='Ingreso', importe=1), 400)

    def test_swagger_y_categoria(self):
        spec = self.http.get('/swagger.json')
        self.assertEqual(spec.status_code, 200)
        paths = spec.get_json()['paths']
        self.assertIn('/api/clientes/', paths)
        self.assertIn('/api/reportes/ventas', paths)
        r = self.http.patch(f'/api/inventario/productos/{self.pid}/categoria', json={'categoria': 'Granos'}, headers=self.admin)
        self.assertEqual(r.status_code, 200, r.get_data(as_text=True))
        self.assertEqual(self.get('reportes/inventario')[0]['categoria'], 'Granos')


if __name__ == '__main__':
    unittest.main()
