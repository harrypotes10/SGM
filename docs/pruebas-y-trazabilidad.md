# Pruebas funcionales y trazabilidad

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