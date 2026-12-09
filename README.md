# IBM-HR-Analytics-Employee-Attrition-Performance.
Análisis de datos del dataset IBM HR Analytics Employee Attrition &amp; Performance.

## Descripción del proyecto

Este proyecto presenta un panel interactivo desarrollado con Streamlit que traslada el análisis exploratorio de datos (EDA) sobre rotación laboral, remuneración y condiciones de trabajo a una aplicación web en línea. Permite filtrar la información por cargo (JobRole), rango de ingreso mensual (MonthlyIncome) y años totales de experiencia laboral (TotalWorkingYears) para observar en tiempo real métricas clave, tablas de registros, visualizaciones exploratorias, validación estadística de diferencias salariales y una narrativa orientada a la toma de decisiones.

El análisis utiliza el conjunto de datos **IBM HR Analytics Employee Attrition & Performance** (`WA_Fn-UseC_-HR-Employee-Attrition.csv`), compuesto por 1.470 registros de empleados con variables salariales, de jerarquía, de trayectoria y de satisfacción laboral. Se eligió este conjunto de datos porque permite examinar de forma práctica cómo se relacionan la compensación, el nivel de cargo, la distancia al lugar de trabajo, los viajes de negocio y las horas extra con la permanencia o salida del personal.

Al publicarse en la web mediante Streamlit Community Cloud, el tablero facilita que cualquier persona explore distintos perfiles laborales de manera interactiva sin necesidad de configurar un entorno local ni ejecutar código manualmente.

## Captura de pantalla

<img width="1365" height="603" alt="image" src="https://github.com/user-attachments/assets/82e94d3d-8e53-407e-8fae-00b191faa65f" />


## Enlace al dashboard en línea

Acceso directamente a la aplicación publicada en Streamlit Community Cloud:
https://ibm-hr-analytics-tarea4comunicacionderesultados.streamlit.app

## Hallazgos principales del EDA

* **Salarios y rotación:** Quienes dejan la organización presentan un ingreso mensual promedio inferior al de quienes permanecen ($4,787.09 frente a $6,832.74 en el conjunto general), y las salidas se concentran en los niveles jerárquicos y salariales más bajos.
* **Relación entre nivel de cargo, ingreso y experiencia laboral:** El ingreso mensual aumenta junto con el nivel del cargo, los años totales de experiencia y la antigüedad en la empresa —con variaciones según rol, desempeño o jornada—, concentrándose las salidas principalmente en los niveles jerárquicos iniciales e intermedios (1 a 3).
* **Frecuencia de viajes de negocios:** La mayoría de los empleados realiza viajes laborales de forma ocasional (*Viaja Raramente*), seguida por grupos de movilidad frecuente y sin viajes.
* **Satisfacción laboral y distancia al hogar:** La distancia al trabajo no genera diferencias drásticas por sí sola en la satisfacción laboral, pero las personas que permanecen suelen concentrarse en niveles de satisfacción más altos (3 y 4) que quienes rotan.
* **Jornadas adicionales y trayectoria:** Las horas extra aparecen en distintos tramos de experiencia total y antigüedad en la empresa, lo que exige vigilar cargas de trabajo sostenidas en puestos sensibles.

## Instrucciones de uso y ejecución en línea

Sigue estos pasos para utilizar y explorar el dashboard directamente en línea:

1. **Abre el enlace del dashboard:** Ingresa a la aplicación publicada en Streamlit Community Cloud https://ibm-hr-analytics-tarea4comunicacionderesultados.streamlit.app/ desde tu navegador web.
2. **Despliega o ubica el panel lateral (*sidebar*):** En pantallas de escritorio se muestra a la izquierda; en dispositivos móviles o pantallas estrechas, ábrelo desde el botón de flecha (`>`) en la esquina superior izquierda.
3. **Filtra por cargo (`JobRole`):** Selecciona `"Todos"` para ver la totalidad de los registros disponibles o elige un cargo específico en el menú desplegable.
4. **Ajusta el rango de ingreso mensual (`MonthlyIncome`):** Desliza los controles del *slider* para delimitar el ingreso mensual mínimo y máximo en USD que deseas analizar.
5. **Ajusta los años totales de experiencia laboral (TotalWorkingYears):** Desliza los controles del slider correspondiente para acotar el rango mínimo y máximo de experiencia acumulada en años que deseas explorar.
6. **Revisa los resultados actualizados en tiempo real:** Observa cómo cambian automáticamente las métricas de resumen, la tabla filtrable de datos, los cuatro gráficos exploratorios, la validación estadística y la narrativa ejecutiva según los filtros activos.

## Autoría y datos académicos

* **Estudiante:** Carlos Albeiro Pérez Torres
* **Curso:** Analítica de Datos / Ciencia de Datos (Tarea 4)
* **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD) — CEAD Soatá
* **Fecha:** 8 de diciembre de 2026
