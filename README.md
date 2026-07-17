# Evaluación Técnica - Telemetría

Este repositorio contiene los entregables correspondientes a las actividades de programación y análisis de datos. El proyecto integra la lectura de sensores mediante un ESP32, la visualización en un dashboard web y el procesamiento de datos.

## Estructura del Repositorio

El proyecto está organizado en las siguientes carpetas principales:

### Actividad 1: ESP32 y Dashboard
* **ESP32_Act1_ValoresCrudos:** Contiene el código para la lectura inicial y calibración de los potenciómetros con el ESP32.
* **ESP32_Act1:** Código adaptado para procesar los valores crudos y mostrarlos de forma estructurada y legible en el monitor serie de Arduino.
* **ESP32_Act1_Dashboard:** Incluye el archivo HTML para la interfaz gráfica de la página web y la versión del código del ESP32 configurada para enviar los datos separados por comas, permitiendo la comunicación fluida con el dashboard.

### Actividad 2: Análisis de Datos
* **Actividad 2:** Contiene el Jupyter Notebook (App) con el desarrollo del análisis y el archivo `.csv` utilizado como base de datos para la actividad.

## Tecnologías Utilizadas
* C++ (Arduino IDE para ESP32)
* HTML/CSS/JavaScript (Frontend del Dashboard)
* Python (Jupyter Notebook para análisis de datos)