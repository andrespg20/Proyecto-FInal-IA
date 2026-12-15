# Proyectos finales de Inteligencia Artificial

Andrés Pérez García, Ingeniería de Software, Universidad Veracruzana.

Primero instala lo necesario:

    pip install -r requirements.txt

## Neuroevolución

Un dinosaurio que aprende a saltar obstáculos con una red 3-4-1, optimizada con algoritmo genético y enjambre de partículas.

    cd neuroevolucion
    python entrenar.py              # 5 ejecuciones de GA y 5 de PSO
    python evaluar.py               # antes y después en escenarios nuevos
    python ajuste_ga.py             # pruebas de cruce y mutación
    python demo.py antes            # red sin entrenar
    python demo.py despues          # red entrenada con GA
    python demo.py despues pso      # red entrenada con PSO
    python demo.py entrenamiento    # avance por generaciones

Los parámetros de las mejores redes están en `resultados/mejor_ga.json` y `resultados/mejor_pso.json`, en el campo `theta`.

## Clasificación de requisitos

Clasifica requisitos en inglés en funcional, seguridad, rendimiento o usabilidad.

    cd clasificacion
    python experimentos.py          # datos, 54 configuraciones, evaluación y modelos
    streamlit run app.py            # interfaz

`experimentos.ipynb` es el mismo proceso para Google Colab. Los datos están en `clasificacion/datos` y vienen de
https://www.kaggle.com/datasets/iamsouvik/software-requirements-dataset
