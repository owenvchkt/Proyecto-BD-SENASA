# SENASA — Sistema Integral de Gestión Operativa y Vigilancia Fitosanitaria

Proyecto final del curso de **Base de Datos — III semestre, Ciencia de la Computación**, Universidad Católica San Pablo (UCSP), 2026-02. Grupo 9.

## Descripción

Sistema académico de gestión de recursos y operaciones inspirado en los requerimientos del Servicio Nacional de Sanidad Agraria (SENASA). Implementa una base de datos relacional y una API REST para administrar personal, vehículos, equipos, solicitudes, rutas, trampas de vigilancia fitosanitaria y registros oficiales de muestras e inspecciones.

El proyecto utiliza SQL puro, sin ORM, e incorpora restricciones de integridad, transacciones ACID, control de concurrencia, reportes CSV y un módulo híbrido documental mediante JSONB. Los datos de carga inicial son demostrativos; las fichas añadidas para completar la flota son sintéticas.

## Integrantes y organización del equipo

| Integrante | Responsabilidad principal |
|---|---|
| **Owen Kurt Vilcarani Checca** | Logística, rutas, vehículos, trampas, solicitudes, módulo JSONB, Docker, integración y validación final del sistema. |
| **Gabriel Guillermo Vargas Toledo** | Registro Oficial de Muestras (ROM) y reportes analíticos asociados; reubicación inicial de los archivos de pruebas dentro de la estructura principal del proyecto. |
| **Eduardo Fabián Tapia Rodríguez** | Gestión jerárquica de personal y consultas relacionadas; reubicación inicial de los archivos de pruebas dentro de la estructura principal del proyecto. |

**Observación sobre la conformación del grupo:** Yoshiro Daniel Jaime Quispe Jihuallanca formó parte del equipo en la etapa inicial de modelado, pero comunicó su retiro por falta de disponibilidad de tiempo. Las responsabilidades originalmente asignadas a él, correspondientes a las tablas `solicitud`, `solicitud_equipo`, `solicitud_vehiculo` y su módulo backend, fueron asumidas por Owen Kurt Vilcarani Checca. La entrega final corresponde a los tres integrantes de la tabla anterior. El historial de Git conserva las contribuciones registradas durante el desarrollo.

## Tecnologías

- PostgreSQL 16 (`postgres:16`), con SQL relacional y JSONB.
- Python 3.11, FastAPI, Uvicorn y Pydantic.
- psycopg 3: consultas SQL parametrizadas, sin ORM.
- Docker y Docker Compose: despliegue de la API y la base de datos.
- Swagger UI: documentación interactiva y pruebas HTTP.
- DBeaver: administración, consultas y visualización del modelo relacional.
- Git y GitHub: control de versiones y colaboración.

## Arquitectura

```mermaid
flowchart LR
    C[Cliente / Swagger UI] -->|HTTP JSON o CSV| A[FastAPI :8000]
    A -->|psycopg / SQL parametrizado| P[(PostgreSQL 16 :5432)]
    P --- R[15 tablas relacionales e híbridas]
    P --- J[JSONB e índice GIN]
    P --- V[Volumen persistente]
    D[DBeaver] --> P
```

Docker Compose utiliza los servicios `backend` y `postgres`. La API se comunica con PostgreSQL mediante la red interna de Compose; los puertos publicados permiten realizar pruebas locales.

## Estructura del repositorio

```text
Proyecto-BD-SENASA/
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   │   ├── personal.py
│   │   │   ├── solicitudes.py
│   │   │   ├── equipos.py
│   │   │   ├── muestras.py
│   │   │   ├── trampas.py
│   │   │   ├── reportes.py
│   │   │   └── inspecciones_jsonb.py
│   │   ├── database.py
│   │   └── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── scripts_sql/
│   ├── 01_ddl_estructura.sql
│   ├── 02_constrains_y_indices.sql
│   ├── 03_dml_poblado_datos.sql
│   ├── 04_integridad_operativa.sql
│   └── 05_fk_placas_personal.sql
├── pruebas/
│   ├── 04_pruebas_fallo_CHECK.sql
│   ├── 05_pruebas_fallo_UNIQUE.sql
│   └── pruebas_json/
├── docker-compose.yml
├── .gitignore
└── README.md
```

Se muestran los archivos principales de inicialización y los scripts SQL y JSON de pruebas. Los scripts de `scripts_sql/` corresponden al despliegue; los de `pruebas/` se ejecutan por separado para comprobar restricciones.

### Scripts de inicialización SQL

| Script | Propósito |
|---|---|
| `01_ddl_estructura.sql` | Define las 15 tablas y sus atributos. |
| `02_constrains_y_indices.sql` | Define restricciones de integridad e índices. |
| `03_dml_poblado_datos.sql` | Carga los datos iniciales de demostración. |
| `04_integridad_operativa.sql` | Complementa la integridad operativa del esquema. |
| `05_fk_placas_personal.sql` | Añade las claves foráneas de placas de técnicos y auxiliares hacia la flota. |

## Instalación y ejecución

### Requisitos

- Git.
- Docker Desktop o Docker Engine con Docker Compose v2.
- Puertos locales 8000 y 5432 disponibles (o configurar puertos alternativos en Compose).

### 1. Obtener el proyecto

Clonar este repositorio mediante el botón **Code** de GitHub, o abrir una copia local del repositorio. Desde la terminal, situarse en la raíz `Proyecto-BD-SENASA`, donde se encuentra `docker-compose.yml`.

### 2. Iniciar los servicios

```bash
docker compose up -d --build
```

En una instalación limpia, PostgreSQL ejecuta automáticamente los scripts de inicialización montados desde `scripts_sql/`, creando las tablas, restricciones, índices y datos iniciales.

### 3. Comprobar el despliegue

```bash
docker compose ps
docker compose logs --tail=100 backend
docker compose exec postgres psql -U postgres -d appdb -c "\dt"
```

Se espera que PostgreSQL aparezca como `healthy`, el backend se encuentre activo y la consulta liste 15 tablas.

### 4. Acceder a la API

| Recurso | Dirección local |
|---|---|
| Swagger UI | http://localhost:8000/docs |
| OpenAPI | http://localhost:8000/openapi.json |
| Health check | http://localhost:8000/ |
| Readiness check (conexión a PostgreSQL) | http://localhost:8000/ready |

El endpoint `/ready` debe devolver HTTP 200 y un estado `ok`, junto con la versión de PostgreSQL. Para probar un endpoint en Swagger, abrir la operación, seleccionar **Try it out**, completar los parámetros o el JSON requerido y pulsar **Execute**.

### 5. Conexión desde DBeaver

| Parámetro | Valor de desarrollo |
|---|---|
| Motor | PostgreSQL |
| Host | localhost |
| Puerto | 5432 |
| Base de datos | appdb |
| Usuario | postgres |
| Contraseña | postgres (configuración local de demostración) |
| Esquema | public |

Estos valores corresponden al entorno académico local; no deben utilizarse como credenciales de producción. Si se modifica la configuración de Compose, utilizar los valores correspondientes.

### Detener o actualizar el proyecto

```bash
docker compose down
```

Este comando conserva el volumen de datos. Para reconstruir el backend, ejecutar nuevamente `docker compose up -d --build`.

**Importante:** PostgreSQL solo ejecuta automáticamente los scripts de inicialización cuando su directorio de datos está vacío. Si ya existe un volumen de una versión anterior, respaldar la base de datos y aplicar las migraciones correspondientes. Para las nuevas claves foráneas de placa, comprobar y resolver primero las referencias huérfanas y aplicar `scripts_sql/05_fk_placas_personal.sql` una sola vez sobre la versión anterior compatible. No ejecutar nuevamente todo el poblado sobre una base existente.

Para reiniciar exclusivamente una base de demostración cuyos datos pueden descartarse, `docker compose down -v` elimina el volumen de datos; después se puede reconstruir con `docker compose up -d --build`. **No utilizar `-v` si se necesita conservar la información almacenada.**

## Modelo relacional

El esquema contiene 15 tablas:

| Área | Tablas |
|---|---|
| Personal | `trabajador`, `analista`, `tecnico_cin`, `tecnico_vigilancia`, `auxiliar` |
| Operaciones y logística | `ruta`, `vehiculo`, `trabajo_diario` |
| Vigilancia y laboratorio | `trampas`, `registro_oficial_trampas`, `registro_oficial_muestras` |
| Solicitudes | `solicitud`, `solicitud_equipo`, `solicitud_vehiculo` |
| Módulo híbrido | `inspecciones_jsonb` |

La estructura conserva la jerarquía de trabajadores y sus especializaciones, las relaciones de supervisión, las asignaciones de vehículos, la asociación de trampas con rutas y técnicos, y el registro de solicitudes de recursos. El registro oficial de trampas referencia a la trampa física mediante `cd_trampa_base`; el trabajo diario dispone de identificador propio y fecha para permitir múltiples registros por auxiliar.

## Endpoints de la API

| Método | Ruta | Función |
|---|---|---|
| GET | `/personal/` | Listar personal, con filtro opcional de zona. |
| POST | `/personal/` | Crear trabajador y su especialización. |
| PATCH | `/personal/{codigo}` | Actualizar personal. |
| DELETE | `/personal/{codigo}` | Eliminar personal. |
| GET | `/solicitudes/` | Listar solicitudes. |
| POST | `/solicitudes/` | Crear una solicitud transaccional de recursos. |
| DELETE | `/solicitudes/{id_solicitud}` | Anular solicitud y liberar recursos. |
| GET | `/equipos/` | Listar equipos. |
| POST | `/equipos/` | Registrar equipo. |
| GET | `/equipos/vehiculos` | Listar vehículos de flota. |
| POST | `/equipos/vehiculos` | Registrar vehículo de flota. |
| GET | `/muestras/` | Listar muestras. |
| POST | `/muestras/` | Registrar muestra y actualizar contador de ruta. |
| DELETE | `/muestras/{id_registro}` | Eliminar muestra y actualizar contador. |
| GET | `/trampas/` | Listar trampas. |
| POST | `/trampas/` | Crear trampa. |
| POST | `/trampas/inspeccion-rot` | Registrar inspección y actualizar estado y kilometraje. |
| GET | `/reportes/productividad-inspectores` | Reporte de productividad en JSON o CSV. |
| GET | `/reportes/muestras-por-ruta/csv` | Exportar reporte de muestras a CSV. |
| POST | `/inspecciones-jsonb/` | Registrar documento de inspección. |
| GET | `/inspecciones-jsonb/` | Buscar inspecciones mediante filtros JSONB. |
| GET | `/inspecciones-jsonb/alertas-capturas` | Consultar alertas de capturas. |
| GET | `/` | Health check. |
| GET | `/ready` | Verificar disponibilidad de la base de datos. |

## Funcionalidades y criterios de evaluación

### Integridad de datos

Se utilizan claves primarias y foráneas, `NOT NULL`, `CHECK`, `UNIQUE`, `ON DELETE CASCADE` y `ON DELETE SET NULL`. Las placas del técnico CIN, técnico de vigilancia y auxiliar referencian a `vehiculo(placa)`; la placa del auxiliar puede ser nula. Los scripts de pruebas negativas permiten verificar el rechazo de valores fuera del dominio y de placas duplicadas.

### CRUD complejo y transacciones ACID

Las operaciones de personal, solicitudes, muestras e inspecciones ejecutan SQL parametrizado directamente. Las solicitudes se confirman de forma atómica o se revierten ante un fallo; el control de concurrencia evita la asignación simultánea del mismo recurso. En ROT, la operación registra la inspección, modifica el estado de la trampa y actualiza el kilometraje del vehículo mediante un trigger, dentro de una transacción. El registro y eliminación de muestras mantienen el total de unidades recolectadas por ruta.

### Reportes y exportación

Las consultas analíticas emplean JOIN, funciones de agregación, GROUP BY y HAVING. El reporte de productividad agrega las inspecciones y las trampas asignadas sin multiplicar los conteos ni kilometrajes.

Ejemplos de acceso:

- `http://localhost:8000/reportes/productividad-inspectores?min_inspecciones=1&formato=json`
- `http://localhost:8000/reportes/productividad-inspectores?min_inspecciones=1&formato=csv`
- `http://localhost:8000/reportes/muestras-por-ruta/csv?min_muestras=1`

Si Excel abre el CSV en una sola columna, importarlo mediante **Datos → Desde texto/CSV** y seleccionar la coma como delimitador. Configurar los identificadores de ruta como texto para preservar ceros iniciales.

### Módulo híbrido JSONB

La tabla `inspecciones_jsonb` mantiene referencias relacionales a la ruta y al técnico de vigilancia, y almacena documentos de inspección con objetos anidados y metadatos variables. Las trampas Jackson (JT) y McPhail (ML) pueden requerir atributos diferentes, como renovación del cebo, tipo de atrayente, cantidad de proteína y capturas. JSONB permite representar estos datos sin añadir columnas para cada variante.

Se emplean operadores de PostgreSQL como `@>`, `->`, `->>` y `jsonb_array_elements()` para buscar documentos y analizar capturas. Las entradas inválidas se rechazan mediante validaciones del módulo.

Ejemplos:

- `http://localhost:8000/inspecciones-jsonb/?provincia=Arequipa`
- `http://localhost:8000/inspecciones-jsonb/alertas-capturas?min_capturas=1`

### Optimización mediante índices

El índice GIN `idx_inspecciones_jsonb_datos` acelera búsquedas de contención sobre la columna `datos`. Consulta utilizada para la comparación:

```sql
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT id
FROM inspecciones_jsonb
WHERE datos @> '{"ruta":{"provincia":"Arequipa"}}';
```

En una prueba aislada con 30 003 documentos y dos coincidencias se registraron los siguientes resultados:

| Configuración | Plan observado | Tiempo de ejecución |
|---|---|---:|
| Sin índice GIN | Seq Scan | 25,262 ms |
| Con índice GIN | Bitmap Index Scan | 0,179 ms |

Los tiempos corresponden a una sola corrida con datos sintéticos y un filtro selectivo, no a una garantía universal de rendimiento. Conservar los planes completos de la auditoría como evidencia del antes y después; la comparación no requiere eliminar índices de la base de datos operativa.

## Pruebas del sistema

Desde CMD de Windows, en la raíz del repositorio:

```cmd
docker compose exec -T postgres psql -U postgres -d appdb < pruebas\04_pruebas_fallo_CHECK.sql
docker compose exec -T postgres psql -U postgres -d appdb < pruebas\05_pruebas_fallo_UNIQUE.sql
```

En una base de demostración limpia, se esperan ocho rechazos CHECK y tres rechazos UNIQUE. En estos scripts, los errores de restricción son el resultado esperado.

Para comprobar las claves foráneas hacia vehículos desde DBeaver:

```sql
SELECT conrelid::regclass AS tabla,
       convalidated AS validada,
       pg_get_constraintdef(oid) AS restriccion
FROM pg_constraint
WHERE contype = 'f'
  AND confrelid = 'public.vehiculo'::regclass;
```

Se esperan cuatro referencias: `registro_oficial_trampas`, `tecnico_cin`, `tecnico_vigilancia` y `auxiliar`.

### Resultados de validación

- Despliegue local en Docker: PostgreSQL 16.15, 15 tablas, `/ready` y `/personal/` con HTTP 200 y las nuevas FK de placa comprobadas en DBeaver.
- Pruebas realizadas durante la auditoría en una instancia independiente de PostgreSQL 16.15 y FastAPI: 24 operaciones de OpenAPI cubiertas, CRUD, transacciones, concurrencia, rollback, reportes y JSONB; ejecución sin aserciones fallidas.
- Reportes contrastados con SQL: 3 inspecciones y 7 km para el técnico 100001; 2 inspecciones y 45 km para el técnico 100005; exportación de 30 muestras con la carga de referencia.
- Contador de muestras: incremento de 8 a 13 al registrar cinco unidades y retorno a 8 al eliminar el registro de prueba.
- Concurrencia: dos peticiones por el mismo recurso; una aceptada (201) y otra rechazada (409).

La batería completa de pruebas HTTP y concurrencia se ejecutó fuera de Docker en un entorno aislado. El despliegue final en Docker se comprobó posteriormente con pruebas de arranque, lectura y relaciones; no se afirma que toda la batería se haya repetido dentro de los contenedores.

## Alcance académico

El sistema es un prototipo universitario para demostrar diseño relacional, integridad, consultas SQL, optimización y gestión transaccional. No constituye una plataforma oficial de SENASA ni un sistema listo para producción.
