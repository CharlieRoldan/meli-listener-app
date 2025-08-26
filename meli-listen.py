import streamlit as st

# --- Configuración general ---
st.set_page_config(
    page_title="MELI LISTENER",
    page_icon="🟡",
    layout="wide"
)

# --- Encabezado ---
st.title("🟡 MELI LISTENER")
st.caption("Market signals, fast.")

# --- Menú lateral ---
menu = st.sidebar.radio("Navegación", ["📊 Dashboard", "ℹ️ Acerca de"])

# --- Dashboard ---
if menu == "📊 Dashboard":
    st.header("Dashboard de Señales")
    st.write("🔍 Usa este buscador para simular consulta de productos en MercadoLibre.")
    
    query = st.text_input("Producto a buscar", placeholder="ej. iPhone, bicicleta, notebook")
    if st.button("Buscar"):
        if not query.strip():
            st.warning("Por favor, escribí un término de búsqueda.")
        else:
            st.success(f"Simulación: mostraríamos resultados para **{query}**")
            # Aquí después enchufamos la API real de ML
            st.write({
                "ejemplo_resultado": [
                    {"titulo": f"{query} Genérico 1", "precio": "$100.000"},
                    {"titulo": f"{query} Genérico 2", "precio": "$150.000"},
                ]
            })

# --- Acerca de ---
elif menu == "ℹ️ Acerca de":
    st.header("¿Qué es MELI LISTENER?")
    st.write("""
    **MELI LISTENER** es un sistema en desarrollo para escuchar señales de mercado en tiempo real
    dentro de Mercado Libre Argentina.  
    La idea: detectar oferta, demanda y momentum de productos y categorías.  

    Próximos pasos:
    - Conexión a la API pública de MercadoLibre.
    - Incorporación de métricas de velocidad de publicación.
    - Posibilidad de usar OAuth para acceder al top de más vendidos.
    """)
    st.info("Creado por Charlie • 2025")