import streamlit as st
import pandas as pd
import joblib
import plotly.express as px
import os

# Configuración inicial de la página
st.set_page_config(page_title="Dashboard AquaLimpia S.A.", layout="wide", page_icon="💧")

st.title("📊 Control y Monitoreo de Plantas de Tratamiento - AquaLimpia S.A.")
st.markdown("Dashboard Exploratorio de Calidad del Efluente y Cumplimiento Normativo")


# Cargar los datos procesados por analisis_aqua.py
@st.cache_data
def cargar_datos_dashboard():
    ruta_archivo = "output/data_procesada.joblib"
    if os.path.exists(ruta_archivo):
        return joblib.load(ruta_archivo)
    else:
        return None


df = cargar_datos_dashboard()

if df is not None:
    # --- BARRA LATERAL (FILTROS) ---
    st.sidebar.header("Filtros del Sistema")
    plantas_disponibles = df['planta'].unique()
    planta_seleccionada = st.sidebar.multiselect(
        "Seleccione la(s) Planta(s):",
        options=plantas_disponibles,
        default=plantas_disponibles
    )

    # Aplicar filtro y ordenar por fecha para arreglar el gráfico de líneas
    df_filtrado = df[df['planta'].isin(planta_seleccionada)].sort_values(by='fecha')

    # --- INDICADORES CLAVE (KPIs) ---
    st.markdown("### Indicadores Generales")
    kpi1, kpi2, kpi3 = st.columns(3)

    with kpi1:
        st.metric("Caudal Promedio Tratado", f"{df_filtrado['caudal_entrada'].mean():.0f} m³/día")
    with kpi2:
        st.metric("Promedio DBO Salida", f"{df_filtrado['dbo_salida'].mean():.2f} mg/L")
    with kpi3:
        pct_cumplimiento = (df_filtrado['estado_cumplimiento'] == 'Cumple').mean() * 100
        st.metric("Tasa de Cumplimiento Normativo", f"{pct_cumplimiento:.1f}%")

    st.markdown("---")

    # --- GRÁFICOS EXPLORATORIOS ---
    col_izq, col_der = st.columns(2)

    with col_izq:
        st.markdown("#### Tendencia Histórica de DBO de Salida")
        fig_linea = px.line(df_filtrado, x='fecha', y='dbo_salida', color='planta',
                            labels={'dbo_salida': 'DBO Salida (mg/L)', 'fecha': 'Fecha', 'planta': 'Planta'},
                            markers=True)
        # Línea de umbral normativo (35 mg/L)
        fig_linea.add_hline(y=35, line_dash="dash", line_color="red", annotation_text="Límite Normativo (35 mg/L)")
        st.plotly_chart(fig_linea, width="stretch")

    with col_der:
        st.markdown("#### Impacto de Carga Hidráulica en la Eficiencia")
        fig_dispersion = px.scatter(df_filtrado, x='caudal_entrada', y='eficiencia_tratamiento',
                                    color='estado_cumplimiento',
                                    color_discrete_map={"Cumple": "green", "No Cumple": "red"},
                                    labels={'caudal_entrada': 'Caudal Entrada (m³/d)',
                                            'eficiencia_tratamiento': 'Eficiencia (%)',
                                            'estado_cumplimiento': 'Estado'})
        st.plotly_chart(fig_dispersion, width="stretch")

else:
    st.error(
        "No se encontró el archivo de datos procesados. Por favor, ejecuta primero `analisis_aqua.py` para generar la carpeta `output` y el archivo `.joblib`.")