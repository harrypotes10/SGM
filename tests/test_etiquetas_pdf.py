"""Pruebas RF-09 sobre SQLite temporal y tokens reales."""
import unittest
from unittest.mock import patch
from app import create_app, db
from app.models.producto import Producto
from app.services.usuario_service import UsuarioService
from app.services.etiqueta_service import generar_etiqueta_pdf
from config import Config


class EtiquetasPruebas(unittest.TestCase):
    def setUp(self):
        with patch.object(Config, 'SQLALCHEMY_DATABASE_URI', 'sqlite:///:memory:'):
            self.app = create_app()
        self.app.config.update(TESTING=True, SECRET_KEY='clave-exclusiva-de-pruebas-no-usar-externamente')
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self.http = self.app.test_client()
        self.headers = {}
        for rol in ('Administrador', 'Cajero', 'Bodeguero'):
            correo = rol.lower() + '@example.invalid'
            UsuarioService.crear(dict(nombre=rol, correo=correo, password='solo-prueba-no-real', rol=rol))
            r = self.http.post('/api/auth/login', json=dict(correo=correo, password='solo-prueba-no-real'))
            self.assertEqual(r.status_code, 200)
            self.headers[rol] = {'Authorization': 'Bearer ' + r.get_json()['access_token']}
        p = Producto(codigo='ETIQ-001', nombre='Arroz prueba', categoria='Alimentos',
                     precio_compra=2, precio_venta=3.25, stock_actual=8, stock_minimo=3, estado=True)
        db.session.add(p)
        db.session.commit()
        self.pid = p.id
        self.ruta = f'/api/inventario/productos/{self.pid}/etiqueta.pdf'

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_pdf_descargable_y_sin_cambio_stock(self):
        for rol in ('Administrador', 'Bodeguero'):
            with self.subTest(rol=rol):
                with patch('app.services.etiqueta_service.generar_etiqueta_pdf', wraps=generar_etiqueta_pdf) as generar:
                    r = self.http.get(self.ruta, headers=self.headers[rol])
                    self.assertEqual(r.status_code, 200)
                    self.assertEqual(r.mimetype, 'application/pdf')
                    self.assertIn(f'etiqueta-producto-{self.pid}.pdf', r.headers['Content-Disposition'])
                    self.assertIn('attachment', r.headers['Content-Disposition'])
                    self.assertTrue(r.data.startswith(b'%PDF-'))
                    self.assertIn(b'%%EOF', r.data[-100:])
                    nombre, precio, codigo = generar.call_args.args
                    self.assertEqual((nombre, str(precio), codigo), ('Arroz prueba', '3.25', 'ETIQ-001'))
                    r.close()
        self.assertEqual(db.session.get(Producto, self.pid).stock_actual, 8)

    def test_permisos_etiqueta(self):
        self.assertEqual(self.http.get(self.ruta).status_code, 401)
        self.assertEqual(self.http.get(self.ruta, headers=self.headers['Cajero']).status_code, 403)

    def test_producto_inexistente_inactivo_y_codigo_invalido(self):
        h = self.headers['Bodeguero']
        self.assertEqual(self.http.get('/api/inventario/productos/999999/etiqueta.pdf', headers=h).status_code, 404)
        p = db.session.get(Producto, self.pid)
        p.estado = False
        db.session.commit()
        self.assertEqual(self.http.get(self.ruta, headers=h).status_code, 422)
        p.estado = True
        p.codigo = 'COD-ñ'
        db.session.commit()
        self.assertEqual(self.http.get(self.ruta, headers=h).status_code, 422)

    def test_swagger_etiqueta(self):
        spec = self.http.get('/swagger.json').get_json()
        op = spec['paths']['/api/inventario/productos/{producto_id}/etiqueta.pdf']['get']
        self.assertIn('application/pdf', op['produces'])
        self.assertEqual(op['responses']['200']['schema']['type'], 'file')
        self.assertIn({'Bearer': []}, op['security'])
        self.assertTrue({'401', '403', '404', '422', '503'}.issubset(op['responses']))
