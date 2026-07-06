import streamlit as st
import pandas as pd
import requests
import os
from dotenv import load_dotenv

# 1. Configuración visual de la página web
st.set_page_config(page_title="Dashboard del Negocio", page_icon="📊", layout="wide")

# 2. Cargar las credenciales seguras
load_dotenv()
NOTION_TOKEN = os.getenv("NOTION_TOKEN")
DATABASE_ID = os.getenv("NOTION_DATABASE_ID")

st.title("📊 Panel Analítico de Cotizaciones")
st.markdown("---")

# 3. Función para extraer los datos desde la API de Notion
def obtener_datos_notion():
    # El endpoint para "leer" una base de datos entera
    url = f"https://api.notion.com/v1/databases/{DATABASE_ID}/query"
    
    headers = {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"
    }
    
    # Hacemos la petición a Notion
    respuesta = requests.post(url, headers=headers)
    
    if respuesta.status_code != 200:
        st.error(f"Error de conexión con Notion: {respuesta.text}")
        return []

    resultados = respuesta.json().get("results", [])
    datos_extraidos = []

    # 4. Limpieza del JSON anidado que devuelve Notion
    for item in resultados:
        propiedades = item.get("properties", {})
        
        # Extraemos la Categoría (ajustado al tipo "rich_text" que usamos en la inserción)
        try:
            categoria_lista = propiedades.get("Categoría", {}).get("rich_text", [])
            categoria = categoria_lista[0].get("text", {}).get("content", "Sin categoría") if categoria_lista else "Sin categoría"
        except Exception:
            categoria = "Error al leer"
            
        # Añadimos el registro limpio a nuestra lista
        datos_extraidos.append({
            "Categoría": categoria,
            "Interacciones": 1 # Contador base para sumar
        })
        
    return datos_extraidos

# 5. Ejecutar la extracción y renderizar la interfaz
datos_crudos = obtener_datos_notion()

if datos_crudos:
    # Transformamos la lista en un DataFrame de Pandas para analizarla fácilmente
    df = pd.DataFrame(datos_crudos)
    
    # Agrupamos los datos para saber cuántos pedidos hay por cada categoría
    df_agrupado = df.groupby("Categoría").count().reset_index()
    
    # --- CONSTRUCCIÓN DE LA UI ---
    
    # Fila superior: KPIs (Métricas clave)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total de Cotizaciones Históricas", value=len(df))
    with col2:
        # Buscamos la categoría con el valor máximo
        top_cat = df_agrupado.loc[df_agrupado['Interacciones'].idxmax()]['Categoría']
        st.metric(label="Categoría Más Cotizada", value=top_cat)
    with col3:
        st.metric(label="Estado del Sistema", value="Conectado a Notion 🟢")
        
    st.markdown("### Tendencia de Demanda por Categoría")
    
    # Fila inferior: Gráfico interactivo nativo de Streamlit
    st.bar_chart(data=df_agrupado, x="Categoría", y="Interacciones", color="#ffaa00", use_container_width=True)
    
else:
    st.info("Aún no hay datos en la base de datos de Notion para analizar.")
