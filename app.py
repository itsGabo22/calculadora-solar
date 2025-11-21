import streamlit as st
import math

# Costo del KWh en Pesos Colombianos (COP) según tu requerimiento.
COSTO_KWH_COP = 926

# Costo de instalación por cada panel en COP.
COSTO_INSTALACION_POR_PANEL_COP = 2100000

# Dimensiones de un panel de 550W en metros para calcular el área.
# Basado en fichas técnicas de paneles comunes.
LARGO_PANEL_M = 2.279
ANCHO_PANEL_M = 1.134
AREA_POR_PANEL_M2 = LARGO_PANEL_M * ANCHO_PANEL_M

# --- INTERFAZ DE LA APLICACIÓN WEB CON STREAMLIT ---

# Configuración de la página (título en la pestaña del navegador y layout)
st.set_page_config(page_title="Calculadora Solar", layout="centered")

# Título principal de la aplicación
st.title("☀️ Calculadora Solar Fotovoltaica")
st.write("Una aplicación sencilla para dimensionar un sistema de paneles solares para tu hogar.")

# --- SELECCIÓN DE MODO DE CÁLCULO ---
st.subheader("1. Seleccione el modo de cálculo")
modo_calculo = st.radio(
    "¿Cuál es su dato de partida?",
    ["Consumo Mensual (KWh)", "Potencia del Sistema (kWp)"],
    horizontal=True,
    label_visibility="collapsed"
)

# --- PARÁMETROS DE ENTRADA ---
st.subheader("2. Ingrese los parámetros")

if modo_calculo == "Consumo Mensual (KWh)":
    consumo_mensual_kwh = st.number_input(
        label="Consumo mensual promedio (KWh):",
        min_value=0.0,
        value=200.0,
        step=10.0,
        format="%.1f",
        help="Busca en tu factura de energía el consumo promedio mensual en KWh."
    )
    potencia_sistema_kwp = 0 # Se calculará
else: # modo_calculo == "Potencia del Sistema (kWp)"
    potencia_sistema_kwp = st.number_input(
        label="Potencia del sistema a instalar (kWp):",
        min_value=0.0,
        value=19.31, # Ejemplo Servicentro las lajas
        step=1.0,
        format="%.2f",
        help="Ingrese la potencia pico del sistema solar que desea analizar."
    )
    consumo_mensual_kwh = 0 # Se calculará

# --- PARÁMETROS TÉCNICOS Y DE UBICACIÓN (COMUNES A AMBOS MODOS) ---
col1, col2, col3 = st.columns(3)
with col1:
    potencia_panel_w = st.number_input("Potencia de cada panel (W)", value=585, step=5, help="Especifique la potencia nominal de un solo panel solar en Watts (Wp).")
with col2:
    horas_solares_pico = st.slider("Horas Solares Pico (HSP)", 2.0, 6.0, 4.2, 0.1, help="La irradiación solar promedio. Para el ejemplo de Pasto es 3.9. Un promedio para Colombia es 4.5.")
with col3:
    eficiencia_sistema = st.slider("Eficiencia del sistema (%)", 70, 100, 85, 1, help="Porcentaje de energía que se aprovecha realmente. Considera pérdidas por inversor, cableado, etc. Un valor realista es 80-85%.")

eficiencia_decimal = eficiencia_sistema / 100.0

# --- BOTÓN PARA EJECUTAR LOS CÁLCULOS ---
st.subheader("3. Calcular")
if st.button("Calcular Sistema Solar", type="primary"):
    # Validar que la entrada principal no sea cero
    if (modo_calculo == "Consumo Mensual (KWh)" and consumo_mensual_kwh > 0) or \
       (modo_calculo == "Potencia del Sistema (kWp)" and potencia_sistema_kwp > 0):

        # --- INICIO DE LA LÓGICA DE CÁLCULO ---
        if modo_calculo == "Consumo Mensual (KWh)":
            # MODO 1: Calcular desde el consumo
            consumo_diario_kwh = consumo_mensual_kwh / 30
            # Potencia del sistema (kWp): Energía necesaria dividida por las horas de producción y la eficiencia.
            potencia_sistema_kwp = consumo_diario_kwh / (horas_solares_pico * eficiencia_decimal) if (horas_solares_pico * eficiencia_decimal) > 0 else 0
            # El ahorro se basa en el consumo que se quiere cubrir
            ahorro_mensual_cop = consumo_mensual_kwh * COSTO_KWH_COP
        
        else: # MODO 2: Calcular desde la potencia
            # La energía que el sistema puede generar es el nuevo "consumo cubierto"
            energia_generada_diaria = potencia_sistema_kwp * horas_solares_pico * eficiencia_decimal
            consumo_mensual_kwh = energia_generada_diaria * 30
            # El ahorro se basa en la energía que el sistema genera
            ahorro_mensual_cop = consumo_mensual_kwh * COSTO_KWH_COP

        # --- CÁLCULOS COMUNES A AMBOS MODOS ---
        # Número de paneles: Se divide la potencia total requerida (en Watts) por la potencia de un solo panel.
        potencia_sistema_w = potencia_sistema_kwp * 1000
        numero_paneles = math.ceil(potencia_sistema_w / potencia_panel_w) if potencia_panel_w > 0 else 0

        # Costo total de instalación: El costo por panel multiplicado por el número de paneles.
        costo_total_instalacion_cop = numero_paneles * COSTO_INSTALACION_POR_PANEL_COP

        # Retorno de la inversión (ROI): Costo total dividido por el ahorro anual.
        ahorro_anual_cop = ahorro_mensual_cop * 12
        if ahorro_anual_cop > 0:
            retorno_inversion_anos = costo_total_instalacion_cop / ahorro_anual_cop
        else:
            retorno_inversion_anos = float('inf') # Retorno infinito si no hay ahorro.

        # Área total requerida: El área de un panel multiplicada por el número de paneles.
        # NOTA: El área es una aproximación (No se tiene medidas exactas de los páneles)
        # Se asume que el área de un panel de 550W es la base.
        area_total_m2 = numero_paneles * AREA_POR_PANEL_M2

        # --- FIN DE LA LÓGICA DE CÁLCULO ---


        # --- MOSTRAR RESULTADOS EN LA INTERFAZ ---
        st.success("¡Cálculo realizado! Estos son los resultados para tu sistema:")

        # Se usan columnas para un diseño más limpio y organizado en dos filas.
        col1, col2 = st.columns(2)
        
        col1.metric("Potencia del Sistema", f"{potencia_sistema_kwp:.2f} kWp")
        col2.metric(f"Nº de Paneles ({potencia_panel_w}W)", f"{numero_paneles} unidades")

        if modo_calculo == "Potencia del Sistema (kWp)":
             st.metric("Energía Generada al Mes", f"{consumo_mensual_kwh:,.0f} KWh/mes")

        # Métricas que ocupan todo el ancho para mayor impacto.
        st.metric("Ahorro Mensual Estimado", f"${ahorro_mensual_cop:,.0f} COP")
        st.metric("Costo Total de Instalación", f"${costo_total_instalacion_cop:,.0f} COP")
        st.metric("Retorno de la Inversión (ROI)", f"{retorno_inversion_anos:.1f} años")
        st.metric("Área Mínima Requerida (Aprox.)", f"{area_total_m2:.2f} m²")

    else:
        # Mensaje de advertencia si el usuario no ingresa un valor válido.
        st.warning("Por favor, ingrese un valor mayor a cero en el campo principal para poder calcular.")

# Pie de página con información sobre los supuestos utilizados.
st.info(
    "El 'Área Requerida' es una aproximación basada en las dimensiones de un panel de 550W. "
    "Los valores realistas de HSP para Colombia están entre 4.0 y 5.0, y la eficiencia del sistema suele ser del 80-85%.", 
    icon="ℹ️"
)
