"""Ejecutar SOLO en base de desarrollo: python -m scripts.datos_demo.
Añade un usuario y un producto ficticios si no existen; no modifica registros previos.
"""
from app import create_app, db
from app.models.usuario import Usuario
from app.models.producto import Producto
from werkzeug.security import generate_password_hash
from secrets import token_urlsafe

app = create_app()
with app.app_context():
    usuario = Usuario.query.filter_by(correo='caja-demo@example.invalid').first()
    if usuario is None:
        usuario = Usuario(nombre='Cajero Demo', correo='caja-demo@example.invalid',
                          password_hash=generate_password_hash(token_urlsafe(24)), rol='Cajero', estado=True)
        db.session.add(usuario)
    producto = Producto.query.filter_by(codigo='DEMO-ARROZ-01').first()
    if producto is None:
        producto = Producto(codigo='DEMO-ARROZ-01', nombre='Arroz demo', categoria='Alimentos',
                            precio_compra=2, precio_venta=3, stock_actual=10, stock_minimo=5, estado=True)
        db.session.add(producto)
    db.session.commit()
    print(f'usuario_id={usuario.id}, producto_id={producto.id}, stock={producto.stock_actual}')
