"""La pantalla para probar requisitos. Se abre con streamlit run app.py"""
import joblib
import pandas as pd
import streamlit as st

import texto  # el modelo guardado necesita estas funciones

st.title("Clasificador de requisitos de software")
st.write("Escribe un requisito **en inglés**, ya que el modelo se entrenó con requisitos en ese idioma.")


@st.cache_resource
def cargar():
    return joblib.load("modelos.joblib")


modelos = cargar()
# empieza en Random Forest porque ganó en validación
nombre = st.selectbox("Clasificador", list(modelos), index=1)
requisito = st.text_area("Requisito", placeholder="The system shall encrypt all user passwords.")

if st.button("Clasificar"):
    modelo = modelos[nombre]
    if not requisito.strip():
        st.warning("Escribe un requisito.")
    elif modelo.named_steps["bow"].transform([requisito]).nnz == 0:
        st.warning("Ninguna palabra del texto está en el vocabulario del modelo.")
    else:
        probabilidades = modelo.predict_proba([requisito])[0]
        tabla = pd.DataFrame({"Categoría": modelo.classes_, "Probabilidad": probabilidades})
        st.success(f"Categoría: {modelo.predict([requisito])[0]}")
        st.bar_chart(tabla, x="Categoría", y="Probabilidad")
