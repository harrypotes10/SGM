"""RF-13 y RF-14: pruebas HTTP con base temporal y tokens reales."""
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch
from app import create_app, db
from app.models.producto import Producto
from app.models.promocion import Promocion
from app.models.venta import Venta
from app.models.ticket import Ticket
from app.models.factura import Factura
from app.models.pago import Pago
from app.models.movimiento_stock import MovimientoStock
from app.services.usuario_service import UsuarioService
from config import Config


class ComprobantesPruebas(unittest.TestCase):
    def setUp(self):
        with patch.object(Config, 'SQLALCHEMY_DATABASE_URI', 'sqlite:///:memory:'):
            self.app = create_app()
        self.app.config.update(
    TESTING=True,
    SECRET_KEY='clave-exclusiva-de-pruebas-no-usar-externamente',
    FACTURACION_MODO='simulada'
)
        self.ctx = self.app.app_context()
        self.ctx.push()
        self.addCleanup(self.ctx.pop)
        db.create_all()
        self.addCleanup(self.limpiar)
        self.http = self.app.test_client()
        self.headers = {}
        for rol in ('Administrador', 'Cajero', 'Bodeguero'):
            correo = rol.lower() + '@example.invalid'
            UsuarioService.crear(dict(nombre=rol, correo=correo, password='solo-prueba-no-real', rol=rol))
            r = self.http.post('/api/auth/login', json=dict(correo=correo, password='solo-prueba-no-real'))
            self.assertEqual(r.status_code, 200)
            self.headers[rol] = {'Authorization': 'Bearer ' + r.get_json()['access_token']}
        p = Producto(codigo='TKT-01', nombre='Producto prueba', categoria='Alimentos', precio_compra=2,
                     precio_venta=5, stock_actual=10, stock_minimo=1, estado=True)
        db.session.add(p); db.session.commit()
        self.pid = p.id
        self.sid = self.llamar('POST', '/api/caja/abrir', datos={'saldo_inicial': 20}, esperado=201)['id']
        self.vid = self.venta()
        self.ruta = f'/api/ventas/{self.vid}'

    def limpiar(self):
        db.session.remove(); db.drop_all()

    def llamar(self, metodo, ruta, rol='Cajero', datos=None, esperado=200):
        r = self.http.open(ruta, method=metodo, json=datos, headers=self.headers.get(rol, {}))
        self.assertEqual(r.status_code, esperado, (ruta, r.get_data(as_text=True)))
        return r.get_json()

    def venta(self):
        return self.llamar('POST', '/api/ventas/', datos=dict(sesion_caja_id=self.sid, metodo_pago='Efectivo',
            importe_recibido=10, detalles=[dict(producto_id=self.pid, cantidad=2)]), esperado=201)['id']

    def conteos(self):
        return (Venta.query.count(), Ticket.query.count(), Pago.query.count(), MovimientoStock.query.count(),
                db.session.get(Producto, self.pid).stock_actual)

    def test_ticket_total_diez_y_reconsulta(self):
        antes = self.conteos()
        t = self.llamar('GET', self.ruta + '/ticket')
        self.assertEqual(t['total'], 10)
        self.assertEqual(t['importe_pago'], 10)
        self.assertEqual(t['metodo_pago'], 'Efectivo')
        self.assertIsNone(t['cliente_id'])
        self.assertEqual(t['detalles'][0]['cantidad'], 2)
        self.assertEqual(t['detalles'][0]['precio_unitario'], 5)
        self.assertEqual(t['numero'], self.llamar('GET', self.ruta + '/ticket')['numero'])
        self.assertEqual(self.conteos(), antes)
        otro = self.venta()
        self.assertNotEqual(t['numero'], self.llamar('GET', f'/api/ventas/{otro}/ticket')['numero'])

    def test_ticket_descuento_persistido(self):
        ahora = datetime.utcnow()
        db.session.add(Promocion(nombre='Promo prueba', producto_id=self.pid,
                                porcentaje_descuento=20, fecha_inicio=ahora - timedelta(days=1),
                                fecha_fin=ahora + timedelta(days=1), estado=True))
        db.session.commit()
        vid = self.llamar('POST', '/api/ventas/', datos=dict(sesion_caja_id=self.sid,
            metodo_pago='Efectivo', importe_recibido=8,
            detalles=[dict(producto_id=self.pid, cantidad=2)]), esperado=201)['id']
        t = self.llamar('GET', f'/api/ventas/{vid}/ticket')
        self.assertEqual((t['subtotal'], t['descuento'], t['total']), (10, 2, 8))
        self.assertEqual(t['detalles'][0]['descuento_porcentaje'], 20)
        self.assertEqual(t['detalles'][0]['subtotal'], 8)

    def test_promociones_aceptan_limites_y_aplican_solo_mayor(self):
        inicio = (datetime.utcnow() - timedelta(days=1)).isoformat()
        fin = (datetime.utcnow() + timedelta(days=1)).isoformat()
        base = {'nombre': 'Promo límite', 'producto_id': self.pid,
                'fecha_inicio': inicio, 'fecha_fin': fin}
        for valor in (0, 100):
            respuesta = self.llamar('POST', '/api/promociones/', rol='Administrador',
                                    datos=dict(base, porcentaje_descuento=valor), esperado=201)
            self.assertEqual(respuesta['porcentaje_descuento'], valor)
        for valor in (-1, 101):
            self.llamar('POST', '/api/promociones/', rol='Administrador',
                        datos=dict(base, porcentaje_descuento=valor), esperado=400)
        for inicio_invalido, fin_invalido in ((fin, inicio), (inicio, inicio)):
            self.llamar('POST', '/api/promociones/', rol='Administrador',
                        datos=dict(base, porcentaje_descuento=5,
                                   fecha_inicio=inicio_invalido, fecha_fin=fin_invalido), esperado=400)

        ahora = datetime.utcnow()
        db.session.add_all([
            Promocion(nombre='Promo 10', producto_id=self.pid, porcentaje_descuento=10,
                      fecha_inicio=ahora - timedelta(days=1), fecha_fin=ahora + timedelta(days=1), estado=True),
            Promocion(nombre='Promo 15', producto_id=self.pid, porcentaje_descuento=15,
                      fecha_inicio=ahora - timedelta(days=1), fecha_fin=ahora + timedelta(days=1), estado=True)
        ])
        db.session.commit()
        for promo in Promocion.query.filter(Promocion.nombre == 'Promo límite').all():
            promo.estado = False
        db.session.commit()
        vid = self.llamar('POST', '/api/ventas/', datos=dict(sesion_caja_id=self.sid,
            metodo_pago='Efectivo', importe_recibido=8.5,
            detalles=[dict(producto_id=self.pid, cantidad=2)]), esperado=201)['id']
        ticket = self.llamar('GET', f'/api/ventas/{vid}/ticket')
        self.assertEqual(ticket['total'], 8.5)
        self.assertEqual(ticket['detalles'][0]['descuento_porcentaje'], 15)

    def test_pago_debe_coincidir_exactamente_y_rechazo_no_deja_cambios(self):
        producto = db.session.get(Producto, self.pid)
        producto.precio_venta = 6
        db.session.commit()
        antes = self.conteos()
        datos = dict(sesion_caja_id=self.sid, metodo_pago='Efectivo', importe_recibido=11,
                     detalles=[dict(producto_id=self.pid, cantidad=2)])
        self.llamar('POST', '/api/ventas/', datos=datos, esperado=400)
        self.assertEqual(self.conteos(), antes)
        vid = self.llamar('POST', '/api/ventas/', datos=dict(datos, importe_recibido=12), esperado=201)['id']
        self.assertEqual(float(db.session.get(Venta, vid).total), 12)
        self.assertEqual(float(Pago.query.filter_by(venta_id=vid).one().importe), 12)

    def test_ticket_datos_historicos(self):
        p = db.session.get(Producto, self.pid)
        p.nombre, p.codigo, p.precio_venta = 'Nuevo nombre', 'NUEVO', 99
        db.session.commit()
        t = self.llamar('GET', self.ruta + '/ticket')
        self.assertEqual(t['detalles'][0]['nombre'], 'Producto prueba')
        self.assertEqual(t['detalles'][0]['codigo'], 'TKT-01')
        self.assertTrue(t['detalles'][0]['datos_catalogo_historicos'])
        self.assertEqual(t['total'], 10)
        d = db.session.get(Venta, self.vid).detalles[0]
        d.nombre_producto = d.codigo_producto = None
        db.session.commit()
        t = self.llamar('GET', self.ruta + '/ticket')
        self.assertFalse(t['detalles'][0]['datos_catalogo_historicos'])
        self.assertEqual(t['detalles'][0]['precio_unitario'], 5)

    def test_factura_rechazo_reintento_autorizacion(self):
        ruta = self.ruta + '/factura'
        antes = self.conteos()
        self.llamar('GET', ruta, esperado=404)
        f = self.llamar('POST', ruta, datos={'simulated_result': 'rechazada'})
        self.assertEqual(f['estado'], 'Rechazada')
        self.assertIsNone(f['numero_factura'])
        self.assertEqual(self.llamar('GET', ruta), f)
        a = self.llamar('POST', ruta, datos={'simulated_result': 'autorizada'})
        self.assertEqual(a['id'], f['id'])
        self.assertEqual(a['estado'], 'Autorizada')
        self.assertTrue(a['simulada'])
        self.assertTrue(a['numero_factura'].startswith('SIM-'))
        self.assertEqual(self.llamar('POST', ruta, datos={'simulated_result': 'autorizada'}), a)
        self.llamar('POST', ruta, datos={'simulated_result': 'rechazada'}, esperado=409)
        self.assertEqual(self.llamar('GET', ruta), a)
        self.assertEqual(Factura.query.count(), 1)
        self.assertEqual(self.conteos(), antes)

    def test_permisos_y_errores(self):
        for sufijo, metodo in [('ticket', 'GET'), ('factura', 'GET'), ('factura', 'POST')]:
            ruta = self.ruta + '/' + sufijo
            self.llamar(metodo, ruta, rol=None, esperado=401)
            self.llamar(metodo, ruta, rol='Bodeguero', esperado=403)
            datos = {'simulated_result': 'autorizada'} if metodo == 'POST' else None
            self.llamar(metodo, '/api/ventas/999999/' + sufijo, datos=datos, esperado=404)
        self.llamar('GET', self.ruta + '/ticket', rol='Administrador')
        self.llamar('POST', self.ruta + '/factura', datos={'simulated_result': 'invalida'}, esperado=400)
        self.app.config['FACTURACION_MODO'] = 'deshabilitada'
        self.llamar('POST', self.ruta + '/factura', datos={'simulated_result': 'autorizada'}, esperado=503)
        self.assertEqual(Factura.query.count(), 0)

    def test_swagger_comprobantes(self):
        spec = self.http.get('/swagger.json').get_json()['paths']
        for ruta, metodo in [('ticket', 'get'), ('factura', 'get'), ('factura', 'post')]:
            op = spec['/api/ventas/{venta_id}/' + ruta][metodo]
            self.assertIn({'Bearer': []}, op['security'])
            self.assertTrue({'200', '401', '403', '404', '503'}.issubset(op['responses']))
