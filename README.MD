# Procesador de Liquidaciones PDF

Herramienta desarrollada en Python para automatizar la lectura, identificación y extracción de información de documentos PDF correspondientes a liquidaciones de granos.

## Objetivo

Reducir el tiempo de procesamiento manual de documentos, automatizar la extracción y organización de datos, y facilitar su posterior análisis. Asimismo, agilizar la comunicación administrativa mediante la identificación de los documentos, facilitando la elaboración de informes y el envío de los archivos correspondientes como adjuntos en correos electrónicos.

## Funcionalidades

- Búsqueda recursiva de archivos PDF.
- Extracción de texto mediante PyMuPDF.
- Identificación automática del tipo de liquidación.
- Extracción de información mediante expresiones regulares.
- Procesamiento de múltiples documentos.
- Registro de errores durante el procesamiento.
- Compatibilidad con diferentes usuarios de Windows mediante rutas dinámicas.

## Tecnologías utilizadas

- Python
- PyMuPDF
- Pandas
- Pathlib
- RegEx
- PyInstaller

## Instalación

Instalar las dependencias necesarias:

```bash
pip install pymupdf pandas openpyxl
```

## Ejecución

Ejecutar el script desde la terminal:

```bash
python script.py
```

Por defecto, el programa busca los documentos PDF en la carpeta Descargas del usuario.

## Generación del ejecutable (.exe)

Instalar PyInstaller:

```bash
pip install pyinstaller
```

Generar el ejecutable:

```bash
python -m PyInstaller --onefile --name ProcesadorPDF script.py
```

El archivo ejecutable se encontrará dentro de la carpeta `dist`.

Esto permite utilizar el programa en equipos Windows compatibles sin necesidad de instalar Python.

## Aplicación

Este proyecto está orientado a la automatización de tareas administrativas y al procesamiento de documentación del sector agroindustrial.

## Autor

**Walter Emanuel Chavez**

Estudiante de Inteligencia Artificial y Ciencias de Datos.

GitHub: [walevez](https://github.com/walevez)
