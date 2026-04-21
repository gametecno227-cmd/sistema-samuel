import streamlit as st
import pandas as pd

# --- CONFIGURACIÓN ---
st.set_page_config(page_title="Admin-Stock Samuel Pro", layout="centered")

# --- TU LINK DE GOOGLE SHEETS ---
URL_EXCEL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRn4YxNYbyRfdj6RI243ZX4wQ5wZWrjb5uKCifsnKJIpKSFQjFiSIjOqGQMf_Z3u6BOZLYrnkIQMcG-/pub?output=csv"

# --- INICIALIZACIÓN DE MEMORIA ---
if "carrito" not in st.session_state:
    st.session_state.carrito = []
if "ventas_del_dia" not in st.session_state:
    st.session_state.ventas_del_dia = []

# --- LOGIN ---
if "auth" not in st.session_state:
    st.session_state.auth = False

if not st.session_state.auth:
    st.title("🔐 Acceso Sistema Samuel")
    clave = st.text_input("Contraseña", type="password")
    if st.button("Entrar"):
        if clave == "Samuel2026":
            st.session_state.auth = True
            st.rerun()
else:
    st.title("🚀 Gestión de Ventas Samuel")
    
    tab1, tab2 = st.tabs(["🛒 Vendedor (Carrito)", "📊 Cierre Z"])

    with tab1:
        try:
            # Leer base de datos
            df = pd.read_csv(URL_EXCEL)
            df.columns = df.columns.str.strip().str.lower()
            
            # 1. SELECCIÓN DE PRODUCTO
            opciones = df['nombre'].tolist()
            prod_sel = st.selectbox("Producto:", opciones)
            precio_u = float(df[df['nombre'] == prod_sel]['precio'].values[0])
            
            st.write(f"**Precio: ${precio_u:,.2f}**")
            
            # 2. CANTIDAD
            cant = st.number_input("Cantidad:", min_value=0.1, step=1.0, value=1.0)
            
            if st.button("➕ AGREGAR AL CARRITO"):
                subtotal = precio_u * cant
                st.session_state.carrito.append({
                    "producto": prod_sel, 
                    "cantidad": cant, 
                    "precio": precio_u, 
                    "subtotal": subtotal
                })
                st.toast(f"Agregado: {prod_sel}")

            # 3. MOSTRAR EL CARRITO (Solo si hay algo)
            if st.session_state.carrito:
                st.write("---")
                st.subheader("📋 Detalle del Pedido")
                
                # Creamos una tabla para que se vea ordenado
                df_carrito = pd.DataFrame(st.session_state.carrito)
                st.table(df_carrito[['producto', 'cantidad', 'subtotal']])
                
                total_compra = sum(item['subtotal'] for item in st.session_state.carrito)
                st.markdown(f"## TOTAL: ${total_compra:,.2f}")

                # 4. FORMA DE PAGO Y CIERRE
                metodo = st.radio("Forma de pago:", ["Efectivo", "Transferencia / Tarjeta"])
                
                if metodo == "Efectivo":
                    paga_con = st.number_input("Paga con:", min_value=float(total_compra))
                    if paga_con > 0:
                        st.warning(f"Vuelto: ${paga_con - total_compra:,.2f}")

                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✅ FINALIZAR VENTA"):
                        st.session_state.ventas_del_dia.append({"monto": total_compra, "tipo": metodo})
                        st.session_state.carrito = [] # Limpiar para el siguiente cliente
                        st.success("Venta Registrada!")
                        st.balloons()
                        st.rerun()
                with col2:
                    if st.button("🗑️ VACIAR"):
                        st.session_state.carrito = []
                        st.rerun()

        except Exception as e:
            st.error("Revisá que el Excel tenga las columnas 'Nombre' y 'Precio'")

    with tab2:
        st.header("Resumen del Día")
        efectivo = sum(v['monto'] for v in st.session_state.ventas_del_dia if v['tipo'] == "Efectivo")
        digital = sum(v['monto'] for v in st.session_state.ventas_del_dia if v['tipo'] == "Transferencia / Tarjeta")
        
        st.metric("Total Efectivo", f"${efectivo:,.2f}")
        st.metric("Total Digital", f"${digital:,.2f}")
        
        st.write("---")
        st.subheader("Cierre de Caja")
        real_ef = st.number_input("Efectivo real en caja:", min_value=0.0)
        
        if st.button("Realizar Cierre"):
            dif = real_ef - efectivo
            if dif == 0: st.success("Caja Perfecta")
            else: st.error(f"Diferencia: ${dif:,.2f}")