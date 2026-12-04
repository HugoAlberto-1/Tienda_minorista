import streamlit as st
import pandas as pd
import hashlib
from config.conexion import obtener_conexion

def configurar_estilo():
    """Configuración de estilos CSS para el módulo de editar producto - MODO CLARO"""
    COLOR_PRIMARY = "#1e3a5f"
    COLOR_SECONDARY = "#2c5f8a"
    COLOR_BG = "#f5f7fa"
    COLOR_CARD = "#ffffff"
    COLOR_TEXT = "#333333"
    COLOR_TEXT_DARK = "#1a1a1a"
    COLOR_HOVER = "#e8f0fe"
    COLOR_BORDER = "#e0e0e0"
    COLOR_BUTTON = "#1e3a5f"
    
    st.markdown(f"""
        <style>
        .stApp {{
            background-color: {COLOR_BG};
        }}
        
        .module-title {{
            text-align: center;
            color: {COLOR_PRIMARY};
            font-size: 2.2em;
            font-weight: bold;
            margin-bottom: 20px;
        }}
        
        .module-subtitle {{
            text-align: center;
            color: {COLOR_SECONDARY};
            font-size: 1.1em;
            margin-bottom: 30px;
        }}
        
        .info-box {{
            background: {COLOR_HOVER};
            padding: 12px;
            border-radius: 8px;
            border-left: 4px solid {COLOR_PRIMARY};
            margin: 15px 0;
            color: {COLOR_TEXT_DARK};
        }}
        
        .warning-box {{
            background: #fff3cd;
            padding: 12px;
            border-radius: 8px;
            border-left: 4px solid #ffc107;
            margin: 15px 0;
            color: #856404;
        }}
        
        .danger-box {{
            background: #f8d7da;
            padding: 12px;
            border-radius: 8px;
            border-left: 4px solid #dc3545;
            margin: 15px 0;
            color: #721c24;
        }}
        
        /* Estilo para mensajes de advertencia (warning de Streamlit) */
        .stAlert {{
            border-radius: 8px;
        }}
        
        .stAlert > div {{
            color: #856404 !important;
        }}
        
        /* Estilo específico para mensajes de error */
        .stAlert[data-testid="stAlert"] {{
            background-color: #fff3cd !important;
        }}
        
        .stAlert[data-testid="stAlert"] p {{
            color: #856404 !important;
            font-weight: 500 !important;
        }}
        
        .stTextInput > label, .stSelectbox > label {{
            color: {COLOR_TEXT_DARK} !important;
            font-weight: 500 !important;
        }}
        
        /* Estilos para CHECKBOX */
        .stCheckbox label {{
            color: {COLOR_TEXT_DARK} !important;
            font-weight: 500 !important;
        }}
        
        .stCheckbox label span {{
            color: {COLOR_TEXT_DARK} !important;
        }}
        
        /* Inputs y selectores */
        .stTextInput > div > div > input {{
            border-radius: 8px;
            border: 1px solid {COLOR_BORDER};
            background-color: {COLOR_BUTTON};
            color: white !important;
            padding: 10px 15px;
        }}
        
        .stTextInput > div > div > input::placeholder {{
            color: rgba(255,255,255,0.7) !important;
        }}
        
                /* ============================================ */
        /* SELECTBOX - FONDO AZUL Y TEXTO BLANCO */
        /* ============================================ */

        div[data-baseweb="select"] > div {{
            background-color: {COLOR_BUTTON} !important;
            border-radius: 8px !important;
            border: 1px solid {COLOR_BORDER} !important;
        }}

        /* Texto seleccionado */
        div[data-baseweb="select"] * {{
            color: white !important;
            -webkit-text-fill-color: white !important;
        }}

        /* Flecha */
        div[data-baseweb="select"] svg {{
            fill: white !important;
            color: white !important;
        }}
        
        .stButton > button {{
            border-radius: 8px;
            font-weight: 500;
            transition: all 0.3s ease;
            background-color: {COLOR_PRIMARY};
            color: white;
            border: none;
        }}
        
        .stButton > button:hover {{
            background-color: {COLOR_SECONDARY};
            transform: translateY(-1px);
        }}
        
        .stDataFrame {{
            background-color: {COLOR_CARD} !important;
            border-radius: 12px !important;
            border: 1px solid {COLOR_BORDER} !important;
        }}
        
        [data-testid="stDataFrame"] th {{
            background-color: {COLOR_PRIMARY} !important;
            color: white !important;
            font-weight: 600 !important;
            text-align: center !important;
            padding: 12px 8px !important;
        }}
        
        [data-testid="stDataFrame"] td {{
            color: {COLOR_TEXT} !important;
            text-align: center !important;
            padding: 10px 8px !important;
            background-color: {COLOR_CARD} !important;
        }}
        
        [data-testid="stDataFrame"] tr:nth-child(even) td {{
            background-color: #f8f9fa !important;
        }}
        
        [data-testid="stDataFrame"] tr:hover td {{
            background-color: {COLOR_HOVER} !important;
        }}
        
        hr {{
            border-color: {COLOR_BORDER};
        }}
        </style>
    """, unsafe_allow_html=True)


# ✅ Función para obtener categorías desde la base de datos
def obtener_categorias_db(id_tienda):
    """Obtiene las categorías activas desde la base de datos"""
    conn = obtener_conexion()
    if not conn:
        return []
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT nombre FROM Categoria WHERE id_tienda = %s AND activo = 1 ORDER BY nombre",
            (id_tienda,)
        )
        resultados = cursor.fetchall()
        return [row[0] for row in resultados]
    except Exception as e:
        st.error(f"Error al cargar categorías: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def _cargar_productos_edicion(id_tienda, filtro):
    conn = obtener_conexion()
    if not conn:
        raise RuntimeError("No se pudo conectar a la base de datos.")
    cursor = None
    try:
        cursor = conn.cursor()
        sql = "SELECT Cod_barra, Nombre, categoria FROM Producto WHERE id_tienda = %s"
        params = (id_tienda,)
        if filtro:
            sql += " AND Cod_barra LIKE %s"
            params += ('%' + filtro + '%',)
        cursor.execute(sql + " ORDER BY Nombre, Cod_barra LIMIT 25", params)
        return cursor.fetchall()
    finally:
        if cursor is not None:
            cursor.close()
        conn.close()


def _contar_transacciones(cursor, codigo, id_tienda):
    cursor.execute("SELECT COUNT(*) FROM ProductoxCompra WHERE Cod_barra = %s AND id_tienda = %s", (codigo, id_tienda))
    compras = int(cursor.fetchone()[0])
    cursor.execute("SELECT COUNT(*) FROM ProductoxVenta WHERE Cod_barra = %s AND id_tienda = %s", (codigo, id_tienda))
    ventas = int(cursor.fetchone()[0])
    return compras, ventas


def _referencias_para_eliminar(id_tienda, codigos):
    conn = obtener_conexion()
    if not conn:
        raise RuntimeError("No se pudo conectar a la base de datos.")
    cursor = None
    try:
        cursor = conn.cursor()
        return {c: _contar_transacciones(cursor, c, id_tienda) for c in codigos}
    finally:
        if cursor is not None:
            cursor.close()
        conn.close()


def _guardar_edicion_tabla(id_tienda, originales, cambios, eliminaciones, referencias, categorias):
    conn = obtener_conexion()
    if not conn:
        raise RuntimeError("No se pudo conectar a la base de datos.")
    cursor = None
    try:
        conn.autocommit = False
        cursor = conn.cursor()
        # Validar todas las filas antes de modificar. Bloquear en orden estable.
        for codigo in sorted(set(cambios) | set(eliminaciones)):
            cursor.execute("SELECT Nombre, categoria FROM Producto WHERE Cod_barra = %s AND id_tienda = %s FOR UPDATE", (codigo, id_tienda))
            actual = cursor.fetchone()
            if actual is None or tuple(actual) != originales[codigo]:
                raise ValueError(f"El producto {codigo} cambió en la base de datos. Recarga la tabla y revisa los cambios.")
        for codigo in eliminaciones:
            if _contar_transacciones(cursor, codigo, id_tienda) != referencias[codigo]:
                raise ValueError(f"Cambió el historial del producto {codigo}. Revisa y confirma de nuevo.")
        for codigo, (nombre, categoria) in cambios.items():
            if not nombre.strip():
                raise ValueError(f"El producto {codigo} debe tener un nombre.")
            if categoria != originales[codigo][1]:
                if categoria not in categorias:
                    raise ValueError(f"Selecciona una categoría activa para el producto {codigo}.")
                cursor.execute("SELECT nombre FROM Categoria WHERE id_tienda = %s AND nombre = %s AND activo = 1 FOR UPDATE", (id_tienda, categoria))
                if cursor.fetchone() is None:
                    raise ValueError(f"La categoría {categoria} ya no está activa.")
                # Consumir cualquier otra fila si hubiera nombres duplicados.
                cursor.fetchall()
            cursor.execute("UPDATE Producto SET Nombre = %s, categoria = %s WHERE Cod_barra = %s AND id_tienda = %s", (nombre, categoria, codigo, id_tienda))
        for codigo in eliminaciones:
            cursor.execute("DELETE FROM ProductoxCompra WHERE Cod_barra = %s AND id_tienda = %s", (codigo, id_tienda))
            cursor.execute("DELETE FROM ProductoxVenta WHERE Cod_barra = %s AND id_tienda = %s", (codigo, id_tienda))
            cursor.execute("DELETE FROM Producto WHERE Cod_barra = %s AND id_tienda = %s", (codigo, id_tienda))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        conn.close()


def modulo_editar_producto():
    configurar_estilo()
    st.markdown('<div class="module-title">✏️ Editar o eliminar producto</div>', unsafe_allow_html=True)
    if not st.session_state.get("logueado") or "id_tienda" not in st.session_state:
        st.error("❌ No has iniciado sesión. Inicia sesión primero.")
        st.markdown("---")
        if st.button("⬅ Volver al menú principal"):
            st.session_state.module = None
            st.rerun()
        return

    id_tienda = st.session_state["id_tienda"]
    nombre_tienda = st.session_state.get("nombre_tienda", "Mi Tienda")
    st.markdown(f'<div class="info-box">🏪 Tienda: <strong>{nombre_tienda}</strong></div>', unsafe_allow_html=True)
    categorias = obtener_categorias_db(id_tienda)
    if not categorias:
        st.warning("⚠️ No hay categorías disponibles. Ve a 'Gestión de Categorías' y crea una primero.")
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("⬅ Volver al menú principal", use_container_width=True):
                st.session_state.module = None
                st.rerun()
        return

    prefijo = f"editar_tabla_{id_tienda}"
    version_key = prefijo + "_version"
    flash_key = prefijo + "_mensaje"
    if flash_key in st.session_state:
        st.success(st.session_state.pop(flash_key))
    filtro = st.text_input("🔎 Código de barras del producto", placeholder="Ej: 123456789",
                           help="Filtra los productos por código de barras. Guarda o cancela los cambios antes de cambiar el filtro.",
                           key=prefijo + "_filtro")
    st.markdown("---")
    st.markdown('<div class="module-subtitle">📋 Lista de productos registrados</div>', unsafe_allow_html=True)
    try:
        productos = _cargar_productos_edicion(id_tienda, filtro)
        if not productos:
            if filtro:
                st.warning("⚠️ Producto no encontrado. Verifica el código de barras.")
            else:
                st.info("No hay productos registrados.")
        else:
            originales = {str(c): (n, cat) for c, n, cat in productos}
            df = pd.DataFrame([(str(c), n, cat, False) for c, n, cat in productos],
                              columns=["Código de barras", "Nombre", "Categoría", "Eliminar"])
            opciones = list(dict.fromkeys(list(categorias) + [cat for _, _, cat in productos if cat is not None]))
            # La clave cambia cuando cambia el filtro o la base, evitando aplicar ediciones a otra fila.
            huella = hashlib.sha256(repr((filtro, productos, opciones)).encode()).hexdigest()[:20]
            clave = f"{prefijo}_{st.session_state.get(version_key, 0)}_{huella}"
            st.caption("Edita el nombre o la categoría directamente en la tabla. Marca Eliminar si corresponde. Guarda antes de cambiar la búsqueda o salir.")
            editado = st.data_editor(
                df, use_container_width=True, hide_index=True,
                height=38 + 35 * min(25, len(df)), num_rows="fixed",
                disabled=["Código de barras"], key=clave,
                column_config={
                    "Código de barras": st.column_config.TextColumn("Código de barras"),
                    "Nombre": st.column_config.TextColumn("Nombre", required=True),
                    "Categoría": st.column_config.SelectboxColumn("Categoría", options=opciones, required=True),
                    "Eliminar": st.column_config.CheckboxColumn("Eliminar", default=False),
                },
            )
            st.caption(f"Mostrando {len(df)} producto(s), máximo 25. Usa la búsqueda por código de barras para encontrar otros productos.")
            cambios = {}
            eliminaciones = []
            for codigo, nombre, categoria, eliminar in editado.itertuples(index=False, name=None):
                if eliminar:
                    eliminaciones.append(codigo)
                    continue
                nombre = None if pd.isna(nombre) else nombre
                categoria = None if pd.isna(categoria) else categoria
                if (nombre, categoria) != originales[codigo]:
                    cambios[codigo] = (nombre, categoria)
            invalidos = [c for c, (n, cat) in cambios.items()
                         if not isinstance(n, str) or not n.strip() or
                         (cat != originales[c][1] and cat not in categorias)]
            if invalidos:
                st.warning("Revisa el nombre y la categoría de: " + ", ".join(invalidos))
            referencias = {}
            confirm = not eliminaciones
            if eliminaciones:
                referencias = _referencias_para_eliminar(id_tienda, eliminaciones)
                st.warning(f"Se eliminarán {len(eliminaciones)} producto(s). Esta operación no se puede deshacer.")
                for c in eliminaciones:
                    compras, ventas = referencias[c]
                    st.write(f"{c} — {originales[c][0]}: {compras} compra(s), {ventas} venta(s).")
                if any(a or b for a, b in referencias.values()):
                    st.error("Si los eliminas, se eliminarán TODAS sus compras y ventas asociadas.")
                firma = hashlib.sha256(repr(sorted(referencias.items())).encode()).hexdigest()[:20]
                confirm = st.checkbox("Confirmo que deseo eliminar los productos marcados y TODAS sus transacciones asociadas.", key=clave + "_confirm_" + firma)
            pendiente = bool(cambios or eliminaciones)
            col1, col2 = st.columns(2)
            with col1:
                if st.button("💾 Guardar cambios", use_container_width=True, type="primary", disabled=not pendiente or bool(invalidos) or not confirm):
                    _guardar_edicion_tabla(id_tienda, originales, cambios, eliminaciones, referencias, categorias)
                    st.session_state[flash_key] = f"✅ Cambios guardados: {len(cambios)} producto(s) actualizado(s) y {len(eliminaciones)} eliminado(s)."
                    st.session_state[version_key] = st.session_state.get(version_key, 0) + 1
                    st.rerun()
            with col2:
                if st.button("Cancelar cambios", use_container_width=True, disabled=not pendiente):
                    st.session_state[version_key] = st.session_state.get(version_key, 0) + 1
                    st.rerun()
    except Exception as e:
        st.error(f"❌ Error al cargar o guardar productos: {e}")

    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("⬅ Volver al menú principal", use_container_width=True):
            st.session_state.module = None
            st.rerun()

