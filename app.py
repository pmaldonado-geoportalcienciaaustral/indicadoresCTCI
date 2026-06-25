import streamlit as st
import pandas as pd
import plotly.express as px

# Configuración de página institucional y minimalista
st.set_page_config(
    page_title="Indicadores CTCI Macrozona Austral", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS inyectados con tipografía moderna, limpia e institucional
st.markdown(
    """
    <style>
    /* Forzar una pila de fuentes modernas, limpias y de alta legibilidad (estilo tipográfico de interfaz moderna) */
    html, body, [data-testid="stWidgetLabel"] p, .stMarkdown p, .stSelectbox, .stTabs {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif !important;
    }
    
    /* Título principal con peso visual moderno y tracking (espaciado) levemente reducido */
    .titulo-principal {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        font-size: 32px;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: var(--text-color);
        margin-bottom: 4px;
        line-height: 1.15;
    }
    
    /* Subtítulo minimalista en alta definición tipográfica */
    .subtitulo {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        font-size: 15px;
        font-weight: 500;
        color: var(--text-color);
        opacity: 0.65;
        margin-bottom: 28px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
    
    /* Contenedores de métricas adaptativos con estética de panel analítico */
    [data-testid="stMetric"] {
        background-color: rgba(103, 150, 208, 0.06) !important; 
        padding: 16px 20px;
        border-radius: 8px;
        border-left: 4px solid #f0c042;
    }
    
    /* Ajuste de fuentes internas de las métricas */
    [data-testid="stMetricLabel"] p {
        font-family: 'Inter', -apple-system, sans-serif !important;
        font-weight: 500 !important;
        letter-spacing: -0.01em;
        color: var(--text-color) !important;
        opacity: 0.9;
    }
    
    [data-testid="stMetricValue"] {
        font-family: 'Inter', -apple-system, sans-serif !important;
        font-size: 30px !important;
        font-weight: 700 !important;
        letter-spacing: -0.03em;
        color: var(--text-color) !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Configuración estética adaptativa para gráficos de Plotly
estilo_graficos = dict(
    template="plotly",
    font=dict(family="Helvetica Neue, Helvetica, Arial, sans-serif", size=12),
    margin=dict(l=40, r=40, t=40, b=40)
)

# Función optimizada para cargar los datos en tiempo real desde Google Sheets
@st.cache_data
def load_data():
    sheet_id = "1gnYIpY0EUg_ETSYS4n2BdvFluYA-x886"
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"
    df = pd.read_csv(url)
    return df

# Inicialización de los datos
try:
    df = load_data()
except Exception as e:
    st.error("Error al conectar con la base de datos remota.")
    st.stop()

# --- SECCIÓN DE ENCABEZADO (CON LOGO INTEGRADO) ---
# Creamos dos columnas: una pequeña para el logo y una más ancha para los títulos
col_logo, col_titulo = st.columns([1, 6])

with col_logo:
    # Cargamos el archivo local que está en tu misma carpeta
    st.image("logo_CA.png", use_container_width=True)

with col_titulo:
    # Espaciador vertical mínimo mediante CSS para alinear perfectamente con el centro del logo
    st.markdown('<div style="margin-top: 5px;"></div>', unsafe_allow_html=True)
    st.markdown('<div class="titulo-principal">Indicadores CTCI Macrozona Austral</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitulo">Producción científica</div>', unsafe_allow_html=True)

# --- PANEL LATERAL ---
st.sidebar.markdown("### Filtros temporales")
df["PY"] = pd.to_numeric(df["PY"], errors='coerce').dropna().astype(int)
años = sorted(df["PY"].unique())

año_sel = st.sidebar.slider(
    "Período de publicación", 
    min_value=int(min(años)), 
    max_value=int(max(años)), 
    value=(int(min(años)), int(max(años)))
)

df_filtrado = df[(df["PY"] >= año_sel[0]) & (df["PY"] <= año_sel[1])]

# --- SECCIÓN 1: MÉTRICAS CLAVE (KPIs) ---
total_publicaciones = len(df_filtrado)

autores_series = df_filtrado["AU"].dropna().astype(str).str.split(";")
autores_planos = [autor.strip() for sublist in autores_series for autor in sublist if autor.strip()]
total_firmas = len(autores_planos)          
autores_unicos = len(set(autores_planos))    

indice_coautoria = (total_firmas / total_publicaciones) if total_publicaciones > 0 else 0
produccion_media = (total_publicaciones / autores_unicos) if autores_unicos > 0 else 0
total_citas = int(df_filtrado["TC"].fillna(0).sum())
revistas_unicas = df_filtrado["SO"].dropna().nunique()

st.markdown("##### Impacto")
fila1_col1, fila1_col2, fila1_col3 = st.columns(3)

with fila1_col1:
    st.metric(
        label="Total Publicaciones", 
        value=f"{total_publicaciones:,}".replace(",", "."),
        help="Número total de artículos científicos únicos registrados en el período seleccionado."
    )
with fila1_col2:
    st.metric(
        label="Citas Recibidas", 
        value=f"{total_citas:,}".replace(",", "."),
        help="Suma acumulada de referencias bibliográficas en relación a las publicaciones de la macrozona austral.\n\nFórmula: Σ(Citas por artículo)"
    )
with fila1_col3:
    st.metric(
        label="Revistas Indexadas", 
        value=f"{revistas_unicas:,}".replace(",", "."),
        help="Cantidad de revistas científicas únicas donde se han publicado las investigaciones del período seleccionado."
    )

st.markdown(" ") 

st.markdown("##### Colaboración científica")
fila2_col1, fila2_col2, fila2_col3 = st.columns(3)

with fila2_col1:
    st.metric(
        label="Autores Únicos", 
        value=f"{autores_unicos:,}".replace(",", "."),
        help="Número total de autores(as) o co-autores(as) que participan en, al menos, una publicación en el período seleccionado."
    )
with fila2_col2:
    st.metric(
        label="Índice de Coautoría", 
        value=f"{indice_coautoria:.2f}".replace(".", ","),
        help="Promedio de autores(as) o co-autores(as) por publication. Mide el grado de asociatividad y colaboración científica.\n\nFórmula: Total de autores(as) / Total de publicaciones"
    )
with fila2_col3:
    st.metric(
        label="Productividad Científica Media", 
        value=f"{produccion_media:.2f}".replace(".", ","),
        help="Promedio de publicaciones generadas por cada investigador/a en el período seleccionado.\n\nFórmula: Total de publicaciones / Cantidad de autores(as)"
    )

st.markdown("---")

# --- SECCIÓN 2: PESTAÑAS DE ANÁLISIS ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Publicaciones", 
    "Autores(as)", 
    "Análisis temático", 
    "Afiliaciones", 
    "Repositorio institucional"
])

with tab1:
    st.markdown("### Producción científica anual")
    pub_por_año = df_filtrado["PY"].value_counts().sort_index().reset_index()
    pub_por_año.columns = ["Año", "Cantidad"]
    
    fig_año = px.bar(
        pub_por_año, 
        x="Año", 
        y="Cantidad",
        labels={"Año": "Año", "Cantidad": "Número de publicaciones"},
        color_discrete_sequence=["#6796d0"]  # Azul claro/medio de contraste
    )
    fig_año.update_layout(**estilo_graficos)
    st.plotly_chart(fig_año, use_container_width=True)

with tab2:
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown("### Top 10 Revistas Principales")
        top_so = df_filtrado["SO"].dropna().value_counts().head(10).reset_index()
        top_so.columns = ["Revista", "Artículos"]
        
        fig_so = px.bar(
            top_so, 
            x="Artículos", 
            y="Revista", 
            orientation="h",
            color_discrete_sequence=["#abd595"]
        )
        fig_so.update_layout(**estilo_graficos)
        fig_so.update_yaxes(autorange="reversed")
        st.plotly_chart(fig_so, use_container_width=True)
        
    with col_b:
        st.markdown("### Top 10 Autores por Frecuencia")
        
        # Procesamiento utilizando el campo AF (Nombres completos) separado por punto y coma
        autores_series = df_filtrado["AF"].dropna().astype(str).str.split(";")
        autores_planos = [autor.strip() for sublist in autores_series for autor in sublist if autor.strip()]
        
        # Crear DataFrame con el conteo individualizado por nombre completo
        df_autores_conteo = pd.Series(autores_planos).value_counts().head(10).reset_index()
        df_autores_conteo.columns = ["Autor", "Publicaciones Totales"]
        
        fig_au = px.bar(
            df_autores_conteo, 
            x="Publicaciones Totales", 
            y="Autor", 
            orientation="h",
            color_discrete_sequence=["#abd595"]
        )
        fig_au.update_layout(**estilo_graficos)
        fig_au.update_yaxes(autorange="reversed")
        st.plotly_chart(fig_au, use_container_width=True)

    # --- NUEVA FILA COMPLEMENTARIA PARA EL PRIMER AUTOR ---
    st.markdown("---")
    st.markdown("### Análisis de Liderazgo Investigativo")
    col_c, col_d = st.columns([2, 1]) # Diseño formal con espacio limpio a la derecha
    
    with col_c:
        st.markdown("#### Top 10 Primeros Autores (Líderes de Publicación)")
        
        # Extraer el primer nombre completo antes del primer punto y coma del campo AF
        primer_autor = df_filtrado["AF"].dropna().astype(str).apply(lambda x: x.split(";")[0].strip())
        
        df_primer_autor = primer_autor.value_counts().head(10).reset_index()
        df_primer_autor.columns = ["Primer Autor", "Artículos como Principal"]
        
        fig_primer_au = px.bar(
            df_primer_autor,
            x="Artículos como Principal",
            y="Primer Autor",
            orientation="h",
            color_discrete_sequence=["#6796d0"] # Azul de contraste para diferenciar la métrica
        )
        fig_primer_au.update_layout(**estilo_graficos)
        fig_primer_au.update_yaxes(autorange="reversed")
        st.plotly_chart(fig_primer_au, use_container_width=True)

with tab3:
    st.markdown("### Análisis Temático y Tendencias de Investigación")
    
    # Supongamos que la columna se llama "DE" (Author Keywords). Cambiar si es "Keywords", etc.
    columna_kw = "DE" 
    
    if columna_kw in df_filtrado.columns:
        # 1. Procesamiento y limpieza de Palabras Clave (vienen separadas por punto y coma ';')
        kw_series = df_filtrado[columna_kw].dropna().astype(str).str.lower().str.split(";")
        kw_planas = [kw.strip().title() for sublist in kw_series for kw in sublist if kw.strip()]
        
        col_izq, col_der = st.columns([1, 1])
        
        with col_izq:
            st.markdown("#### Top 20 Palabras Clave más Frecuentes")
            df_kw = pd.Series(kw_planas).value_counts().head(20).reset_index()
            df_kw.columns = ["Palabra Clave", "Frecuencia"]
            
            fig_kw = px.bar(
                df_kw,
                x="Frecuencia",
                y="Palabra Clave",
                orientation="h",
                color_discrete_sequence=["#f0c042"] # Usamos el dorado de contraste
            )
            fig_kw.update_layout(**estilo_graficos)
            fig_kw.update_yaxes(autorange="reversed")
            st.plotly_chart(fig_kw, use_container_width=True)
            
        with col_der:
            st.markdown("#### Buscador de Publicaciones por Concepto")
            
            # Obtener lista única de palabras clave para el buscador, ordenadas alfabéticamente
            kw_unicas = sorted(list(set(kw_planas)))
            
            conceptos_seleccionados = st.multiselect(
                "Selecciona uno o más conceptos para filtrar el catálogo:",
                options=kw_unicas,
                placeholder="Escribe para buscar... (ej. Climate Change)"
            )
            
            if conceptos_seleccionados:
                # Filtrar el dataframe si el texto de la columna contiene alguno de los conceptos seleccionados
                conceptos_minusculas = [c.lower() for c in conceptos_seleccionados]
                
                regex_busqueda = "|".join(conceptos_minusculas)
                df_resultados = df_filtrado[df_filtrado[columna_kw].fillna("").str.lower().str.contains(regex_busqueda)]
                
                st.success(f"Se encontraron **{len(df_resultados)}** publicaciones asociadas.")
                
                # Desplegar los resultados en un formato compacto y elegante
                for _, fila in df_resultados.head(10).iterrows():
                    st.markdown(f"**📖 {fila['TI']}**")
                    
                    # Extraer el DOI si existe en la columna 'DI'
                    doi_texto = ""
                    if "DI" in fila and pd.notna(fila["DI"]) and str(fila["DI"]).strip() != "":
                        doi_valor = str(fila["DI"]).strip()
                        # Construir el enlace internacional estándar de resolución de DOI
                        doi_texto = f" | **DOI:** [{doi_valor}](https://doi.org/{doi_valor})"
                    
                    # Imprimir la línea de metadatos incluyendo el DOI dinámico
                    st.markdown(f"*Autores:* {fila['AF']} | *Año:* {int(fila['PY'])} | *Revista:* {fila['SO']}{doi_texto}")
                    st.markdown("---")
                
                if len(df_resultados) > 10:
                    st.info("Mostrando los primeros 10 resultados. Puedes revisar el catálogo completo en la pestaña 'Repositorio Institucional'.")
            else:
                st.info("Selecciona conceptos en la barra de búsqueda de arriba para explorar los artículos vinculados.")

with tab4:
    st.markdown("### Análisis de Afiliaciones e Instituciones")
    
    # Campo estándar de afiliaciones institucionales (cambiar si tu columna se llama distinto)
    columna_afiliacion = "C1" 
    
    if columna_afiliacion in df_filtrado.columns:
        # 1. Procesamiento y extracción de afiliaciones
        # Limpiamos las celdas, separamos por punto y coma y extraemos los nombres limpios
        inst_series = df_filtrado[columna_afiliacion].dropna().astype(str).str.split(";")
        inst_planas = [inst.strip() for sublist in inst_series for inst in sublist if inst.strip()]
        
        # Opcional: Lógica común para limpiar direcciones largas y quedarse solo con el nombre de la institución (ej. antes de la primera coma)
        inst_limpias = [inst.split(",")[0].strip() for inst in inst_planas]
        
        col_inst_izq, col_inst_der = st.columns([1, 1])
        
        with col_inst_izq:
            st.markdown("#### Top 10 Instituciones con Mayor Producción")
            df_inst = pd.Series(inst_limpias).value_counts().head(10).reset_index()
            df_inst.columns = ["Institución / Organización", "Publicaciones Colaborativas"]
            
            fig_inst = px.bar(
                df_inst,
                x="Publicaciones Colaborativas",
                y="Institución / Organización",
                orientation="h",
                color_discrete_sequence=["#6796d0"] # Usamos el azul corporativo
            )
            fig_inst.update_layout(**estilo_graficos)
            fig_inst.update_yaxes(autorange="reversed")
            st.plotly_chart(fig_inst, use_container_width=True)
            
        with col_inst_der:
            st.markdown("#### Explorador de Publicaciones por Institución")
            
            # Obtener lista única de instituciones para el menú desplegable ordenadas alfabéticamente
            inst_unicas = sorted(list(set(inst_limpias)))
            
            institucion_seleccionada = st.selectbox(
                "Selecciona una institución para revisar su portafolio:",
                options=inst_unicas,
                index=None,
                placeholder="Selecciona o escribe una organización..."
            )
            
            if institucion_seleccionada:
                # Filtrar si la columna original contiene el nombre de la institución seleccionada
                df_res_inst = df_filtrado[df_filtrado[columna_afiliacion].fillna("").str.contains(institucion_seleccionada, case=False)]
                
                st.success(f"Se encontraron **{len(df_res_inst)}** publicaciones vinculadas a la **{institucion_seleccionada}**.")
                
                # Desplegar las tarjetas usando código HTML inyectado para usar un ícono de líneas puro y formal
                for _, fila in df_res_inst.head(10).iterrows():
                    # Formatear el DOI si existe
                    doi_texto = ""
                    if "DI" in fila and pd.notna(fila["DI"]) and str(fila["DI"]).strip() != "":
                        doi_valor = str(fila["DI"]).strip()
                        doi_texto = f" | **DOI:** [{doi_valor}](https://doi.org/{doi_valor})"
                        
                    # Contenedor con ícono de líneas minimalista simulado mediante CSS (SVG puro)
                    st.markdown(
                        f"""
                        <div style="display: flex; align-items: flex-start; margin-bottom: 12px; padding: 4px 0;">
                            <div style="margin-right: 12px; margin-top: 4px; min-width: 18px;">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color: var(--text-color); opacity: 0.7;">
                                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                                    <polyline points="14 2 14 8 20 8"></polyline>
                                    <line x1="16" y1="13" x2="8" y2="13"></line>
                                    <line x1="16" y1="17" x2="8" y2="17"></line>
                                    <polyline points="10 9 9 9 8 9"></polyline>
                                </svg>
                            </div>
                            <div>
                                <span style="font-weight: 700; font-size: 15px; color: var(--text-color);">{fila['TI']}</span>
                            </div>
                        </div>
                        """, 
                        unsafe_allow_html=True
                    )
                    # Imprimir los metadatos institucionales complementarios debajo del título
                    st.markdown(f"*Autores:* {fila['AF']} | *Año:* {int(fila['PY'])} | *Revista:* {fila['SO']}{doi_texto}")
                    st.markdown('<div style="margin-top: -10px; margin-bottom: 15px;"><hr style="margin: 10px 0; opacity: 0.15;"/></div>', unsafe_allow_html=True)
                
                if len(df_res_inst) > 10:
                    st.info("Mostrando los primeros 10 resultados académicos. Puedes revisar el catálogo completo en la pestaña 'Repositorio institucional'.")
            else:
                st.info("Selecciona una institución del menú superior para desglosar sus artículos correspondientes.")
    else:
        st.warning(f"No se encontró la columna '{columna_afiliacion}' en la base de datos para mapear las afiliaciones.")





with tab5:
    st.markdown("### Catálogo General de Documentos")
    columnas_tabla = ["TI", "AU", "PY", "SO", "TC"]
    df_tabla = df_filtrado[columnas_tabla].fillna({"TC": 0})
    df_tabla.columns = ["Título", "Autor(es)", "Año", "Revista / Fuente", "Citas"]
    
    st.dataframe(
        df_tabla, 
        use_container_width=True,
        hide_index=True
    )