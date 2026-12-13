# Guía DataDespensa · MongoDB

## 1. Para qué sirve esta guía

Esta guía documenta cómo se ha construido la aplicación de consola **DataDespensa · MongoDB** y, sobre todo, **por qué** el modelo de datos es así.

El punto de partida no es un esquema inventado: se ha utilizado el archivo `../DataDespensa/init.sql`, un esquema relacional para MySQL del mismo negocio. A partir de sus 14 tablas se ha diseñado un modelo documental para MongoDB, conservando la lógica del negocio y los identificadores originales.

La aplicación resuelve los 20 puntos del enunciado y muestra siempre los documentos creados, actualizados, obtenidos o eliminados.

### Distribución del proyecto

```text
DataDespensa_Mongo/
├── guia/
│   └── GUIA_DATADESPENSA_MONGODB.md   ← este documento
├── solucion/
│   ├── app.py                         ← menú de consola
│   ├── db.py                          ← conexión y configuración
│   ├── operaciones.py                 ← las 20 operaciones
│   ├── seed.py                        ← datos de ejemplo
│   ├── ui.py                          ← entrada/salida sin librerías
│   ├── requirements.txt               ← solo pymongo
│   ├── .env.example
│   └── .gitignore
└── .env                               ← credenciales locales, NO se sube a Git
```

### Regla sobre las librerías

Se usa **solo PyMongo**, el driver oficial de MongoDB. No se usan Flask, Django, pandas, `rich`, `tabulate` ni `python-dotenv`. La lectura del `.env` y el formateo de las salidas se hacen con la librería estándar de Python.

---

## 2. Esquema de origen: MySQL

El archivo `../DataDespensa/init.sql` define 14 tablas. Estas son sus relaciones principales:

```text
zonas ──< donantes ──< donaciones ──< detalle_donacion ──< lotes
  │                         │                                  │
  ├──< familias ──< entregas ──< paradas_ruta >── rutas >── voluntarios
  │                    │
  │                    └──< detalle_entrega >── lotes
  │
  └──< alertas >── lotes / rutas / entregas / voluntarios
```

| Tabla | Papel en el negocio |
|---|---|
| `zonas` | Barrios o distritos donde se reparte |
| `categorias_producto` | Categorías, con posibilidad de jerarquía |
| `donantes` | Supermercados, comercios, particulares e institutos |
| `productos` | Catálogo de productos y alérgenos |
| `familias` | Familias beneficiarias, con prioridad y alergias |
| `voluntarios` | Personas que preparan y reparten |
| `donaciones` | Cabecera de una donación |
| `detalle_donacion` | Productos y cantidades de cada donación |
| `lotes` | Lotes físicos con caducidad, temperatura y estado |
| `rutas` | Rutas de reparto |
| `entregas` | Entregas a familias |
| `paradas_ruta` | Paradas ordenadas de una ruta |
| `detalle_entrega` | Lotes y cantidades de cada entrega |
| `alertas` | Avisos de caducidad, stock, retrasos o incidencias |

---

## 3. Del modelo relacional al documental

No se copian las 14 tablas tal cual. Se aplican tres decisiones:

### 3.1. Documentos principales y detalles embebidos

| Tabla relacional | Decisión en MongoDB | Motivo |
|---|---|---|
| `detalle_donacion` | Array `detalles` dentro de `donaciones` | Se consulta junto con la donación y no tiene vida propia |
| `paradas_ruta` | Array `paradas` dentro de `rutas` | La ruta se lee completa para preparar el reparto |
| `detalle_entrega` | Array `detalles` dentro de `entregas` | La entrega se lee completa |
| `zonas` | Colección `zonas` + campo desnormalizado `zona` | Se conserva la zona como entidad y se evita un `$lookup` en cada consulta |
| `categorias_producto` | Colección propia + `categoria` desnormalizada en productos | Igual que las zonas |
| `lotes` | Colección `lotes` con datos de producto, donante y zona | Es la colección central de la aplicación |
| `alertas` | Colección `alertas` | Tiene referencias a lote, ruta, entrega y voluntario |

### 3.2. Campos desnormalizados

En `lotes` se guardan también `producto`, `categoria`, `donante` y `zona`. En `entregas` se guardan `familia_codigo` y `zona`. En `rutas` se guardan `voluntario` y los datos de cada parada.

Esto no elimina los identificadores originales (`id_producto`, `id_donante`, `id_zona`): se conservan para poder relacionar documentos y para que el modelo siga siendo trazable respecto al esquema MySQL. La desnormalización solo evita consultas adicionales en las operaciones de lectura.

### 3.3. Arrays, nulos y atributos ausentes

MongoDB permite que un campo sea un array o que no exista. Se aprovecha para los puntos 7, 8 y 19:

- `productos.alergenos`: array de textos.
- `familias.alergias` y `familias.dietas`: arrays; algunas familias tienen `null`.
- `voluntarios.habilidades`: array.
- `lotes.temperatura`: **siempre existe**, pero en algunos lotes vale `null`.
- `lotes.ubicacion`: en algunos lotes **no existe**; en otros existe con valor `null`. Así se distingue “nulo” de “atributo ausente”.

### 3.4. Integridad referencial

MySQL impone claves foráneas. MongoDB no lo hace por defecto. La aplicación mantiene la coherencia en las altas y actualizaciones, pero los borrados son operaciones directas. Esta es una diferencia importante que conviene explicar en clase: en MongoDB la integridad referencial es responsabilidad de la aplicación o se refuerza con validadores y transacciones.

---

## 4. Colecciones finales

| Colección | Documentos de ejemplo | Campos principales |
|---|---:|---|
| `zonas` | 4 | `id_zona`, `nombre`, `distrito`, `codigo_postal`, `latitud`, `longitud`, `poblacion_estimada`, `activa` |
| `categorias_producto` | 7 | `id_categoria`, `nombre`, `id_categoria_padre`, `descripcion`, `activa` |
| `donantes` | 5 | `id_donante`, `tipo_donante`, `nombre`, `cif_nif`, contacto, `id_zona`, `zona`, `acuerdo`, `activo`, `fecha_alta` |
| `productos` | 9 | `id_producto`, `id_categoria`, `categoria`, `nombre`, `unidad_medida`, `vida_util_dias`, `perecedero`, `alergenos[]` |
| `familias` | 6 | `id_familia`, `codigo_anonimo`, `nombre_tutor`, `num_adultos`, `num_menores`, `id_zona`, `zona`, `prioridad`, `alergias[]`, `dietas[]` |
| `voluntarios` | 4 | `id_voluntario`, `nombre`, contacto, `id_zona`, `zona`, `disponibilidad`, `habilidades[]`, `tiene_vehiculo` |
| `donaciones` | 5 | `id_donacion`, `id_donante`, `donante`, `fecha`, `canal`, `id_zona`, `zona`, `valor_estimado`, `estado`, `detalles[]` |
| `lotes` | 21 | `id_lote`, `id_detalle_donacion`, `codigo_lote`, producto, donante, zona, cantidades, fechas, `temperatura`, `estado`, `ubicacion` |
| `rutas` | 3 | `id_ruta`, `fecha`, `id_voluntario`, `voluntario`, `vehiculo`, km, horas, `estado`, `paradas[]` |
| `entregas` | 5 | `id_entrega`, `id_familia`, `familia_codigo`, `id_zona`, `zona`, `fecha_entrega`, `estado`, `id_ruta`, `detalles[]` |
| `alertas` | 5 | `id_alerta`, `tipo`, referencias, `fecha`, `nivel`, `estado`, `descripcion`, `fecha_resolucion` |

### Ejemplo de documento `lotes`

```json
{
  "id_lote": 3,
  "id_detalle_donacion": 1,
  "id_donacion": 1,
  "codigo_lote": "LOTE-2026-1021-03",
  "id_donante": 1,
  "donante": "Supermercado Centro",
  "id_producto": 1,
  "producto": "Leche entera",
  "categoria": "Lácteos",
  "unidad_medida": "L",
  "id_zona": 1,
  "zona": "Centro",
  "cantidad_inicial": 30.0,
  "cantidad_disponible": 30.0,
  "fecha_entrada": "2026-10-21T00:00:00",
  "fecha_caducidad": "2026-11-29T00:00:00",
  "temperatura": 4.0,
  "estado": "disponible",
  "ubicacion": "Cámara 1"
}
```

### Ejemplo de documento `familias`

```json
{
  "id_familia": 1,
  "codigo_anonimo": "FAM-0001",
  "nombre_tutor": "Lucía M.",
  "num_adultos": 2,
  "num_menores": 2,
  "id_zona": 1,
  "zona": "Centro",
  "prioridad": "alta",
  "alergias": ["lácteos", "frutos secos"],
  "dietas": ["sin lactosa"],
  "activa": true
}
```

---

## 5. Casos límite preparados en el seed

El archivo `seed.py` no genera datos aleatorios: construye a propósito los casos que exige el enunciado.

| Caso | Dónde se ve | Cantidad inicial |
|---|---|---:|
| Atributo con valor `null` | `lotes.temperatura` | 5 lotes |
| Atributo ausente | `lotes.ubicacion` | 4 lotes |
| Atributo presente con `null` | `lotes.ubicacion: null` | 2 lotes |
| Más de 10 registros | colección `lotes` | 21 lotes |
| Números para `$gt` | `cantidad_disponible` | valores de 0 a 40 |
| Arrays | `familias.alergias`, `productos.alergenos` | varios documentos |
| Caducados para actualizar | lotes con fecha pasada y estado disponible/reservado | 2 lotes |
| Caducados para borrar | lotes con estado `caducado` | 2 lotes |
| Dos campos numéricos para `$expr` | `cantidad_disponible` y `cantidad_inicial` | 7 lotes parciales |

Las fechas se calculan respecto al día en que se ejecuta `seed.py`, así que la demo sigue teniendo sentido aunque pasen las semanas.

---

## 6. Correspondencia con los 20 puntos del enunciado

| # | Requisito | Colección | Operación | Filtro o consulta |
|---|---|---|---|---|
| 1 | Insertar un registro | `donantes` | `insert_one` | Documento completo del donante |
| 2 | Insertar varios registros | `lotes` | `insert_many` | 3 lotes de un producto |
| 3 | Actualizar un registro | `lotes` | `update_one` | `{"codigo_lote": ...}` + `$set estado` |
| 4 | Actualizar varios registros | `lotes` | `update_many` | caducados y no entregados → `estado: "caducado"` |
| 5 | Filtrar por un atributo | `lotes` | `find` | `{"zona": "Centro"}` |
| 6 | Filtrar por varios atributos | `lotes` | `find` | `{"zona": ..., "estado": ...}` |
| 7 | Valores no nulos | `lotes` | `find` | `{"temperatura": {"$ne": null}}` |
| 8 | Atributo ausente | `lotes` | `find` | `{"ubicacion": {"$exists": false}}` |
| 9 | Valor dentro de una lista | `productos` | `find` | `{"categoria": {"$in": ["Lácteos", "Conservas", "Bebidas"]}}` |
| 10 | Numérico superior a | `lotes` | `find` | `{"cantidad_disponible": {"$gt": 10}}` |
| 11 | Condición A u B | `lotes` | `find` | `{"$or": [{"zona": "Centro"}, {"estado": "caducado"}]}` |
| 12 | No cumple una condición | `lotes` | `find` | `{"$nor": [{"estado": "entregado"}]}` |
| 13 | Eliminar un registro | `alertas` | `delete_one` | `{"id_alerta": ...}` |
| 14 | Eliminar varios registros | `lotes` | `delete_many` | `{"estado": "caducado"}` |
| 15 | Orden ascendente | `lotes` | `find().sort` | `sort("fecha_caducidad", 1)` |
| 16 | Orden descendente | `lotes` | `find().sort` | `sort("cantidad_disponible", -1)` |
| 17 | Límite de 10 | `lotes` | `find().limit` | `sort("codigo_lote", 1).limit(10)` |
| 18 | Expresión regular | `productos` | `find` | `{"nombre": {"$regex": "^Leche", "$options": "i"}}` |
| 19 | Operación de array | `familias` | `find` | `{"alergias": {"$all": ["lácteos", "frutos secos"]}}` |
| 20 | Evaluation sin regex | `lotes` | `find` | `{"$expr": {"$lt": ["$cantidad_disponible", "$cantidad_inicial"]}}` |

### Notas para defender cada punto

- **Punto 2**: se insertan 3 lotes con `insert_many`. Se reutiliza un detalle de donación existente para no inventar un producto ni un donante. Los lotes llevan `id_detalle_donacion`, `id_donacion`, `id_donante` y datos desnormalizados.
- **Punto 4**: no se actualizan los entregados ni los que ya son merma, para no falsear el histórico. Se actualizan los caducados que aún estaban disponibles o reservados.
- **Punto 7**: `$ne: null` descarta los valores nulos. En el seed, `temperatura` existe en todos los lotes, pero 5 valen `null`, así que la diferencia se ve claramente.
- **Punto 8**: `$exists: false` solo devuelve los documentos en los que la clave no está. Los documentos con `ubicacion: null` sí tienen la clave y no salen. En el seed hay 4 ausentes y 2 nulos explícitos.
- **Punto 9**: `$in` comprueba si el valor del campo está en la lista. Se aplica a `productos.categoria`.
- **Punto 10**: `$gt` es estricto: si el umbral es 10, un lote con 10 no entra.
- **Punto 11**: `$or` devuelve los que cumplen al menos una condición. Los resultados se solapan si un lote es de Centro y además está caducado.
- **Punto 12**: `$nor` con una sola condición equivale a negar esa condición. Se usa para que se vea un operador lógico de negación.
- **Punto 13**: se elige `alertas` porque no tiene documentos dependientes. Así el borrado no deja referencias huérfanas.
- **Punto 14**: se borran lotes caducados. En un sistema real habría que decidir si se conserva el histórico de entregas; aquí se muestra el `delete_many` puro.
- **Punto 15**: se ordena por `fecha_caducidad` ascendente, que es el orden natural para repartir primero lo que antes caduca.
- **Punto 16**: se ordena por `cantidad_disponible` descendente, útil para ver primero los lotes con más stock.
- **Punto 17**: se muestra el total de la colección y los 10 devueltos, para que se vea que el límite funciona.
- **Punto 18**: `$regex` con `$options: "i"` busca sin distinguir mayúsculas. El patrón por defecto `^Leche` encuentra las tres variedades de leche.
- **Punto 19**: `$all` exige que el array contenga **todos** los valores indicados. Las familias con `alergias: null` o sin ese array no cumplen.
- **Punto 20**: `$expr` permite comparar dos campos del mismo documento. Se comparan `cantidad_disponible` y `cantidad_inicial` para encontrar lotes parcialmente consumidos.

---

## 7. Cómo está organizado el código

### `db.py`

- Busca `.env` en el directorio actual, en `solucion/` y en la raíz del proyecto.
- Da prioridad a las variables de entorno del sistema (`MONGODB_URI`, etc.).
- Construye la URI de Atlas con `quote_plus` para usuarios y contraseñas con caracteres especiales.
- Hace `ping` al conectar y devuelve `(cliente, base_de_datos)`.
- Nunca imprime la URI ni la contraseña.

### `ui.py`

- `mostrar_documentos()` convierte ObjectId, fechas y `Decimal128` a texto y muestra cada documento en JSON con `indent=2`.
- `pedir_texto`, `pedir_entero`, `pedir_float`, `pedir_opcion` y `confirmar` validan la entrada sin librerías externas.
- `cabecera_operacion()` muestra el número, el título y el operador de MongoDB usado.

### `seed.py`

- `reset()` elimina las 11 colecciones de la aplicación, las vuelve a crear y carga los datos.
- Crea índices únicos sobre los identificadores (`id_zona`, `id_donante`, `codigo_lote`, etc.) y un índice parcial para `cif_nif`.
- Genera las fechas relativas a hoy.
- `resumen()` imprime los casos límite para comprobar que el escenario está preparado.

### `operaciones.py`

- Hay una función por punto: `op_01_...` hasta `op_20_...`.
- Las funciones aceptan parámetros opcionales para poder probarlas sin teclado; el menú las llama sin argumentos y pide los datos por consola.
- Antes de actualizar o borrar se muestran los documentos afectados.
- Después de actualizar se vuelven a consultar los documentos y se muestran los contadores.

### `app.py`

- Conecta, comprueba si la base está vacía y, si lo está, carga el seed automáticamente.
- Muestra el menú agrupado por tipo de operación.
- La opción `21` restablece los datos y la `0` sale.
- Captura errores de validación, de PyMongo y `KeyboardInterrupt` para no cerrar con un traceback.

---

## 8. Puesta en marcha

### 8.1. Requisitos

- Python 3.10 o superior (probado con 3.14).
- Conexión a internet para llegar a MongoDB Atlas.
- Una base de datos `datadespensa` y un usuario con permisos de lectura y escritura.
- El archivo `.env` en la raíz del proyecto o dentro de `solucion/`.

### 8.2. Instalación

```bash
cd DataDespensa_Mongo/solucion
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

En Windows:

```powershell
cd DataDespensa_Mongo\solucion
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 8.3. Configuración

Copia `.env.example` como `.env` y rellena los datos:

```env
USUARIO_MONGODB=tu_usuario
PASSWORD_MONGODB=tu_password
CLUSTER_MONGODB=cluster0
DOMINIO_MONGDB=tu_dominio
MONGODB_DB=datadespensa
```

También se puede usar una URI completa:

```env
MONGODB_URI=mongodb+srv://usuario:password@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
MONGODB_DB=datadespensa
```

### 8.4. Cargar los datos de ejemplo

```bash
python seed.py
```

La salida muestra cuántos documentos hay en cada colección y los casos límite.

### 8.5. Arrancar la aplicación

```bash
python app.py
```

Si la base está vacía, la aplicación carga el seed automáticamente.

### 8.6. Restablecer los datos

Desde el menú:

```text
21. Restablecer datos de ejemplo
```

O desde la terminal:

```bash
python seed.py
```

---

## 9. Guion sugerido para la revisión en clase

El profesor revisará la aplicación en directo. Un orden cómodo es:

1. **Preparar**: ejecutar `python seed.py` y enseñar el resumen de casos límite.
2. **Arrancar**: `python app.py`.
3. **Inserciones**: opción 1 (donante) y opción 2 (tres lotes). Señalar que se muestran los documentos insertados y los `inserted_ids`.
4. **Actualizaciones**: opción 3 (un lote, antes/después) y opción 4 (varios caducados, `matched_count` y `modified_count`).
5. **Consultas**: opciones 5 a 12. En cada una, leer el filtro que aparece en pantalla.
6. **Borrados**: opción 13 (una alerta, con confirmación) y opción 14 (varios lotes caducados, mostrando lo que se va a borrar).
7. **Ordenación y límites**: opciones 15, 16 y 17. En la 17 se ve el total y los 10 devueltos.
8. **Regex, arrays y evaluation**: opciones 18, 19 y 20.
9. **Reset**: opción 21 si se quiere dejar la base como al principio.

Consejo: después de los borrados, restablecer antes de seguir con las consultas que dependen de los lotes caducados. El menú está pensado para poder ejecutar cualquier opción en cualquier orden, pero el reset evita explicar datos que ya no existen.

---

## 10. Errores habituales y solución

| Error | Causa probable | Solución |
|---|---|---|
| `ModuleNotFoundError: No module named 'pymongo'` | No está activado el entorno o no se instaló | Activar `.venv` y ejecutar `pip install -r requirements.txt` |
| `ServerSelectionTimeoutError` | Sin internet, IP no permitida o credenciales incorrectas | Revisar conexión, “Network Access” en Atlas y el `.env` |
| `Faltan variables en .env` | El `.env` no está en la raíz ni en `solucion/` | Copiar `.env.example` a `.env` y rellenarlo |
| `DuplicateKeyError` al insertar un donante | CIF/NIF repetido | Usar otro CIF/NIF o dejarlo vacío |
| `No hay lotes. Ejecuta el seed` | Se borraron todos los lotes | Opción 21 o `python seed.py` |
| `Expresión regular no válida` | Patrón regex incorrecto | Usar, por ejemplo, `^Leche` o `^Pan` |
| La opción 4 no actualiza nada | Ya no quedan caducados pendientes | Restablecer datos con la opción 21 |
| La opción 14 no borra nada | Ya no quedan lotes caducados | Restablecer datos |
| Los documentos muestran `_id` como texto | Es la conversión de ObjectId a JSON | Es correcto; el `_id` real sigue siendo ObjectId |

---

## 11. Entrega en Git

El repositorio debe incluir la guía y la solución, pero **nunca** el `.env` real.

```bash
cd DataDespensa_Mongo
git init -b main
git add .
git status --short
```

Antes de confirmar, comprobar que `.env` no aparece en `git status`. Después:

```bash
git commit -m "DataDespensa MongoDB: guía, seed y 20 operaciones"
git remote add origin https://github.com/TU_USUARIO/DataDespensa_Mongo.git
git push -u origin main
```

Si `.env` ya se hubiera añadido por error:

```bash
git rm --cached .env
git commit -m "Eliminar .env del repositorio"
```

### Seguridad

- El `.env` contiene credenciales reales. No debe subirse a un repositorio público.
- Si el repositorio va a ser público, cambia la contraseña del usuario de Atlas después de la entrega.
- El profesor puede ejecutar la aplicación creando su propio `.env` con acceso al clúster, o usando una base local.

---

## 12. Lista de comprobación antes de entregar

- [ ] `python seed.py` termina sin errores y muestra los 21 lotes.
- [ ] `python app.py` muestra el menú y conecta con Atlas.
- [ ] La opción 1 inserta un donante y muestra el documento.
- [ ] La opción 2 inserta 3 lotes y muestra los `inserted_ids`.
- [ ] La opción 3 muestra el lote antes y después.
- [ ] La opción 4 actualiza al menos 2 lotes caducados.
- [ ] Las opciones 5 y 6 devuelven resultados con los filtros por defecto.
- [ ] La opción 7 devuelve lotes con temperatura no nula.
- [ ] La opción 8 devuelve lotes sin el atributo `ubicacion`.
- [ ] La opción 9 devuelve productos de las categorías indicadas.
- [ ] La opción 10 devuelve lotes con cantidad superior al umbral.
- [ ] La opción 11 devuelve lotes de Centro o caducados.
- [ ] La opción 12 devuelve lotes no entregados.
- [ ] La opción 13 elimina una alerta y muestra `deleted_count=1`.
- [ ] La opción 14 elimina varios lotes y muestra los documentos borrados.
- [ ] Las opciones 15, 16 y 17 muestran el orden y el límite.
- [ ] La opción 18 devuelve las tres variedades de leche.
- [ ] La opción 19 devuelve familias con las dos alergias.
- [ ] La opción 20 devuelve lotes parcialmente consumidos.
- [ ] La opción 21 restablece los datos.
- [ ] `.env` y `.venv/` están en `.gitignore`.
- [ ] El README o esta guía explica cómo ejecutar el proyecto.

---

## 13. Posibles mejoras (no necesarias para el enunciado)

- Añadir validadores `$jsonSchema` para reforzar las reglas del SQL.
- Usar `Decimal128` para importes monetarios.
- Añadir transacciones para las operaciones que tocan varias colecciones.
- Gestionar el borrado en cascada de lotes, entregas y alertas.
- Añadir autenticación y perfiles de usuario.
- Exportar informes a CSV o PDF.

Estas mejoras se mencionan como ampliación, pero no son necesarias para aprobar los 20 puntos.

