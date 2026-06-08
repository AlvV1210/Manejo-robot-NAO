# Documentación técnica — NAO-Presenter

Guía detallada del código fuente del proyecto. Está pensada para estudiantes, evaluadores o cualquier persona que **no haya visto el proyecto antes** y necesite entender qué hace cada archivo, función, variable y decisión de diseño.

Para instrucciones de instalación y ejecución rápida, consulta [README.md](README.md).

---

## Índice

1. [Introducción](#1-introducción)
2. [Arquitectura general](#2-arquitectura-general)
3. [Bibliotecas y dependencias](#3-bibliotecas-y-dependencias)
4. [Configuración (`config/`)](#4-configuración-config)
5. [Punto de entrada (`scripts/main.py`)](#5-punto-de-entrada-scriptsmainpy)
6. [Seguridad (`scripts/safety.py`)](#6-seguridad-scriptssafetypy)
7. [Clasificador ML (`scripts/ml_classifier.py`)](#7-clasificador-ml-scriptsml_classifierpy)
8. [Controladores](#8-controladores)
9. [Comportamientos (`scripts/behaviors.py`)](#9-comportamientos-scriptsbehaviorspy)
10. [Entorno de desarrollo (`.vscode/`)](#10-entorno-de-desarrollo-vscode)
11. [Choregraphe (opcional)](#11-choregraphe-opcional)
12. [Glosario NAOqi](#12-glosario-naoqi)
13. [Preguntas frecuentes técnicas](#13-preguntas-frecuentes-técnicas)

---

## 1. Introducción

### ¿Qué es este proyecto?

**NAO-Presenter** es un sistema de control del robot humanoide **NAO** desarrollado como **práctica calificada** del curso de **Machine Learning** (7mo ciclo, Ciencias de la Computación). Integra tres ideas centrales:

1. **Percepción** — lectura de sensores táctiles del robot.
2. **Decisión** — clasificación de texto con un algoritmo baseline explicable.
3. **Acción** — voz, LEDs y gestos corporales seguros.

### ¿Quién debe leer este documento?

- Estudiantes que presenten o defiendan la práctica.
- Profesores o evaluadores que revisen el código.
- Desarrolladores que quieran extender el proyecto (por ejemplo, reemplazar el clasificador baseline por scikit-learn).

### Dos formas de ejecutar código con NAO


| Forma                    | Dónde corre el código         | Archivos principales                     |
| ------------------------ | ----------------------------- | ---------------------------------------- |
| **Scripts remotos**      | En tu PC (Python 2.7)         | `scripts/main.py` y módulos relacionados |
| **Behavior Choregraphe** | Dentro del robot virtual/real | `choreography/PresenterBehavior/`        |


En el día a día del desarrollo se usa la **primera forma**: el PC envía órdenes al robot por red (`ALProxy` con IP y puerto). Choregraphe solo necesita tener el robot virtual activo; no hace falta crear un proyecto `.crg` para probar los modos del menú.

### Mapa de archivos del proyecto

```
Robot NAO/
├── README.md                      # Guía rápida de uso
├── DOCUMENTACION_TECNICA.md       # Este documento
├── config/
│   ├── robot_config.py            # Parámetros globales del robot y modos
│   └── local_paths.example.py     # Plantilla de rutas de Choregraphe
├── scripts/
│   ├── main.py                    # Menú principal
│   ├── behaviors.py               # Los 5 modos de demostración
│   ├── ml_classifier.py           # Clasificador de texto (ML baseline)
│   ├── safety.py                  # Funciones de seguridad
│   ├── speech_controller.py       # Voz (TTS)
│   ├── motion_controller.py       # Movimiento cabeza/brazos
│   ├── led_controller.py          # LEDs de la cara
│   ├── sensor_controller.py       # Sensores táctiles
│   ├── touch_input.py             # Simulación de toque en virtual
│   └── logging_setup.py           # Registro en archivo y consola
├── logs/nao.log                   # Historial de ejecución
├── choreography/PresenterBehavior/  # Behavior opcional para Choregraphe
├── assets/                        # Audio e imágenes (reservado)
└── .vscode/                       # Configuración del editor
```

---

## 2. Arquitectura general

El proyecto sigue un patrón similar a **MVC** (Modelo–Vista–Controlador), adaptado a robótica:


| Capa                | Rol en el proyecto                      | Archivos                              |
| ------------------- | --------------------------------------- | ------------------------------------- |
| **Configuración**   | Parámetros fijos (IP, límites, tiempos) | `config/robot_config.py`              |
| **Comportamientos** | Lógica de negocio de cada modo          | `behaviors.py`                        |
| **Controladores**   | Comunicación con servicios NAOqi        | `*_controller.py`                     |
| **Utilidades**      | Seguridad, ML, logging, simulación      | `safety.py`, `ml_classifier.py`, etc. |
| **Entrada**         | Menú y orquestación                     | `main.py`                             |


```mermaid
flowchart TB
    subgraph pc [PC Python 2.7]
        Main[main.py]
        Behaviors[behaviors.py]
        ML[ml_classifier.py]
        Safety[safety.py]
        subgraph controllers [Controladores]
            Speech[speech_controller]
            Motion[motion_controller]
            Led[led_controller]
            Sensor[sensor_controller]
        end
    end
    subgraph robot [NAO virtual o real puerto 9559]
        NAOqi[NAOqi SDK]
    end
    Main --> Behaviors
    Behaviors --> ML
    Behaviors --> controllers
    controllers -->|"ALProxy ip port"| NAOqi
    Main --> Safety
```



### Flujo típico de ejecución

1. El usuario ejecuta `python scripts/main.py`.
2. `main.py` configura rutas, logging y muestra el menú.
3. El usuario elige un modo (1–5).
4. `main.py` llama al método correspondiente de `PresenterBehavior` en `behaviors.py`.
5. El behavior usa controladores para hablar, mover, iluminar y leer sensores.
6. Los controladores usan `ALProxy` para hablar con el robot por red.
7. Al terminar (excepto diagnóstico parcial), `safe_run` garantiza que el robot pase a postura de reposo.

---

## 3. Bibliotecas y dependencias

### No hay `requirements.txt`

NAOqi 2.8 **no se instala con pip**. El módulo `naoqi` viene en la carpeta `lib/` de Choregraphe o PyNAOqi. Por eso el proyecto no declara dependencias externas de Python.

### Tabla de dependencias


| Capa            | Qué se importa                                        | Origen               | Para qué sirve                                 |
| --------------- | ----------------------------------------------------- | -------------------- | ---------------------------------------------- |
| SDK del robot   | `from naoqi import ALProxy`                           | Choregraphe `lib/`   | Conectar con servicios del NAO                 |
| Python estándar | `time`                                                | Python 2.7           | Esperas, timeouts, bucles temporales           |
| Python estándar | `logging`                                             | Python 2.7           | Registro en `logs/nao.log` y consola           |
| Python estándar | `random`                                              | Python 2.7           | Frases aleatorias y ejemplos                   |
| Python estándar | `os`, `sys`                                           | Python 2.7           | Rutas del proyecto e imports                   |
| Python estándar | `re`                                                  | Python 2.7           | Preprocesamiento de texto en el clasificador   |
| Python estándar | `msvcrt`                                              | Python 2.7 (Windows) | Leer teclas sin bloquear (simulación de toque) |
| Proyecto propio | `safety`, `ml_classifier`, controladores, `behaviors` | `scripts/`           | Lógica de la aplicación                        |


### ¿Por qué Python 2.7?

NAOqi 2.8 fue diseñado para **Python 2.7**. Usar Python 3.x provocaría errores de importación o incompatibilidad con el SDK. Además, el intérprete debe ser **64 bits** para coincidir con el SDK win64 de Choregraphe.

---

## 4. Configuración (`config/`)

### `robot_config.py`

Archivo central de parámetros. Cualquier módulo puede importar constantes desde aquí para evitar valores mágicos dispersos en el código.

#### Conexión al robot


| Variable            | Valor por defecto                 | Descripción                                                        | Quién la usa                          |
| ------------------- | --------------------------------- | ------------------------------------------------------------------ | ------------------------------------- |
| `USE_VIRTUAL_ROBOT` | `True`                            | `True` = robot virtual en `127.0.0.1`; `False` = robot real en LAN | Define `ROBOT_IP`; `touch_input`      |
| `ROBOT_IP`          | `"127.0.0.1"` o `"192.168.1.100"` | Dirección IP del NAO                                               | Todos los controladores vía `main.py` |
| `ROBOT_PORT`        | `9559`                            | Puerto estándar de NAOqi                                           | Todos los controladores               |


#### Límites de seguridad (movimiento)


| Variable           | Valor      | Descripción                                          | Quién la usa                        |
| ------------------ | ---------- | ---------------------------------------------------- | ----------------------------------- |
| `SAFE_SPEED`       | `0.15`     | Velocidad de referencia (reservado para extensiones) | Documentación / futuro              |
| `HEAD_YAW_LIMIT`   | `0.5` rad  | Máximo giro horizontal de cabeza                     | `motion_controller` + `clamp_angle` |
| `HEAD_PITCH_LIMIT` | `0.25` rad | Máximo inclinación vertical de cabeza                | `motion_controller`                 |
| `ARM_PITCH_LIMIT`  | `0.8` rad  | Máximo ángulo de hombros                             | `motion_controller`                 |


Estos límites evitan gestos exagerados que podrían forzar articulaciones.

#### Tiempos y bucles


| Variable                  | Valor | Descripción                          | Quién la usa                           |
| ------------------------- | ----- | ------------------------------------ | -------------------------------------- |
| `INTERACTIVE_TIMEOUT_SEC` | `90`  | Duración máxima del modo interactivo | `behaviors._run_touch_loop`            |
| `QA_TIMEOUT_SEC`          | `120` | Tiempo total del modo preguntas      | `behaviors.run_qa_mode`                |
| `QA_MAX_QUESTIONS`        | `8`   | Máximo de preguntas por sesión       | `behaviors.run_qa_mode`                |
| `POLL_INTERVAL_SEC`       | `0.3` | Cada cuánto se leen sensores         | `sensor_controller`, `_run_touch_loop` |
| `MOTION_DURATION_SEC`     | `1.0` | Duración por defecto de movimientos  | `motion_controller`                    |
| `PRESENTER_SECTION_PAUSE` | `0.6` | Pausa entre frases del presentador   | `behaviors._pause`                     |


#### Simulación y logs (robot virtual)


| Variable                 | Valor  | Descripción                                    | Quién la usa                     |
| ------------------------ | ------ | ---------------------------------------------- | -------------------------------- |
| `SIMULATE_TOUCH`         | `True` | Activa teclas 1–5/Enter como toque simulado    | `touch_input`                    |
| `LOG_TOUCH_EVENTS`       | `True` | Escribe eventos de toque en log/consola        | `sensor_controller`, `behaviors` |
| `TOUCH_LOG_INTERVAL_SEC` | `5`    | Cada cuántos segundos avisar "esperando toque" | `behaviors._run_touch_loop`      |


> **Importante:** La simulación de toque solo funciona si `USE_VIRTUAL_ROBOT = True`. En robot real, `touch_input.is_simulate_touch_active()` devuelve siempre `False`, aunque `SIMULATE_TOUCH` siga en `True`.

### `local_paths.example.py`

Plantilla opcional con rutas personales a Choregraphe y Python. Se puede copiar a `local_paths.py` (ignorado por git) si se quieren centralizar rutas sin editar `.vscode/launch.json` manualmente en cada máquina.

---

## 5. Punto de entrada (`scripts/main.py`)

### Propósito

Es el **único archivo que el usuario ejecuta directamente**. Muestra un menú en consola y delega la lógica de cada modo a `PresenterBehavior`.

### Configuración de rutas (`sys.path`)

```python
PROJECT_ROOT = .../Robot NAO
SCRIPTS_DIR = .../Robot NAO/scripts
sys.path.insert(0, PROJECT_ROOT)   # permite: from config.robot_config import ...
sys.path.insert(0, SCRIPTS_DIR)    # permite: from behaviors import ...
```

**¿Por qué?** Python necesita saber dónde buscar módulos. Sin esto, fallarían imports como `from config.robot_config import ROBOT_IP`.

### Diccionario `MODES`

Mapea la opción del menú al método de `PresenterBehavior`:


| Tecla | Etiqueta en menú           | Método llamado          |
| ----- | -------------------------- | ----------------------- |
| `1`   | Modo presentador           | `run_presenter`         |
| `2`   | Modo interactivo multizona | `run_interactive`       |
| `3`   | Modo coreografía           | `run_mini_choreography` |
| `4`   | Modo clasificar preguntas  | `run_qa_mode`           |
| `5`   | Modo diagnóstico NAOqi     | `run_connection_test`   |
| `0`   | Salir                      | —                       |


### Funciones principales

#### `print_menu()`

- **Qué hace:** Imprime el menú con la IP y puerto actuales del robot.
- **Por qué existe:** Interfaz simple sin GUI; adecuada para laboratorio y depuración.
- **Quién la llama:** `main()` en cada iteración del bucle.

#### `run_mode(behavior, mode_key)`

- **Qué hace:** Obtiene el método del behavior con `getattr` y lo ejecuta.
- **Por qué el modo 5 es especial:** No usa `safe_run` porque el diagnóstico gestiona su propio `wake_up`/`nod` y resetea al final; además debe reportar fallos parciales sin ocultarlos tras un `rest` prematuro en el wrapper.
- **Modos 1–4:** Se envuelven en `safety.safe_run(behavior.motion, method)` para **garantizar** `motion.rest()` aunque haya una excepción.

#### `main()`

1. Inicializa logging con `setup_logging(PROJECT_ROOT)`.
2. Crea una instancia única de `PresenterBehavior(ROBOT_IP, ROBOT_PORT, logger)`.
3. Bucle infinito hasta que el usuario elige `0` o Ctrl+C.
4. Captura excepciones por modo, las imprime y las registra sin cerrar el programa.

### `raw_input`

En Python 2.7 se usa `raw_input()` (no `input()`) para leer texto del usuario sin evaluarlo como código.

---

## 6. Seguridad (`scripts/safety.py`)

Módulo crítico: concentra reglas que protegen al robot físico y evitan bucles peligrosos.

### Reglas globales del proyecto

- **Sin** `while True` infinito (todos los bucles tienen timeout).
- **Sin** caminata autónoma (`moveTo`, etc.).
- **Sin** control de piernas (`Legs`, `Hip`, etc.).
- Solo articulaciones de **cabeza** y **brazos**.
- Siempre terminar modos con movimiento mediante `motion.rest()` (vía `safe_run`).

### `wait(seconds)`


| Aspecto            | Detalle                                                              |
| ------------------ | -------------------------------------------------------------------- |
| **Qué hace**       | Pausa la ejecución con `time.sleep`, limitando entre 0 y 10 segundos |
| **Por qué**        | Evita esperas accidentales muy largas que bloqueen el programa       |
| **Quién la llama** | `behaviors`, `motion_controller`, `led_controller`, `bounded_poll`   |


### `clamp_angle(angle, limit)`


| Aspecto            | Detalle                                                                             |
| ------------------ | ----------------------------------------------------------------------------------- |
| **Qué hace**       | Recorta un ángulo al rango `[-limit, +limit]`                                       |
| **Por qué**        | Aunque se cambie un gesto en el código, no se superan los límites de `robot_config` |
| **Quién la llama** | Todos los métodos de `motion_controller` antes de `angleInterpolation`              |


### `safe_run(motion, callback)`


| Aspecto            | Detalle                                                                                     |
| ------------------ | ------------------------------------------------------------------------------------------- |
| **Qué hace**       | Ejecuta `callback()` dentro de `try/finally`; en `finally` llama `motion.rest()`            |
| **Por qué**        | El robot debe volver a postura segura **siempre**, incluso si hay error en mitad de un modo |
| **Quién la llama** | `main.run_mode` para modos 1–4                                                              |


### `bounded_poll(timeout, interval, check_fn)`


| Aspecto            | Detalle                                                                         |
| ------------------ | ------------------------------------------------------------------------------- |
| **Qué hace**       | Llama `check_fn()` repetidamente hasta que devuelve `True` o se agota `timeout` |
| **Por qué**        | Alternativa segura a `while True` para esperar un evento (ej. toque)            |
| **Quién la llama** | `sensor_controller.wait_for_head_touch`                                         |


---

## 7. Clasificador ML (`scripts/ml_classifier.py`)

### Contexto académico

En Machine Learning, un **baseline** es un modelo simple que sirve de referencia antes de usar algoritmos más complejos. Este proyecto implementa un clasificador **explicable**: se puede decir exactamente *por qué* se eligió una categoría (qué palabras clave coincidieron).

No usa scikit-learn ni redes neuronales a propósito:

- Funciona en Python 2.7 sin dependencias extra.
- Es fácil de explicar en una defensa oral.
- Deja abierta la línea de mejora: entrenar Naive Bayes, SVM, etc. con el mismo pipeline.

### Constantes principales

#### `CATEGORY_LABELS`

Nombres legibles en español para que el robot los diga en voz alta:


| Clave interna      | Etiqueta hablada      |
| ------------------ | --------------------- |
| `machine_learning` | Machine Learning      |
| `robotics`         | Robotica              |
| `career`           | Carrera universitaria |
| `general`          | General               |


#### `CATEGORIES`

Diccionario con 4 categorías. Cada una tiene:

- `**keywords`** — lista de palabras/frases que suman puntos.
- `**responses**` — frases que el robot puede decir tras clasificar.

#### `EXAMPLE_QUESTIONS`

Preguntas de ejemplo usadas cuando el usuario pulsa Enter sin escribir nada en el modo 4.

### Funciones

#### `category_label(category)`

- **Qué hace:** Devuelve la etiqueta en español de una categoría.
- **Quién la llama:** `behaviors._respond_ml_classification`.

#### `tokenize(text)`

- **Qué hace:** Convierte texto a minúsculas, elimina signos de puntuación y divide en palabras.
- **Por qué:** Normalizar la entrada antes de comparar con keywords.
- **Ejemplo:** `"¿Qué es ML?"` → tokens `["qu", "es", "ml"]` (según regex; las keywords también buscan subcadenas).

#### `classify(text)`

- **Qué hace:** Asigna la categoría con mayor puntuación y calcula confianza.
- **Algoritmo de scoring:**
  - Keyword de varias palabras encontrada en el texto: **+2.0**
  - Keyword igual a un token: **+1.0**
  - Keyword como subcadena: **+0.5**
- **Confianza:** `mejor_score / suma_de_todos_los_scores` (0 si ninguna keyword coincide → categoría `general`).
- **Retorna:** diccionario con `category`, `confidence`, `scores`, `tokens`.

**Ejemplo:**

```
Entrada: "Que es machine learning y como se entrena un modelo?"
Salida aproximada:
  category: machine_learning
  confidence: 0.667
  scores: {machine_learning: 4.0, robotics: 0.0, career: 0.0, general: 2.0}
```

#### `pick_response(category)`

- **Qué hace:** Elige al azar una frase de `CATEGORIES[category]["responses"]`.
- **Quién la llama:** `_respond_ml_classification` después de anunciar la categoría.

#### `format_scores(scores)`

- **Qué hace:** Formatea los scores como texto `career=0.0, general=2.0, ...` para logs y consola.

---

## 8. Controladores

Los controladores encapsulan un **servicio NAOqi** cada uno. Todos reciben `(ip, port)` en el constructor para funcionar igual en virtual y real.

### `speech_controller.py` — Voz


| Método                   | Servicio NAOqi   | Descripción                         |
| ------------------------ | ---------------- | ----------------------------------- |
| `__init__(ip, port)`     | `ALTextToSpeech` | Crea proxy de síntesis de voz       |
| `set_language(language)` | —                | Por defecto `"Spanish"`             |
| `say(text)`              | —                | El robot habla el texto en voz alta |


**¿Por qué un controlador separado?** Para no repetir `ALProxy("ALTextToSpeech", ...)` en cada modo.

### `motion_controller.py` — Movimiento


| Método                                           | Descripción                                |
| ------------------------------------------------ | ------------------------------------------ |
| `wake_up()`                                      | Despierta al robot (postura de pie)        |
| `rest()`                                         | Postura de reposo; crítico para seguridad  |
| `_angle_interpolation(names, angles, duration)`  | Mueve articulaciones de forma interpolada  |
| `nod()`                                          | Asentimiento con `HeadPitch`               |
| `double_nod()`                                   | Dos asentimientos seguidos                 |
| `wave()` / `wave_left()`                         | Saludo con brazo derecho / izquierdo       |
| `wave_both()`                                    | Ambos brazos arriba                        |
| `look_left()` / `look_right()` / `look_center()` | Giro de cabeza                             |
| `scan_audience()`                                | Mira izquierda → centro → derecha → centro |
| `shake_head()`                                   | Sacudir cabeza (no)                        |
| `bow()`                                          | Inclinación de cabeza (reverencia)         |
| `think_pose()`                                   | Cabeza + brazo izquierdo (gesto de pensar) |
| `celebrate()`                                    | Secuencia de celebración                   |
| `shrug()`                                        | Encogimiento de hombros                    |
| `greet_by_zone(zone)`                            | Gesto distinto según zona táctil           |
| `reset_arms()` / `reset_head()`                  | Volver a posición neutra                   |
| `set_safe_speed()`                               | Desactiva movimiento autónomo de brazos    |


**Articulaciones usadas (solo estas):**

- `HeadPitch`, `HeadYaw` — cabeza
- `RShoulderPitch`, `LShoulderPitch` — brazos

`**greet_by_zone` — mapa zona → gesto:**


| Zona          | Gesto        |
| ------------- | ------------ |
| `head_front`  | `nod`        |
| `head_middle` | `bow`        |
| `head_rear`   | `shake_head` |
| `left_hand`   | `wave_left`  |
| `right_hand`  | `wave`       |


### `led_controller.py` — Luces de la cara

Usa `ALLeds` con el grupo `"FaceLeds"`. Colores en hexadecimal (`0xRRGGBB`).


| Método                           | Color aproximado | Uso                           |
| -------------------------------- | ---------------- | ----------------------------- |
| `happy()`                        | Verde            | Estado positivo               |
| `thinking()`                     | Azul             | Procesando / analizando       |
| `warning()`                      | Naranja          | Advertencia                   |
| `excited()`                      | Verde azulado    | Entusiasmo                    |
| `calm()`                         | Azul suave       | General / calma               |
| `ml_topic()`                     | Morado           | Tema Machine Learning         |
| `robotics_topic()`               | Naranja fuerte   | Tema robótica                 |
| `career_topic()`                 | Amarillo         | Tema carrera                  |
| `reset()`                        | Blanco           | Estado neutro                 |
| `pulse_sequence(colors, pause)`  | Varios           | Animación de colores          |
| `emotion_for_category(category)` | Según ML         | Enlaza clasificador con color |


> En el **robot virtual** de Choregraphe los LEDs pueden no verse; en el **robot real** sí son visibles.

### `sensor_controller.py` — Sensores táctiles

Usa `ALMemory` para leer variables que NAOqi actualiza cuando se toca el robot.

#### `TOUCH_KEYS` — mapa zona → clave en memoria


| Zona interna  | Clave ALMemory        |
| ------------- | --------------------- |
| `head_front`  | `FrontTactilTouched`  |
| `head_middle` | `MiddleTactilTouched` |
| `head_rear`   | `RearTactilTouched`   |
| `left_hand`   | `LeftHandTouched`     |
| `right_hand`  | `RightHandTouched`    |



| Método                         | Descripción                                                                      |
| ------------------------------ | -------------------------------------------------------------------------------- |
| `get_touch_zone()`             | Devuelve la zona tocada o `None`; prioriza simulación por teclado si está activa |
| `head_touched()`               | `True` si cualquier zona está activa                                             |
| `wait_for_head_touch(timeout)` | Espera hasta timeout usando `bounded_poll`                                       |


### `touch_input.py` — Simulación en virtual

El robot virtual **no** simula toques con el ratón en Choregraphe. Este módulo permite probar desde la consola del PC.


| Tecla      | Zona simulada |
| ---------- | ------------- |
| Enter, `1` | `head_front`  |
| `2`        | `head_middle` |
| `3`        | `head_rear`   |
| `4`        | `left_hand`   |
| `5`        | `right_hand`  |



| Función                      | Descripción                                           |
| ---------------------------- | ----------------------------------------------------- |
| `is_simulate_touch_active()` | `True` solo si `USE_VIRTUAL_ROBOT` y `SIMULATE_TOUCH` |
| `poll_simulated_touch()`     | Lee teclas con `msvcrt` (Windows) sin bloquear        |
| `simulation_hint()`          | Texto de ayuda para la consola                        |


### `logging_setup.py` — Registro


| Función                       | Descripción                                                       |
| ----------------------------- | ----------------------------------------------------------------- |
| `setup_logging(project_root)` | Crea logger `nao_presenter` con salida a `logs/nao.log` y consola |


Formato de cada línea: `YYYY-MM-DD HH:MM:SS [LEVEL] mensaje`.

---

## 9. Comportamientos (`scripts/behaviors.py`)

Clase principal: `**PresenterBehavior`**. Agrupa los cinco modos y métodos auxiliares.

### Constructor y preparación

```python
def __init__(self, ip, port, logger=None):
    self.speech = SpeechController(ip, port)
    self.motion = MotionController(ip, port)
    self.leds = LedController(ip, port)
    self.sensors = SensorController(ip, port, logger=self.logger)
```


| Método privado                                 | Función                                                    |
| ---------------------------------------------- | ---------------------------------------------------------- |
| `_prepare()`                                   | Idioma español + `set_safe_speed()`                        |
| `_pause()`                                     | Espera `PRESENTER_SECTION_PAUSE` entre frases              |
| `_touch_wait_hint()`                           | Mensaje según virtual (teclas) o real (tocar robot)        |
| `_log_waiting_touch(remaining)`                | Aviso periódico en modo interactivo                        |
| `_run_touch_loop(on_touch)`                    | Bucle de 90 s que llama `on_touch(zone)` al detectar toque |
| `_respond_ml_classification(question, result)` | TTS + LEDs + gesto tras clasificar                         |


### `ZONE_RESPONSES`

Diccionario de frases aleatorias por zona táctil, usado en el modo interactivo.

---

### Modo 1 — `run_presenter()`

**Objetivo:** Presentación introductoria del laboratorio.

**Guion resumido:**

1. Saludo + `scan_audience`.
2. Explicación del proyecto (clasificación + sensores + movimiento seguro).
3. Descripción breve de los modos 2, 3, 4 y 5 para que la audiencia sepa qué probar.
4. Despedida y `bow`.

**No usa** bucle de sensores; es un guion lineal.

---

### Modo 2 — `run_interactive()`

**Objetivo:** Demostrar percepción multi-zona y respuesta diferenciada.

**Flujo:**

1. Mensaje de bienvenida + `scan_audience`.
2. Bucle `_run_touch_loop` durante 90 segundos.
3. Por cada toque:
  - Frase aleatoria de `ZONE_RESPONSES[zone]`.
  - Gesto con `greet_by_zone(zone)`.
  - Cada **3 toques totales**: sube nivel de engagement, pulso de LEDs y `celebrate`.
4. Al final: cuenta zonas distintas exploradas + `bow`.

`**engagement_state`:** diccionario `{"level": N}` en lugar de un entero simple, porque las funciones anidadas en Python 2.7 no pueden modificar variables externas con `+=` sin `nonlocal` (que no existe en 2.7).

---

### Modo 3 — `run_mini_choreography()`

**Objetivo:** Secuencia narrativa de 5 actos (percepción → análisis → decisión → acción → cierre).

**Estructura `acts`:** lista de tuplas `(frase, nombre_led, nombre_gesto)`.

```python
("Acto uno. Inicio.", "happy", "scan_audience"),
...
```

El bucle `for` sincroniza voz, color y movimiento. Cierra con pulso de LEDs, frase final y `bow`.

---

### Modo 4 — `run_qa_mode()`

**Objetivo:** Demostrar el componente de Machine Learning en interacción con el usuario.

**Flujo:**

1. Introducción hablada.
2. Bucle hasta `QA_MAX_QUESTIONS` o `QA_TIMEOUT_SEC`:
  - Lee pregunta con `raw_input`.
  - `salir` / `exit` / `q` terminan antes.
  - Enter vacío → pregunta de `EXAMPLE_QUESTIONS`.
  - `classify(question)` → `_respond_ml_classification`.
3. El robot **dice en voz alta:**
  - La pregunta del usuario.
  - La categoría y confianza.
  - Una respuesta contextual.
4. Gesto: `nod` si confianza ≥ 0.5; `shrug` si es baja.
5. Opcional: si hay toque en sensor entre preguntas, lo anuncia.

---

### Modo 5 — `run_connection_test()`

**Objetivo:** Diagnóstico técnico antes de la demostración.

Prueba secuencialmente:


| Subsistema | Prueba                             |
| ---------- | ---------------------------------- |
| TTS        | `say("Probando sintesis de voz.")` |
| Motion     | `wake_up()` + `nod()`              |
| LEDs       | `pulse_sequence` de 3 colores      |
| Memory     | `get_touch_zone()`                 |


Imprime tabla en consola y resume por voz cuántos subsistemas respondieron.

---

## 10. Entorno de desarrollo (`.vscode/`)

### `settings.json`


| Opción                                | Valor                    | Motivo                                 |
| ------------------------------------- | ------------------------ | -------------------------------------- |
| `python.defaultInterpreterPath`       | `C:\Python27\python.exe` | NAOqi requiere Python 2.7              |
| `python.languageServer`               | `"Jedi"`                 | Pylance no soporta bien Python 2.7     |
| `python.linting.enabled`              | `false`                  | Evitar ruido de linters modernos       |
| `python.terminal.activateEnvironment` | `false`                  | No hay venv; se usa Python del sistema |


### `launch.json`

Configuración **NAO Main** para depurar con F5:


| Variable de entorno | Propósito                                                                      |
| ------------------- | ------------------------------------------------------------------------------ |
| `PYTHONPATH`        | Incluye raíz del proyecto, `scripts/` y `lib/` de Choregraphe (módulo `naoqi`) |
| `PATH`              | Incluye `bin/` de Choregraphe para cargar DLLs nativas (`_inaoqi.pyd`)         |


Sin estas variables, `import naoqi` falla fuera del depurador.

---

## 11. Choregraphe (opcional)

### `choreography/PresenterBehavior/python/presenter_box.py`

Código para pegar en una **Python Box** de Choregraphe. Diferencias clave con los scripts remotos:


| Aspecto    | Script remoto (PC)                    | Python Box (Choregraphe)           |
| ---------- | ------------------------------------- | ---------------------------------- |
| `ALProxy`  | `ALProxy("ALTextToSpeech", ip, port)` | `ALProxy("ALTextToSpeech")` sin IP |
| Clase base | No usa `GeneratedClass`               | Hereda de `GeneratedClass`         |
| Ejecución  | PC → red → robot                      | Dentro del proceso NAOqi del robot |


Flujo en Choregraphe: `Start` → `Python Box` → `Stop`.

### `manifest.xml`

Descriptor mínimo del behavior. El archivo `behavior.xar` **no está en el repositorio** porque lo genera Choregraphe al guardar/exportar el proyecto.

---

## 12. Glosario NAOqi


| Término                | Significado                                                           |
| ---------------------- | --------------------------------------------------------------------- |
| **NAOqi**              | Framework de software del robot NAO (servicios, memoria, movimiento)  |
| **ALProxy**            | Cliente Python que llama a un servicio remoto del robot               |
| **ALTextToSpeech**     | Servicio de síntesis de voz (TTS)                                     |
| **ALMotion**           | Servicio de control de articulaciones y posturas                      |
| **ALLeds**             | Servicio de control de LEDs                                           |
| **ALMemory**           | Servicio de lectura/escritura de variables del robot (incl. sensores) |
| **Puerto 9559**        | Puerto TCP por defecto de NAOqi                                       |
| **Robot virtual**      | Simulador en Choregraphe (`127.0.0.1`); limitaciones en tacto y LEDs  |
| **Robot real**         | NAO físico en la red Wi-Fi; sensores y LEDs completos                 |
| **Choregraphe**        | IDE oficial para programar behaviors y conectar al virtual/real       |
| **angleInterpolation** | Mueve articulaciones suavemente a ángulos objetivo en un tiempo dado  |
| **wakeUp / rest**      | Postura activa de pie / postura de reposo segura                      |


---

## 13. Preguntas frecuentes técnicas

### ¿Por qué Python 2.7 y no 3.x?

Porque el SDK NAOqi 2.8 está compilado para Python 2.7. Migrar a Python 3 requeriría otro SDK o robot con soporte más reciente.

### ¿Por qué el virtual no simula toque con el ratón?

Es una limitación documentada del simulador de Choregraphe: el clic en la vista 3D edita articulaciones, no activa `FrontTactilTouched`. Por eso existe `touch_input.py` con teclas 1–5 y Enter.

### ¿Cómo extender el clasificador a un modelo entrenado?

1. Entrenar fuera del robot (Python 3 + scikit-learn) con un CSV de preguntas etiquetadas.
2. Exportar coeficientes o vocabulario a un archivo JSON.
3. Cargar ese archivo desde `ml_classifier.py` o un nuevo módulo.
4. Mantener la misma interfaz: `classify(text)` → `{category, confidence, scores}`.

### ¿Qué pasa si el robot no responde?

1. Verificar Choregraphe conectado al virtual o IP correcta del real.
2. Ejecutar modo 5 (diagnóstico).
3. Revisar `logs/nao.log`.
4. Confirmar `PYTHONPATH` y `PATH` en `launch.json`.

### ¿El proyecto usa deep learning?

No. Usa un clasificador por palabras clave como **baseline explicable**. Es una decisión pedagógica adecuada para una práctica de ML de pregrado, con camino claro hacia modelos más avanzados.

---

## Resumen del pipeline completo (modo 4)

```
Usuario escribe pregunta en consola
        ↓
ml_classifier.classify()
        ↓
{category, confidence, scores}
        ↓
PresenterBehavior._respond_ml_classification()
        ↓
├── speech.say(pregunta + tema + respuesta)
├── leds.emotion_for_category()
├── motion.think_pose() / nod() / shrug()
└── logs en consola y nao.log
```

---

