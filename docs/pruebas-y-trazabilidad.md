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

> Las secciones anteriores corresponden al plan de pruebas. Los resultados obtenidos se presentan a continuacion.

## Resultados de las pruebas realizadas

**Fecha de ejecución:** 10 de diciembre de 2026.

**Entorno de desarrollo:** Python 3.12, Flask, PostgreSQL 17, Visual Studio Code y Swagger.

### Pruebas automatizadas

| Prueba | Resultado |
|---|---|
| test_caja | Aprobada |
| test_clientes_validacion | Aprobada |
| test_historial_y_reportes | Aprobada |
| test_swagger_y_categoria | Aprobada |

Se ejecutaron cuatro pruebas automatizadas en 0.750 segundos, obteniendo un resultado satisfactorio, sin errores ni fallos.

### Pruebas funcionales

| Operación | Código HTTP obtenido |
|---|---|
| Registro de cliente | 201 Created |
| Validación de cliente duplicado | 409 Conflict |
| Consulta de cliente inexistente | 404 Not Found |
| Registro de ventas | 201 Created |
| Validación de venta incorrecta | 400 Bad Request |
| Consulta del historial de compras | 200 OK |
| Registro de ingresos y egresos | 201 Created |
| Validación de egreso incorrecto | 400 Bad Request |
| Arqueo y cierre de caja | 200 OK |
| Reporte de inventario | 200 OK |
| Reporte de ventas | 200 OK |
| Reporte de cierre de caja | 200 OK |
| Reporte de clientes frecuentes | 200 OK |

### Verificación de la base de datos y documentación

- Conexión exitosa con PostgreSQL.
- Cuatro migraciones aplicadas correctamente.
- Versión actual de migración: `6ad01c2e8b41 (head)`.
- Documentación Swagger disponible.
- Total de rutas REST documentadas: 28.

Los resultados obtenidos permiten comprobar el funcionamiento de los escenarios evaluados en los módulos de Caja, Clientes y Reportes. Se mantienen pendientes las verificaciones de cobertura de otros requerimientos y los mecanismos de autenticación y autorización por roles.

## Declaración de uso de inteligencia artificial

Herramienta utilizada: ChatGPT (OpenAI).

Durante la construcción de la aplicación se utilizó inteligencia artificial como herramienta de apoyo para la implementación de funcionalidades, resolución de errores, comprensión del código y ejecución de pruebas.

### Consultas realizadas

A continuación, se presentan resúmenes de las consultas realizadas durante el desarrollo:

¿Como puedo implementar los módulos de clientes y reportes siguiendo la estructura del proyecto?
¿Como puedo realizar mis commits y subir los cambios al repositorio compartido de GitHub?
Ayudame a solucionar el error que aparece al ejecutar las pruebas automatizadas.
¿Como puedo configurar PostgreSQL y conectarlo con el proyecto Flask?
¿Como puedo comprobar que funcionan correctamente los servicios de caja, clientes y reportes mediante Swagger?

### Aportes de la herramienta

La herramienta proporcionó propuestas de código para los módulos de Clientes y Reportes, validaciones del módulo de Caja, pruebas automatizadas, instrucciones de configuración y documentación técnica.

### Revisión crítica y validación

Las propuestas fueron incorporadas y revisadas en el entorno de desarrollo local, considerando la arquitectura por capas definida para el proyecto.

Se identificó la necesidad de incorporar la categoría de productos para cumplir el requerimiento RF-22, por lo que se añadió una migración a la base de datos.

Posteriormente, se ejecutaron cuatro pruebas automatizadas, obteniendo resultados satisfactorios. También se verificó la integración con PostgreSQL y se realizaron pruebas funcionales mediante Swagger para comprobar el comportamiento de los servicios.

La inteligencia artificial fue utilizada como apoyo durante el desarrollo. La revisión, ejecución, integración y validación de los cambios se realizaron en el entorno de trabajo del estudiante.

## Plan de verificación de autorización (Issue #4)

La política usa los actores de la SRS (secciones 3.2.1–3.2.3 y RNF-03). Como decisión de implementación, el administrador tiene acceso de supervisión; el cajero puede consultar catálogo y promociones. La política se aplica por operación y no constituye control individual de propiedad de recursos.

| Escenario | Resultado esperado |
|---|---|
| Consultar reporte sin token | 401 |
| Consultar reporte o ajustar stock con token de cajero | 403 |
| Consultar productos con token de bodeguero | 200 |
| Registrar ingreso/egreso con token de cajero | 403 |
| Consultar historial de compras con token de cajero | 403 |
| Abrir caja usando el ID de otro usuario | 403, sin nueva sesión |
| Abrir caja sin usuario_id con token de cajero | 201, actor tomado del token |
| Consultar reporte con token de administrador | 200 |

Pruebas automatizadas añadidas: cobertura de rutas sin token, permisos por rol, identidad del actor, movimientos administrativos y documentación Swagger. Las pruebas anteriores se adaptan a tokens reales y a la separación de perfiles. Ejecutar el conjunto completo y registrar los resultados reales antes de cerrar el Issue. HTTPS, auditoría completa, concurrencia y verificación de los demás RNF siguen pendientes.


## Plan de verificación de etiquetas (RF-09, Issue #5)

`GET /api/inventario/productos/{producto_id}/etiqueta.pdf` devuelve un PDF descargable con nombre, precio de venta vigente del catálogo (sin promociones) y código registrado, en texto y Code 128. El bodeguero y el administrador pueden generarlo; la operación no altera el stock. Se rechazan productos inactivos o códigos no representables sin alterar su contenido (422).

| Escenario | Resultado esperado |
|---|---|
| Descargar etiqueta de producto activo como bodeguero o administrador | 200, application/pdf, Content-Disposition attachment |
| Solicitud sin token / como cajero | 401 / 403 |
| Producto inexistente / inactivo | 404 / 422 |
| Escanear etiqueta e identificar producto | Código registrado coincide con el catálogo; comprobar nombre y precio vigente |

Ejecutar las pruebas automatizadas y registrar resultados reales. La lectura física del código de barras debe comprobarse con un lector o aplicación de escaneo; el encabezado PDF y las pruebas HTTP no sustituyen esa verificación. El ancho de etiqueta se ajusta para preservar legibilidad de códigos largos; el tamaño de impresión no está fijado en la SRS.


## Plan de verificación de comprobantes (RF-13/RF-14, Issue #6)

- RF-13: consultar ticket ya generado al confirmar la venta, sin volver a vender. Conservar nombre/código al vender mediante migración `b93f04a6c217`; las ventas anteriores no tienen esos datos históricos y se señalan explícitamente. Precios y descuentos se toman de los detalles persistidos.
- RF-14: adaptador local configurable `FACTURACION_MODO=simulada`, sin llamadas al SRI. Guardar el estado y el identificador simulado asociados a la venta. Reintentar un rechazo sobre la misma factura; repetir autorización devuelve la misma factura; no se permite cambiar una autorización a rechazo. No se guarda historial separado de intentos ni se emite un documento fiscal.
- Acceso por rol: administrador/cajero; bodeguero 403, sin token 401. Sigue pendiente el control de propiedad individual de ventas.

| Escenario | Resultado esperado |
|---|---|
| Venta de USD 10, consultar ticket dos veces | 200, número único y estable, total 10, medio de pago; sin nuevo movimiento |
| Cambio de nombre/precio de producto tras venta nueva | Ticket conserva datos históricos |
| Solicitar rechazo y luego autorización | 200, misma factura, estados Rechazada y Autorizada |
| Repetir autorización | 200, mismo identificador; no duplica ventas, pagos ni stock |
| Venta inexistente / resultado inválido / revertir autorización | 404 / 400 / 409 |

Ejecutar las pruebas y registrar sus resultados reales. La verificación automatizada usa SQLite temporal; la migración y el bloqueo concurrente deben verificarse aparte en PostgreSQL. La consulta de ticket es JSON imprimible mediante un cliente futuro; no se implementa impresión física.
