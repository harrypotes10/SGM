# Pruebas funcionales y trazabilidad
Base revisada: ZIP SGM-main recibido (último commit visible en captura 97040bb; ZIP sin historial Git). Los cambios se proponen para revisión e integración.

| SRS | Implementación / prueba | Estado |
|---|---|---|
| RF-15 | POST caja/abrir: saldo 20, segunda apertura rechazada | Prueba preparada |
| RF-16 | POST ventas/: Efectivo, Tarjeta, Transferencia; importe calculado por servidor | Parcial: no recibe importe ofrecido |
| RF-17 | POST caja/cerrar: saldo esperado 31, contado 29, diferencia -2; venta posterior rechazada | Prueba preparada |
| RF-18 | POST caja/movimientos: ingreso 10, egreso 5, egreso 100 rechazado | Prueba preparada; autorización pendiente |
| RF-19 | POST clientes/ y GET cliente; identificación única; venta anónima | Prueba preparada |
| RF-20 | GET clientes/{id}/historial con rango UTC | Prueba preparada |
| RF-21 | GET reportes/inventario; alerta stock <= umbral | Prueba preparada |
| RF-22 | GET reportes/ventas; agrupa subtotales netos por producto/categoría actual | Prueba preparada |
| RF-23 | GET reportes/caja/{id}; solo cerradas | Prueba preparada |
| RF-24 | GET reportes/clientes-frecuentes; cuenta ventas confirmadas, excluye anónimas | Prueba preparada |

Verificación realizada al preparar el aporte: compilación de sintaxis Python; ejecución de pruebas bloqueada por dependencias Flask/Werkzeug no disponibles en el entorno. Registrar salida real de unittest y capturas Swagger en equipo local. No reutilizar resultados del proyecto FastAPI anterior como evidencia de Flask.

## Prueba manual en PostgreSQL de desarrollo
Tras migrar, si no existen usuarios/productos de prueba, ejecutar `python -m scripts.datos_demo` desde la raíz con el Python del entorno virtual. Anotar IDs reales. Usar una base nueva de desarrollo para evitar interferir con sesiones previas. Las rutas de abajo comienzan por `/api/`. Reemplazar U, P, S, C por números reales.

1. `POST caja/abrir` con `{"usuario_id": U, "saldo_inicial": 20}` → 201. Repetir → 400. Guardar ID S.
2. `POST clientes/` con `{"nombre":"Cliente Demo","identificacion":"DEMO-C001"}` → 201; guardar C. Repetir → 409. GET clientes/C → 200.
3. `POST ventas/` con `{"sesion_caja_id": S,"usuario_id": U,"cliente_id": C,"metodo_pago":"Efectivo","detalles":[{"producto_id": P,"cantidad":2}]}` → 201, total 6 si precio 3 sin promoción. Una segunda venta con tarjeta y cantidad 1 → 3; una tercera sin cliente con transferencia y cantidad 1 → 3. No repetir ventas válidas.
4. `POST caja/movimientos` con `{"sesion_caja_id": S,"usuario_id": U,"tipo":"Ingreso","concepto":"Cambio","importe":10}` → 201. Repetir con Egreso, importe 5 y concepto Gasto → 201. Egreso 100 → 400.
5. `POST caja/cerrar` con `{"sesion_caja_id": S,"usuario_id": U,"saldo_contado":29}` → 200; esperado 20+6+10-5=31; diferencia -2. Intentar vender con sesión cerrada → 400.
6. `GET reportes/inventario` → stock 6 si comenzó en 10. `GET reportes/ventas` con inicio/fin del día UTC → 4 unidades, 12 USD si solo se hicieron esas ventas. `GET reportes/caja/S` → efectivo 6, ingresos 10, egresos 5, diferencia -2. `GET clientes/C/historial` y `GET reportes/clientes-frecuentes` con las fechas → 2 compras del cliente por 9 USD, sin venta anónima. Ajustar cifras si existen otros datos/promociones.

## Declaración de uso de IA (borrador para revisión del estudiante)
Herramienta: ChatGPT (OpenAI). Consulta real: «CHAT GPT se que hemos avanzado nosotros pero mi compañero estaba realizando la actividad y en la primera captura que te paso me indica que falta eso, adicionalmente me dice que en el github tiene que salir que tambien eh realizado, te adjunto tambien el zip para que revises el codigo y realizar lo indicado de mi compañero, ayudame a tambien indicarme como subir mis Commits ya que no se utilizar mucho github».
Respuesta: propuestas de código incluidas en cliente_repository.py, cliente_service.py, cliente_controller.py, reporte_repository.py, reporte_service.py, reporte_controller.py, migración de categoría, validación de caja y pruebas. Para el anexo seleccionar y transcribir un fragmento exacto del código (por ejemplo ClienteService.crear), y guardar la interacción.
Revisión crítica sugerida (completar tras revisión real): Se separaron las consultas en repositorios, validaciones en servicios y respuestas HTTP en controladores. Se identificó que el modelo Producto carecía de categoría y se agregó una migración. Se incorporaron controles de identificación duplicada, fechas inválidas y efectivo insuficiente. La compilación pasó, pero deben ejecutarse las pruebas locales y contrastarse resultados. La seguridad por roles continúa pendiente; no se debe presentar el sistema como listo para producción.
