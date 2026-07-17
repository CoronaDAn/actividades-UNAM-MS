# Librerías para la interfaz, procesamiento de datos, gráficas y filtrado
import streamlit as st
import pandas as pd
import numpy as np
from plotly.subplots import make_subplots
import plotly.graph_objects as go
import plotly.express as px
from scipy.signal import butter, filtfilt
from PIL import Image


# ==========================================
# 1. CONFIGURACIÓN DE LA PÁGINA
# ==========================================

# Configuración general de la aplicación web
st.set_page_config(
    page_title="DAQ Telemetry - UNAM Motorsport",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Colores utilizados en la interfaz
COLOR_FONDO = "#0A0F18"
COLOR_PAPEL = "#111827"
COLOR_TEXTO = "#F3F4F6"
COLOR_AZUL = "#002454"
COLOR_ORO = "#D59F0F"
COLOR_FRENO = "#EF4444"
COLOR_ACEL = "#10B981"

# Aplicar estilos personalizados a la página
st.markdown(f"""
    <style>
    .stApp {{ background-color: {COLOR_FONDO}; color: {COLOR_TEXTO}; }}
    header {{ visibility: hidden; }}
    div[data-testid="metric-container"] {{
        background-color: {COLOR_PAPEL};
        border: 1px solid #1F2937;
        padding: 15px;
        border-radius: 8px;
    }}
    </style>
    """, unsafe_allow_html=True)


# Crear el encabezado con el título y el logotipo
col1, col2 = st.columns([4, 1])

with col1:
    st.title("Centro de Control de Telemetría")
    st.markdown(
        f"**<span style='color:{COLOR_ORO}'>UNAM Motorsport</span> "
        "| Sistema de Validación de Plausibilidad APPS**",
        unsafe_allow_html=True
    )

with col2:
    try:
        # Cargar el logotipo desde la carpeta del proyecto
        logo = Image.open("MS.png")
        st.image(logo, width=150)
    except:
        # Mostrar un aviso si no se encuentra la imagen
        st.write("[Asegúrate de que 'MS.png' esté en la misma carpeta]")

st.divider()


# ==========================================
# 2. PROCESAMIENTO DE DATOS
# ==========================================

# Guardar en memoria el resultado para evitar procesar el archivo
# nuevamente cada vez que se actualiza la página
@st.cache_data
def load_and_process_data():

    # Leer los datos de telemetría
    df = pd.read_csv('data.csv')

    # Reconstruir el tiempo con una frecuencia de muestreo de 100 Hz
    fs = 100
    df['Time_s'] = df.index * (1 / fs)

    # Filtro Butterworth pasa-bajas sin retraso temporal
    def zero_phase_filter(data, cutoff_freq, fs, order=4):
        nyq = 0.5 * fs
        normal_cutoff = cutoff_freq / nyq
        b, a = butter(
            order,
            normal_cutoff,
            btype='low',
            analog=False
        )
        return filtfilt(b, a, data)

    # Filtrar las aceleraciones para reducir el ruido
    df['accel_x_filt'] = zero_phase_filter(
        df['accel_x'], 5.0, fs
    )

    df['accel_y_filt'] = zero_phase_filter(
        df['accel_y'], 5.0, fs
    )

    # Calcular la magnitud total de la fuerza G
    df['G_mag_filt'] = np.sqrt(
        df['accel_x_filt']**2 +
        df['accel_y_filt']**2
    )

    # Umbrales para detectar acelerador y freno presionados al mismo tiempo
    THROTTLE_THRESHOLD = 85.0
    BRAKE_THRESHOLD = 85.0

    # Detectar muestras donde ambos valores superan el 85 %
    df["Error_Instantaneo"] = (
        (df["throttle"] >= THROTTLE_THRESHOLD) &
        (df["brake_pressure"] >= BRAKE_THRESHOLD)
    )

    # Variables de la máquina de estados
    estado = "NORMAL"
    tiempo_error = 0.0
    dt = 1 / fs
    TIEMPO_REGLA = 0.100
    plausibilidad = []

    # Confirmar la falla solamente cuando permanece activa por 100 ms
    for error in df["Error_Instantaneo"]:

        if estado == "NORMAL":
            if error:
                estado = "TEMPORIZANDO"
                tiempo_error = dt

            plausibilidad.append(False)

        elif estado == "TEMPORIZANDO":
            if error:
                tiempo_error += dt

                if tiempo_error >= TIEMPO_REGLA:
                    estado = "FALLA_CONFIRMADA"
                    plausibilidad.append(True)
                else:
                    plausibilidad.append(False)

            else:
                estado = "NORMAL"
                tiempo_error = 0.0
                plausibilidad.append(False)

        elif estado == "FALLA_CONFIRMADA":
            if error:
                plausibilidad.append(True)

            else:
                estado = "NORMAL"
                tiempo_error = 0.0
                plausibilidad.append(False)

    # Guardar el resultado de la validación
    df["Anomalia_Plausibilidad"] = plausibilidad

    # Convertir el estado booleano a 0 y 1 para graficarlo
    df['Estado_Logico'] = (
        df['Anomalia_Plausibilidad'].astype(int)
    )

    return df


# Cargar y procesar la telemetría
df = load_and_process_data()


# ==========================================
# 3. CONSTRUCCIÓN DEL DASHBOARD
# ==========================================

# Crear un dashboard con cuatro gráficas distribuidas en tres filas
fig_dash = make_subplots(
    rows=3,
    cols=2,
    shared_xaxes=False,
    vertical_spacing=0.18,
    horizontal_spacing=0.08,
    specs=[
        [{"colspan": 2}, None],
        [{"colspan": 2}, None],
        [{"type": "xy"}, {"type": "xy"}]
    ],
    subplot_titles=(
        "Señales APPS y Freno (Umbral 85%)",
        "Estado Lógico del Microcontrolador",
        "Diagrama G-G (Círculo de Tracción)",
        "Perfil de Velocidad"
    )
)


# Gráfica de acelerador y presión de freno
fig_dash.add_trace(
    go.Scattergl(
        x=df['Timestamp'],
        y=df['throttle'],
        mode='lines',
        name='Acelerador (%)',
        line=dict(color=COLOR_ACEL, width=2)
    ),
    row=1,
    col=1
)

fig_dash.add_trace(
    go.Scattergl(
        x=df['Timestamp'],
        y=df['brake_pressure'],
        mode='lines',
        name='Presión Freno',
        line=dict(color=COLOR_FRENO, width=2)
    ),
    row=1,
    col=1
)

# Línea de referencia del umbral de activación
fig_dash.add_hline(
    y=85,
    line_dash="dash",
    line_color=COLOR_ORO,
    row=1,
    col=1
)


# Gráfica digital del estado del sistema
fig_dash.add_trace(
    go.Scattergl(
        x=df['Timestamp'],
        y=df['Estado_Logico'],
        mode='lines',
        name='Estado (0/1)',
        line=dict(
            color=COLOR_ORO,
            width=2,
            shape='hv'
        )
    ),
    row=2,
    col=1
)


# Buscar las muestras con una falla confirmada
anomalias = df[df['Anomalia_Plausibilidad']]

# Aplicar un zoom de cinco segundos antes y después de la primera falla
if not anomalias.empty:
    t_falla = anomalias.iloc[0]['Timestamp']
    rango_x = [t_falla - 5, t_falla + 5]

    fig_dash.update_xaxes(
        range=rango_x,
        row=1,
        col=1
    )

    fig_dash.update_xaxes(
        range=rango_x,
        row=2,
        col=1
    )

# Ajustar la escala para mostrar claramente los estados 0 y 1
fig_dash.update_yaxes(
    range=[-0.2, 1.2],
    tickvals=[0, 1],
    row=2,
    col=1
)


# ==========================================
# DIAGRAMA G-G Y PERFIL DE VELOCIDAD
# ==========================================

# Representar la relación entre la aceleración lateral y longitudinal
fig_dash.add_trace(
    go.Scattergl(
        x=df['accel_x_filt'],
        y=df['accel_y_filt'],
        mode='markers',
        name='Fuerzas G',
        marker=dict(
            color=df['G_mag_filt'],
            colorscale='Plasma',
            size=4,
            opacity=0.7,
            showscale=True,
            colorbar=dict(
                title=dict(
                    text="Magnitud G",
                    side='top',
                    font=dict(
                        color=COLOR_TEXTO,
                        size=11
                    )
                ),
                orientation='h',
                thickness=12,
                len=0.4,
                x=0.22,
                xanchor='center',
                y=-0.18,
                yanchor='top',
                tickfont=dict(
                    color=COLOR_TEXTO,
                    size=10
                )
            )
        )
    ),
    row=3,
    col=1
)

# Líneas que representan el centro ideal del sensor
fig_dash.add_vline(
    x=0,
    line_dash="dash",
    line_color="#4B5563",
    row=3,
    col=1
)

fig_dash.add_hline(
    y=0,
    line_dash="dash",
    line_color="#4B5563",
    row=3,
    col=1
)

# Mantener la misma proporción en ambos ejes del diagrama G-G
fig_dash.update_yaxes(
    scaleanchor="x3",
    scaleratio=1,
    row=3,
    col=1
)


# Gráfica del historial de velocidad
fig_dash.add_trace(
    go.Scattergl(
        x=df['Timestamp'],
        y=df['speed_kmph'],
        mode='lines',
        name='Velocidad',
        line=dict(
            color="#3B82F6",
            width=2
        )
    ),
    row=3,
    col=2
)


# ==========================================
# ETIQUETAS DE LOS EJES
# ==========================================

fig_dash.update_xaxes(
    title_text="Tiempo (s)",
    row=1,
    col=1
)

fig_dash.update_yaxes(
    title_text="Apertura (%) / Presión",
    row=1,
    col=1
)

fig_dash.update_xaxes(
    title_text="Tiempo (s)",
    row=2,
    col=1
)

fig_dash.update_yaxes(
    title_text="Lógica (0=Normal, 1=Falla)",
    row=2,
    col=1
)

fig_dash.update_xaxes(
    title_text="Accel Lateral (G)",
    row=3,
    col=1
)

fig_dash.update_yaxes(
    title_text="Accel Longitudinal (G)",
    row=3,
    col=1
)

fig_dash.update_xaxes(
    title_text="Tiempo (s)",
    row=3,
    col=2
)

fig_dash.update_yaxes(
    title_text="Velocidad (km/h)",
    row=3,
    col=2
)


# Configuración visual general del dashboard
fig_dash.update_layout(
    height=950,
    paper_bgcolor=COLOR_PAPEL,
    plot_bgcolor=COLOR_FONDO,
    font=dict(color=COLOR_TEXTO),
    hovermode="x unified",
    showlegend=True,
    margin=dict(
        l=50,
        r=30,
        t=60,
        b=100
    )
)

# Agregar cuadrículas a todas las gráficas
fig_dash.update_xaxes(
    showgrid=True,
    gridcolor='#1F2937'
)

fig_dash.update_yaxes(
    showgrid=True,
    gridcolor='#1F2937'
)


# Mostrar el dashboard en la página de Streamlit
st.plotly_chart(
    fig_dash,
    use_container_width=True
)


# ==========================================
# 4. MÉTRICAS DE DIAGNÓSTICO
# ==========================================

# Título de la sección de resultados
st.markdown(
    f"### <span style='color:{COLOR_ORO}'>"
    "Resumen de Diagnóstico Técnico</span>",
    unsafe_allow_html=True
)

# Dividir el espacio en tres columnas
m1, m2, m3 = st.columns(3)

# Mostrar el número de registros donde la falla estuvo activa
m1.metric(
    label="Anomalías APPS Confirmadas",
    value=f"{len(anomalias)} Eventos",
    delta="Activación por hardware",
    delta_color="off"
)

# Mostrar la fuerza G máxima obtenida después del filtrado
m2.metric(
    label="Fuerza G Máxima (Filtrada)",
    value=f"{df['G_mag_filt'].max():.2f} G",
    delta="Límite dinámico",
    delta_color="off"
)

# Mostrar el diagnóstico general de calibración del sensor
m3.metric(
    label="Estado de Calibración IMU",
    value="Descalibrado",
    delta="Offset en Reposo Detectado",
    delta_color="inverse"
)