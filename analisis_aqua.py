import os
import numpy as np
import pandas as pd
import scipy.stats as stats
import joblib


def generar_datos_simulados():
    """Simula el dataset oficial para propósitos de demostración si el archivo local no existe."""
    np.random.seed(42)
    fechas = pd.date_range(start="2026-01-01", periods=100, freq="D")
    plantas = ["Planta Norte", "Planta Sur", "Planta Centro"]

    data = {
        "fecha_registro": np.random.choice(fechas, 100),
        "planta": np.random.choice(plantas, 100),
        "caudal_entrada_m3_d": np.random.uniform(500, 2500, 100),
        "dbo_entrada_mg_l": np.random.uniform(150, 400, 100),
        "dbo_salida_mg_l": np.random.uniform(10, 45, 100),
        "energia_aeracion_kwh": np.random.uniform(1200, 3500, 100),
        "lodos_generados_kg_d": np.random.uniform(10, 50, 100)
    }
    df = pd.DataFrame(data)
    df.to_excel("dataset_set_A_aguas_residuales.xlsx", index=False)
    print("Dataset simulado generado con éxito.")


def cargar_y_limpiar_datos(filepath):
    """Carga el dataset y realiza transformaciones iniciales de calidad."""
    if not os.path.exists(filepath):
        print(f"El archivo {filepath} no existe. Generando datos de prueba...")
        generar_datos_simulados()

    df = pd.read_excel(filepath)

    # 1. Normalizar texto: pasar a minúsculas y quitar espacios en los extremos
    df.columns = df.columns.str.strip().str.lower()

    # 2. Diccionario de mapeo: Vincula los nombres EXACTOS del Excel con el script
    mapeo_columnas = {
        'fecha_registro': 'fecha',
        'planta': 'planta',
        'caudal_entrada_m3_d': 'caudal_entrada',
        'dbo_entrada_mg_l': 'dbo_entrada',
        'dbo_salida_mg_l': 'dbo_salida',
        'energia_aeracion_kwh': 'energia_aireacion',
        'lodos_generados_kg_d': 'lodos_generados'
    }

    # Renombrar las columnas
    df = df.rename(columns=mapeo_columnas)

    print("\n[INFO] Nombres de columnas mapeados correctamente para el análisis:")
    print(df.columns.tolist())
    print("-" * 50)

    # 3. Conversión de tipos segura
    df['fecha'] = pd.to_datetime(df['fecha'])

    # Calcular Eficiencia del Tratamiento usando NumPy
    df['eficiencia_tratamiento'] = (df['dbo_entrada'] - df['dbo_salida']) / df['dbo_entrada'] * 100

    # Evaluar estado de cumplimiento normativo (Umbral Máximo DBO Salida = 35 mg/L)
    df['estado_cumplimiento'] = np.where(df['dbo_salida'] <= 35, 'Cumple', 'No Cumple')

    return df


def realizar_analisis_estadistico(df):
    """Diagnóstico estadístico utilizando SciPy."""
    print("--- ANÁLISIS DE CORRELACIÓN DE SPEARMAN (Caudal vs DBO Salida) ---")
    coef, p_val = stats.spearmanr(df['caudal_entrada'], df['dbo_salida'])
    print(f"Coeficiente de Correlación: {coef:.4f}")
    print(f"P-Valor: {p_val:.4e}")
    if p_val < 0.05:
        print("Resultado: Existe una relación estadísticamente significativa.")
    else:
        print("Resultado: No se detecta una relación lineal o monótona directa.")
    print("-" * 65)


def exportar_reportes_areas(df, output_dir="output"):
    """Genera y guarda los reportes específicos por áreas solicitadas."""
    os.makedirs(output_dir, exist_ok=True)

    # 1. Reporte para el Área de Operaciones
    cols_operaciones = ['fecha', 'planta', 'caudal_entrada', 'dbo_entrada', 'dbo_salida', 'energia_aireacion',
                        'lodos_generados']

    # Filtrar solo por las columnas que realmente existen (prevención de errores)
    cols_op_existentes = [col for col in cols_operaciones if col in df.columns]
    df_operaciones = df[cols_op_existentes].copy()
    df_operaciones.to_csv(f"{output_dir}/reporte_operaciones.csv", index=False, sep=";")

    # 2. Reporte para el Área de Gestión Ambiental
    cols_ambiental = ['fecha', 'planta', 'dbo_salida', 'estado_cumplimiento']

    cols_amb_existentes = [col for col in cols_ambiental if col in df.columns]
    df_ambiental = df[cols_amb_existentes].copy()
    df_ambiental.to_csv(f"{output_dir}/reporte_gestion_ambiental.csv", index=False, sep=";")

    # Persistencia eficiente del DataFrame limpio usando Joblib
    joblib.dump(df, f"{output_dir}/data_procesada.joblib")
    print(f"Archivos de salida (CSVs y Joblib) generados exitosamente en la carpeta '{output_dir}'.")


if __name__ == "__main__":
    archivo_datos = "dataset_set_A_aguas_residuales.xlsx"
    df_limpio = cargar_y_limpiar_datos(archivo_datos)
    realizar_analisis_estadistico(df_limpio)
    exportar_reportes_areas(df_limpio)