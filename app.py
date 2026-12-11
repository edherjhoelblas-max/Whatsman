import streamlit as st
import pandas as pd
from modelos import Institucion, Supervisor, Agente, Turno, Incidencia
from servicios import SupabaseService

st.set_page_config(page_title="Control de Seguridad", page_icon="🛡️", layout="wide")
db = SupabaseService()

st.title("🛡️ Sistema de Gestión de Agentes de Seguridad")

menu = st.sidebar.radio(
    "Navegación",
    ["📊 Dashboard y Estadísticas", "⏱️ Control de Turnos", "🚨 Reportar Incidencia", "📝 Registros Maestros"]
)

# ==========================================
# 1. DASHBOARD Y ESTADÍSTICAS
# ==========================================
if menu == "📊 Dashboard y Estadísticas":
    st.header("Resumen Operativo")
    
    agentes = db.listar_agentes()
    turnos_activos = db.obtener_turnos_activos()
    incidencias = db.listar_incidencias()

    col1, col2, col3 = st.columns(3)
    col1.metric("Agentes Registrados", len(agentes))
    col2.metric("Agentes en Turno Activo", len(turnos_activos))
    col3.metric("Total de Incidencias", len(incidencias))

    st.divider()

    col_graf1, col_graf2 = st.columns(2)
    
    with col_graf1:
        st.subheader("Incidencias por Tipo")
        if incidencias:
            df_inc = pd.DataFrame(incidencias)
            st.bar_chart(df_inc["tipo"].value_counts())
        else:
            st.info("No hay incidencias registradas aún.")

    with col_graf2:
        st.subheader("Últimas Incidencias Reportadas")
        if incidencias:
            datos_tabla = [
                {
                    "Fecha/Hora": i["fecha_hora"][:16].replace("T", " "),
                    "Tipo": i["tipo"],
                    "Agente": i["agentes"]["nombre_completo"] if i.get("agentes") else "N/A",
                    "Descripción": i["descripcion"]
                }
                for i in incidencias[:5]
            ]
            st.dataframe(pd.DataFrame(datos_tabla), use_container_width=True)
        else:
            st.info("Sin reportes recientes.")

# ==========================================
# 2. CONTROL DE TURNOS (ENTRADA / SALIDA)
# ==========================================
elif menu == "⏱️ Control de Turnos":
    st.header("Registro de Asistencia y Turnos")
    
    tab1, tab2, tab3 = st.tabs(["🟢 Marcar Entrada", "🔴 Marcar Salida", "📋 Historial de Turnos"])

    with tab1:
        agentes = db.listar_agentes()
        instituciones = db.listar_instituciones()

        if not agentes or not instituciones:
            st.warning("Debe registrar primero agentes e instituciones.")
        else:
            with st.form("form_entrada"):
                agente_opciones = {f"{a['nombre_completo']} ({a['dni']})": a for a in agentes}
                agente_sel = st.selectbox("Seleccionar Agente", list(agente_opciones.keys()))
                
                inst_opciones = {i["nombre"]: i["id"] for i in instituciones}
                inst_sel = st.selectbox("Institución / Empresa", list(inst_opciones.keys()))
                obs = st.text_input("Observaciones de ingreso (opcional)")

                if st.form_submit_button("Registrar Entrada"):
                    agente_data = agente_opciones[agente_sel]
                    nuevo_turno = Turno(
                        agente_id=agente_data["id"],
                        institucion_id=inst_opciones[inst_sel],
                        observaciones=obs
                    )
                    db.registrar_entrada(nuevo_turno)
                    st.success(f"Entrada registrada para {agente_data['nombre_completo']}")

    with tab2:
        activos = db.obtener_turnos_activos()
        if not activos:
            st.info("No hay turnos activos en este momento.")
        else:
            with st.form("form_salida"):
                turno_opciones = {
                    f"{t['agentes']['nombre_completo']} - {t['instituciones']['nombre']} (Entrada: {t['hora_entrada'][11:16]} UTC)": t["id"]
                    for t in activos
                }
                turno_sel = st.selectbox("Seleccionar Turno Activo", list(turno_opciones.keys()))
                obs_salida = st.text_area("Novedades al cierre de turno")

                if st.form_submit_button("Registrar Salida"):
                    db.registrar_salida(turno_opciones[turno_sel], obs_salida)
                    st.success("Salida registrada correctamente.")
                    st.rerun()

    with tab3:
        todos_turnos = db.listar_todos_turnos()
        if todos_turnos:
            df_turnos = pd.DataFrame([
                {
                    "Agente": t["agentes"]["nombre_completo"],
                    "Institución": t["instituciones"]["nombre"],
                    "Entrada": t["hora_entrada"][:16].replace("T", " "),
                    "Salida": t["hora_salida"][:16].replace("T", " ") if t["hora_salida"] else "En curso",
                    "Observaciones": t["observaciones"]
                }
                for t in todos_turnos
            ])
            st.dataframe(df_turnos, use_container_width=True)

# ==========================================
# 3. REPORTAR INCIDENCIA
# ==========================================
elif menu == "🚨 Reportar Incidencia":
    st.header("Registro de Incidencias en Servicio")
    
    activos = db.obtener_turnos_activos()
    if not activos:
        st.warning("Solo se pueden registrar incidencias de agentes con un turno activo.")
    else:
        with st.form("form_incidencia"):
            turno_map = {
                f"{t['agentes']['nombre_completo']} ({t['instituciones']['nombre']})": t
                for t in activos
            }
            sel = st.selectbox("Agente en Turno", list(turno_map.keys()))
            tipo = st.selectbox(
                "Tipo de Incidencia",
                ["Robo", "Ataque externo", "Auxilio a persona", "Falla técnica / Acceso", "Otro"]
            )
            descripcion = st.text_area("Detalle de lo ocurrido")

            if st.form_submit_button("Guardar Incidencia"):
                if not descripcion.strip():
                    st.error("Debe ingresar una descripción.")
                else:
                    turno_info = turno_map[sel]
                    nueva_inc = Incidencia(
                        turno_id=turno_info["id"],
                        agente_id=turno_info["agente_id"],
                        tipo=tipo,
                        descripcion=descripcion
                    )
                    db.registrar_incidencia(nueva_inc)
                    st.success("Incidencia reportada exitosamente.")

# ==========================================
# 4. REGISTROS MAESTROS
# ==========================================
elif menu == "📝 Registros Maestros":
    st.header("Administración de Personal y Empresas")
    
    t_inst, t_sup, t_age = st.tabs(["🏢 Instituciones", "👷 Supervisores", "👮 Agentes"])

    with t_inst:
        with st.form("form_inst"):
            nombre = st.text_input("Nombre de la Institución / Empresa")
            direccion = st.text_input("Dirección")
            telefono = st.text_input("Teléfono de contacto")
            if st.form_submit_button("Guardar Institución"):
                db.crear_institucion(Institucion(nombre=nombre, direccion=direccion, telefono=telefono))
                st.success("Institución registrada.")
        
        st.subheader("Instituciones Registradas")
        st.dataframe(pd.DataFrame(db.listar_instituciones()), use_container_width=True)

    with t_sup:
        with st.form("form_sup"):
            nombre_s = st.text_input("Nombre Completo del Supervisor")
            dni_s = st.text_input("DNI / Documento")
            tel_s = st.text_input("Teléfono")
            if st.form_submit_button("Guardar Supervisor"):
                db.crear_supervisor(Supervisor(nombre_completo=nombre_s, dni=dni_s, telefono=tel_s))
                st.success("Supervisor registrado.")

        st.subheader("Supervisores Registrados")
        st.dataframe(pd.DataFrame(db.listar_supervisores()), use_container_width=True)

    with t_age:
        insts = db.listar_instituciones()
        sups = db.listar_supervisores()

        if not insts or not sups:
            st.warning("Registre al menos una institución y un supervisor antes de crear agentes.")
        else:
            with st.form("form_agente"):
                nombre_a = st.text_input("Nombre Completo del Agente")
                dni_a = st.text_input("DNI / Documento")
                tel_a = st.text_input("Teléfono")
                
                map_inst = {i["nombre"]: i["id"] for i in insts}
                map_sup = {s["nombre_completo"]: s["id"] for s in sups}

                inst_a = st.selectbox("Institución Asignada", list(map_inst.keys()))
                sup_a = st.selectbox("Supervisor de Campo Asignado", list(map_sup.keys()))

                if st.form_submit_button("Guardar Agente"):
                    nuevo_agente = Agente(
                        nombre_completo=nombre_a,
                        dni=dni_a,
                        telefono=tel_a,
                        institucion_id=map_inst[inst_a],
                        supervisor_id=map_sup[sup_a]
                    )
                    db.crear_agente(nuevo_agente)
                    st.success("Agente registrado correctamente.")

        st.subheader("Agentes Registrados")
        agentes_lista = db.listar_agentes()
        if agentes_lista:
            df_agentes = pd.DataFrame([
                {
                    "Nombre": a["nombre_completo"],
                    "DNI": a["dni"],
                    "Teléfono": a["telefono"],
                    "Institución": a["instituciones"]["nombre"] if a.get("instituciones") else "Sin asignar",
                    "Supervisor": a["supervisores"]["nombre_completo"] if a.get("supervisores") else "Sin asignar"
                }
                for a in agentes_lista
            ])
            st.dataframe(df_agentes, use_container_width=True)
