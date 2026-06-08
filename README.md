# NAO-Presenter

Práctica calificada — Machine Learning (7mo ciclo, Ciencias de la Computación).

Sistema modular que integra un **clasificador de texto explicable** (baseline por palabras clave), control seguro del robot NAO vía NAOqi, interacción multi-sensor y demostración académica estructurada. Compatible con robot virtual (Choregraphe) y robot real.

## Requisitos

- Python 2.7.18 **64 bits** (debe coincidir con el SDK win64 de Choregraphe)
- Choregraphe Suite 2.8.7.4
- Microsoft Visual C++ 2010 Redistributable (x86)
- Extensión Python en VS Code o Cursor

> **Importante:** Si `import naoqi` falla con *"no es una aplicación Win32 válida"*, tu Python es de 32 bits. Instala [Python 2.7.18 amd64](https://www.python.org/downloads/release/python-2718/) y actualiza la ruta en `.vscode/settings.json`.

## Estructura

```
Robot NAO/
├── config/robot_config.py    # IP, límites y tiempos
├── scripts/
│   ├── ml_classifier.py      # Clasificador ML baseline (4 categorías)
│   ├── behaviors.py          # 5 modos ampliados
│   └── ...                   # Controladores y seguridad
├── logs/nao.log
├── choreography/
└── assets/
```

Para documentación detallada del código (arquitectura, funciones, variables, bibliotecas y modos), ver **[DOCUMENTACION_TECNICA.md](DOCUMENTACION_TECNICA.md)**.

## Configuración en VS Code / Cursor

1. Abrir esta carpeta como workspace.
2. Seleccionar intérprete: `C:\Python27\python.exe`.
3. La configuración en `.vscode/launch.json` ya incluye:
   - `PYTHONPATH` con la carpeta `lib` de Choregraphe
   - `PATH` con la carpeta `bin` de Choregraphe (DLLs de NAOqi)

Si cambias la ruta de Choregraphe, copia `config/local_paths.example.py` a `config/local_paths.py` y actualiza las rutas en `.vscode/launch.json`.

### Verificar NAOqi

En PowerShell:

```powershell
$env:PYTHONPATH = "C:\Users\ALVARO\Downloads\choregraphe-suite-2.8.7.4-win64-vs2015\choregraphe-suite-2.8.7.4-win64-vs2015\lib"
$env:PATH = "C:\Users\ALVARO\Downloads\choregraphe-suite-2.8.7.4-win64-vs2015\choregraphe-suite-2.8.7.4-win64-vs2015\bin;" + $env:PATH
C:\Python27\python.exe -c "from naoqi import ALProxy; print('NAOqi OK')"
```

## Robot virtual vs robot real

Editar `config/robot_config.py`:

```python
USE_VIRTUAL_ROBOT = True   # False para robot real
ROBOT_IP = "127.0.0.1"     # o la IP LAN del NAO (ej. 192.168.1.100)
```

## Ejecución

1. Abrir Choregraphe y conectar al robot virtual (`127.0.0.1`). No hace falta crear un proyecto para probar scripts remotos.
2. Ejecutar desde terminal o con F5 (configuración **NAO Main**):

```powershell
cd "d:\2026-01\Robot NAO"
C:\Python27\python.exe scripts\main.py
```

## Componente Machine Learning

`scripts/ml_classifier.py` implementa un **clasificador baseline explicable** sin librerías externas:

| Categoría | Temas |
|-----------|-------|
| `machine_learning` | modelos, entrenamiento, redes, overfitting |
| `robotics` | NAO, sensores, NAOqi, movimiento |
| `career` | carrera, práctica, universidad |
| `general` | preguntas abiertas |

El modo 4 muestra en consola la **categoría**, **confianza** y **scores** por clase — útil para discutir en la práctica cómo un baseline puede evolucionar a modelos entrenados (Naive Bayes, SVM, redes, etc.).

## Modos disponibles

| Modo | Descripción |
|------|-------------|
| 1. Presentador académico | Presentación en 5 secciones: ML, robótica, carrera, demo |
| 2. Interactivo multi-zona | 5 sensores táctiles, gestos distintos, nivel de engagement |
| 3. Coreografía narrativa | 5 actos sincronizados (voz + gesto + LED) |
| 4. Preguntas ML | Clasificación de preguntas por consola + respuesta contextual |
| 5. Diagnóstico NAOqi | Prueba TTS, Motion, LEDs y ALMemory |

## Interacción en robot virtual

Choregraphe **no simula toques con el ratón**. Con `SIMULATE_TOUCH = True` y `USE_VIRTUAL_ROBOT = True`:

| Tecla | Zona simulada |
|-------|---------------|
| Enter / 1 | Frente de cabeza |
| 2 | Medio de cabeza |
| 3 | Parte trasera |
| 4 | Mano izquierda |
| 5 | Mano derecha |

El **modo 4** usa principalmente la **consola** (escribir preguntas). Vacío + Enter carga un ejemplo. Escribe `salir` para terminar antes.

En **robot real** (`USE_VIRTUAL_ROBOT = False`), la simulación por teclado se desactiva automáticamente.

```python
SIMULATE_TOUCH = True
LOG_TOUCH_EVENTS = True
INTERACTIVE_TIMEOUT_SEC = 90
QA_MAX_QUESTIONS = 8
```

## Reglas de seguridad

- Sin bucles infinitos (`while True`)
- Sin caminata autónoma ni control de piernas
- Solo movimientos de cabeza y brazos con ángulos limitados
- Todos los modos con movimiento terminan con `motion.rest()`

## Integración con Choregraphe (opcional)

Para empaquetar un behavior dentro de Choregraphe:

1. Crear proyecto nuevo en Choregraphe.
2. Añadir una **Python Box**.
3. Copiar el código de `choreography/PresenterBehavior/python/presenter_box.py`.
4. Conectar: **Start → Python Box → Stop**.
5. Guardar el proyecto y exportar el behavior a `choreography/PresenterBehavior/`.

El archivo `behavior.xar` se genera desde Choregraphe al guardar/exportar; no se crea a mano.

## Solución de problemas

| Error | Solución |
|-------|----------|
| `ImportError: No module named naoqi` | Verificar `PYTHONPATH` apunta a la carpeta `lib` de Choregraphe |
| `Connection refused` | Iniciar robot virtual en Choregraphe antes de ejecutar |
| DLL no encontrada / Win32 no válida | Python debe ser **64 bits**; añadir carpeta `bin` de Choregraphe al `PATH` |
| Extensión Python no reconoce 2.7 | Usar `"python.languageServer": "Jedi"` en settings |

## Orden de prueba recomendado

1. Modo 5 — diagnóstico NAOqi
2. Modo 1 — presentación académica
3. Modo 4 — preguntas ML (escribir en consola)
4. Modo 2 — interactivo multi-zona (teclas 1-5 o sensores reales)
5. Modo 3 — coreografía narrativa

## Marco académico (para el informe)

- **Percepción:** sensores táctiles vía `ALMemory`
- **Decisión:** clasificador por palabras clave (`ml_classifier`)
- **Acción:** gestos seguros + TTS + LEDs
- **Seguridad:** ángulos acotados, sin piernas ni caminata, `motion.rest()` garantizado
- **Línea futura:** reemplazar baseline por modelo entrenado con scikit-learn o embeddings
