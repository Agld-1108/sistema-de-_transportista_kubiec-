import streamlit as st
import json
import os
from datetime import datetime, date, time

# -----------------------------
# Configuración
# -----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARCHIVO = os.path.join(BASE_DIR, "transportistas.json")
ADMIN_PASSWORD = "admin123"

# -----------------------------
# Clase Transportista
# -----------------------------
class Transportista:
    def __init__(self, codigo, nombre, placa, compania, tipo,
                 status="", tonelaje="", longitud="", cedula="", celular="", observaciones="",
                 turnos=None, asignaciones=None, asignado=False):
        self.codigo = codigo
        self.nombre = nombre
        self.placa = placa
        self.compania = compania
        self.tipo = tipo
        self.status = status
        self.tonelaje = tonelaje
        self.longitud = longitud
        self.cedula = cedula
        self.celular = celular
        self.observaciones = observaciones
        # turnos: lista de dict {"entrada": "...", "salida": "..."}
        self.turnos = turnos or []
        # asignaciones: lista de dict {"texto": "...", "color": "rojo", "fecha": "..."}
        self.asignaciones = asignaciones or []
        self.asignado = asignado

    def to_dict(self):
        return {
            "codigo": self.codigo,
            "nombre": self.nombre,
            "placa": self.placa,
            "compania": self.compania,
            "tipo": self.tipo,
            "status": self.status,
            "tonelaje": self.tonelaje,
            "longitud": self.longitud,
            "cedula": self.cedula,
            "celular": self.celular,
            "observaciones": self.observaciones,
            "turnos": self.turnos,
            "asignaciones": self.asignaciones,
            "asignado": self.asignado
        }

    @classmethod
    def from_dict(cls, data):
        t = cls(
            data["codigo"],
            data["nombre"],
            data["placa"],
            data.get("compania", ""),
            data.get("tipo", ""),
            data.get("status", ""),
            data.get("tonelaje", ""),
            data.get("longitud", ""),
            data.get("cedula", ""),
            data.get("celular", ""),
            data.get("observaciones", "")
        )
        t.turnos = data.get("turnos", [])
        t.asignaciones = data.get("asignaciones", [])
        t.asignado = data.get("asignado", False)
        return t

# -----------------------------
# Manejo de datos JSON
# -----------------------------
def cargar_datos():
    if os.path.exists(ARCHIVO):
        with open(ARCHIVO, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                st.error("El archivo JSON está corrupto o vacío. Se cargará un diccionario vacío.")
                return {}
            return {codigo: Transportista.from_dict(t) for codigo, t in data.items()}
    return {}

def guardar_datos(transportistas):
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump({codigo: t.to_dict() for codigo, t in transportistas.items()}, f, ensure_ascii=False, indent=4)

# -----------------------------
# Interfaz principal
# -----------------------------
st.title("🚛👷BIENVENIDO AL SISTEMA DE TRANSPORTISTA DE KUBIEC S.A📦")
transportistas = cargar_datos()

menu = st.sidebar.radio("Menú principal", ["Administrador", "Transportista"])

# -----------------------------
# Menú Transportista
# -----------------------------
if menu == "Transportista":
    st.sidebar.subheader("🚛👷TRANSPORTISTA")
    codigo = st.sidebar.text_input("Ingrese su código:").strip().upper()
    if not codigo:
        st.info("Ingrese su código en la barra lateral para continuar.")
    elif codigo not in transportistas:
        st.warning("⚠️ Código no encontrado.")
    else:
        t = transportistas[codigo]
        accion = st.sidebar.selectbox("Seleccione acción", ["Marcar ENTRADA", "Marcar SALIDA", "Ver mis turnos"])

        # -----------------------------
        # Marcar ENTRADA
        # -----------------------------
        if accion == "Marcar ENTRADA":
            if t.turnos and t.turnos[-1].get("salida") is None:
                st.warning("⚠️ Ya tiene un turno abierto.")
            else:
                if st.button("Registrar ENTRADA 🚛👷"):
                    # Primero mostrar el último transportista de su mismo tipo (excluyéndose a sí mismo)
                    mismo_tipo = [
                        tx for tx in transportistas.values()
                        if (tx.tipo or "").strip().upper() == (t.tipo or "").strip().upper()
                        and tx.codigo != t.codigo and tx.turnos
                    ]
                    if mismo_tipo:
                        # ordenar por la última entrada (más reciente primero)
                        mismo_tipo.sort(key=lambda x: datetime.strptime(x.turnos[-1]["entrada"], "%Y-%m-%d %H:%M:%S"), reverse=True)
                        ultimo = mismo_tipo[0]
                        st.info("👀 Último transportista antes de usted en este tipo de vehículo:")
                        st.markdown(f"""
                        **Código:** {ultimo.codigo}  
                        **Nombre:** {ultimo.nombre}  
                        **Placa:** {ultimo.placa}  
                        **Tipo vehículo:** {ultimo.tipo}  
                        **Última entrada:** {ultimo.turnos[-1]['entrada']}  
                        **Estado:** {"🚛 Dentro" if ultimo.turnos[-1].get('salida') is None else "✅ Ya salió"}  
                        """)
                    else:
                        st.info("📭 Usted es el primero en este tipo de vehículo.")

                    # Ahora registrar la entrada del actual
                    entrada = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    t.turnos.append({"entrada": entrada, "salida": None})
                    guardar_datos(transportistas)
                    st.success(f"✅ Entrada registrada: {entrada}")

        # -----------------------------
        # Marcar SALIDA
        # -----------------------------
        elif accion == "Marcar SALIDA":
            if not t.turnos or t.turnos[-1].get("salida") is not None:
                st.warning("⚠️ No tiene entradas pendientes de salida.")
            else:
                if st.button("Registrar SALIDA 🏁"):
                    salida = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    t.turnos[-1]["salida"] = salida
                    guardar_datos(transportistas)
                    st.success(f"✅ Salida registrada: {salida}")

        # -----------------------------
        # Ver mis turnos
        # -----------------------------
        elif accion == "Ver mis turnos":
            st.subheader("📋 Mis turnos")
            
            if not t.turnos:
                st.info("📋 No tiene turnos registrados.")
            else:
                st.markdown("**tus turnos:**")
                #Mostrar todos los turnos del transportista
                cols = st.columns(4) 
                for i, turno in enumerate(t.turnos, 1):
                    with cols[i % 4]:
                        salida = turno.get("salida") or "-"
                        st.text(f"{i}. Entrada: {turno.get('entrada')} | Salida: {turno.get('salida')}")
                        
                    
                #Información detallada del propio transportista 
                ultimoturno = t.turnos[-1] 
                estado_turno = "🚛 dentro de  planta" if ultimoturno.get('salida') is None else "✅ Ya salió"
                asignado = "sí"if getattr(t,"asignado", False) else "No"
                st.markdown(f"""
                **código:** {t.codigo}
                **Nombre:** {t.nombre}
                **Placa:** {t.placa}
                **Tipo de vehiculo:** {t.tipo}
                **Última entrada:** {ultimoturno.get('entrada')}  
                **Estado:** {estado_turno}
                **asignado:** {asignado}
                """)
                    
                    #Mostrar turnos de todos los transportista del mismo tipo 
                mismo_tipo = [
                    tx for tx in transportistas.values()
                    if (tx.tipo or "").strip().upper() == (t.tipo or "").strip().upper()
                    and tx.codigo != t.codigo 
                    and tx.turnos
                ]
                if mismo_tipo:
                    st.markdown("**Turnos de transportistas del mismo tipo:**")
                    mismo_tipo.sort(key=lambda x: datetime.strptime(x.turnos[-1]["entrada"], "%Y-%m-%d %H:%M:%S"), reverse=True)
                    
                    cols = st.columns(4)
                    i = 0 
                    for tx in mismo_tipo:
                        turnos_filtrados = tx.turnos 
                        with cols[i % 4]:
                            st.markdown(f"🟩 **{tx.codigo} - {tx.nombre} | Placa: {tx.placa}**")
                            for turno in turnos_filtrados:
                                salida = turno.get("salida") or "-"
                                st.text(f"Entrada: {turno.get('entrada')} | Salida: {salida}")
                             # Info resumen último turno
                            ultimoturno  = tx.turnos[-1]
                            estado_turno = "🚛 Dentro de planta" if ultimoturno.get('salida') is None else "✅ Ya salió"
                            asignado = "Sí" if getattr(tx,"asignado", False) else "No"
                            st.markdown(f"Última entrada: {ultimoturno.get('entrada')} | Estado: {estado_turno} | Asignado: {asignado}")
                        i +=1       
                else:
                    st.info("📭 No hay registros de otro transportista en este tipo de vehículo.")

# -----------------------------
# Menú Administrador
# -----------------------------
elif menu == "Administrador":
    st.sidebar.subheader("🔧🛠️ ADMINISTRADOR")
    password = st.sidebar.text_input("Contraseña:", type="password")
    if password == ADMIN_PASSWORD:
        accion_admin = st.sidebar.selectbox("Seleccione acción", [
            "Registrar transportista",
            "Ver turnos de todos",
            "Buscar por código o fecha",
            "Modificar transportista",
            "Eliminar turno individual",
            "Eliminar transportista",
            "Registrar turno manualmente",
            "Asignaciones",
            "Listado de asignaciones"
        ])

        # -----------------------------
        # Registrar transportista
        # -----------------------------
        if accion_admin == "Registrar transportista":
            with st.form("registrar"):
                codigo = st.text_input("Código:").strip().upper()
                nombre = st.text_input("Nombre:")
                placa = st.text_input("Placa:")
                compania = st.text_input("Compañía:")
                status = st.text_input("Status:")
                tonelaje = st.text_input("Tonelaje:")
                longitud = st.text_input("Longitud plataforma:")
                tipo = st.text_input("Tipo vehículo (MULAS, SENCILLOS, TRAILERES, PEQUEÑOS):").upper()
                cedula = st.text_input("Cédula:")
                celular = st.text_input("Número de celular:")
                observaciones = st.text_input("Observaciones:")
                submit = st.form_submit_button("Registrar transportista")
                if submit:
                    if not codigo:
                        st.warning("Ingrese un código.")
                    elif codigo in transportistas:
                        st.warning("⚠️ Ese código ya está registrado.")
                    else:
                        transportistas[codigo] = Transportista(
                            codigo, nombre, placa, compania, tipo, status, tonelaje, longitud, cedula, celular, observaciones
                        )
                        guardar_datos(transportistas)
                        st.success(f"✅ Transportista {codigo} registrado correctamente.")

        # -----------------------------
        # Ver turnos de todos
        # -----------------------------
        elif accion_admin == "Ver turnos de todos":
            #input opcional para fecha 
            fecha_bus = st.text_input("📅filtrar por fecha (YYY-MM-DD) opcional:").strip()
            
            st.markdown("**📌 Todos los transportistas con turnos:**")
            tipos_vehiculo = ["TRAILERES", "MULAS", "SENCILLOS", "PEQUEÑOS"]
            for tipo in tipos_vehiculo:
                transportistas_tipo = [
                     tt for tt in transportistas.values()
                     if (tt.tipo or "").strip().upper() == tipo and tt.turnos 
                ]
                if not transportistas_tipo:
                    st.info(f"❌ No hay transportistas con turnos para {tipo}")
                    continue 
                
                st.subheader(f"🚛 {tipo}")
                transportistas_tipo.sort(key=lambda x: datetime.strptime(x.turnos[-1]['entrada'], "%Y-%m-%d %H:%M:%S") if x.turnos else datetime.min)
                
                cols = st.columns(4)
                i = 0
                for tt in transportistas_tipo:
                    # filtrar turnos según fecha solo si fecha_bus no está vacía
                    if fecha_bus:
                        turnos_filtrados = [
                            turno for turno in tt.turnos
                            if turno.get('entrada', '').startswith(fecha_bus)
                ]
                    else:
                        turnos_filtrados = tt.turnos  # todos los turnos
                  
                    with cols[i % 4]:  
                     st.markdown(f"🟩 **{tt.codigo} - {tt.nombre} | Placa: {tt.placa}**")
                     if turnos_filtrados:
                       for turno in turnos_filtrados:
                            salida = turno.get("salida") or "-"
                            st.text(
                            f"Entrada: {turno.get('entrada')} | "
                            f"Salida: {salida}")
                     else: 
                        st.text("Sin turnos registrados")
                    i +=1
            st.divider()
        # -----------------------------
        # Buscar por código o fecha
        # -----------------------------
        elif accion_admin == "Buscar por código o fecha":
            codigo_bus = st.text_input("Código del transportista (opcional):").strip().upper()
            fecha_bus = st.text_input("Filtrar por fecha (YYYY-MM-DD) opcional:")
            
            st.markdown("**📌 Resultados de la búsqueda:**")
            
            tipos_vehiculo = ["TRAILERES", "MULAS", "SENCILLOS", "PEQUEÑOS"]
            for tipo in tipos_vehiculo:
                encontrados = [
                    tt for tt in transportistas.values()
                    if (not codigo_bus or tt.codigo == codigo_bus) and (tt.tipo or "").strip().upper() == tipo and tt.turnos
                ]
                if encontrados:
                    st.subheader(f"🚛 {tipo}")
                    #ordenar por ultimo turno 
                    encontrados.sort(key=lambda x: datetime.strptime(x.turnos[-1]['entrada'], "%Y-%m-%d %H:%M:%S"))
                    #mostrar en columnas de 4 
                    cols = st.columns(4)
                    i = 0 
                    for tt in encontrados: 
                        #filtrar turnos según  fecha 
                        turnos_filtrados = [
                            turno for turno in tt.turnos
                            if not fecha_bus or turno.get('entrada', '').startswith(fecha_bus)]
                        
                        if not turnos_filtrados:
                            continue  
                        
                        with cols[i % 4]:
                            st.markdown(f"🟩 **{tt.codigo} - {tt.nombre} | Placa: {tt.placa}**")
                            for turno in turnos_filtrados:
                                salida = turno.get("salida") or "-"
                                st.text(f"Entrada: {turno.get('entrada')} | "f"Salida: {salida}")
                        i +=1
                else:
                    st.info(f"❌ No hay transportistas con turnos para {tipo}")
            st.divider()
        # -----------------------------
        # Modificar transportista
        # -----------------------------
        elif accion_admin == "Modificar transportista":
            codigo_mod = st.text_input("Ingrese el código del transportista a modificar:").strip().upper()
            if codigo_mod in transportistas:
                tt = transportistas[codigo_mod]
                with st.form("modificar"):
                    nombre = st.text_input("Nombre:", value=tt.nombre)
                    placa = st.text_input("Placa:", value=tt.placa)
                    compania = st.text_input("Compañía:", value=tt.compania)
                    status = st.text_input("Status:", value=tt.status)
                    tonelaje = st.text_input("Tonelaje:", value=tt.tonelaje)
                    longitud = st.text_input("Longitud plataforma:", value=tt.longitud)
                    tipo = st.text_input("Tipo vehículo:", value=tt.tipo)
                    cedula = st.text_input("Cédula:", value=tt.cedula)
                    celular = st.text_input("Celular:", value=tt.celular)
                    observaciones = st.text_input("Observaciones:", value=tt.observaciones)
                    submit = st.form_submit_button("Guardar cambios")
                    if submit:
                        tt.nombre = nombre
                        tt.placa = placa
                        tt.compania = compania
                        tt.status = status
                        tt.tonelaje = tonelaje
                        tt.longitud = longitud
                        tt.tipo = tipo
                        tt.cedula = cedula
                        tt.celular = celular
                        tt.observaciones = observaciones
                        guardar_datos(transportistas)
                        st.success("✅ Transportista modificado correctamente.")
            elif codigo_mod:
                st.warning("⚠️ Código no encontrado.")

        # -----------------------------
        # Eliminar turno individual
        # -----------------------------
        elif accion_admin == "Eliminar turno individual":
            codigo_turno = st.text_input("Código del transportista:").strip().upper()
            if codigo_turno in transportistas:
                tt = transportistas[codigo_turno]
                if tt.turnos:
                    turnos_list = [f"{i+1}. Entrada: {turno.get('entrada')} | Salida: {turno.get('salida')}" for i, turno in enumerate(tt.turnos)]
                    turno_seleccionado = st.selectbox("Seleccione turno a eliminar:", turnos_list)
                    if st.button("Eliminar turno"):
                        index = int(turno_seleccionado.split(".")[0]) - 1
                        del tt.turnos[index]
                        guardar_datos(transportistas)
                        st.success("✅ Turno eliminado correctamente.")
                else:
                    st.info("No tiene turnos registrados.")
            elif codigo_turno:
                st.warning("⚠️ Código no encontrado.")

        # -----------------------------
        # Eliminar transportista
        # -----------------------------
        elif accion_admin == "Eliminar transportista":
            codigo_elim = st.text_input("Ingrese código del transportista a eliminar:").strip().upper()
            if codigo_elim in transportistas:
                tt = transportistas[codigo_elim]
                st.warning(f"⚠️ Está a punto de eliminar a {tt.codigo} - {tt.nombre}")
                if st.button("Eliminar transportista"):
                    del transportistas[codigo_elim]
                    guardar_datos(transportistas)
                    st.success("✅ Transportista eliminado correctamente.")
            elif codigo_elim:
                st.warning("⚠️ Código no encontrado.")

        # -----------------------------
        # Registrar turno manualmente
        # -----------------------------
        elif accion_admin == "Registrar turno manualmente":
            codigo_manual = st.text_input("Ingrese código del transportista:").strip().upper()
            if codigo_manual in transportistas:
                tt = transportistas[codigo_manual]
                st.write(f"✅ Transportista encontrado: {tt.nombre} ({tt.placa})")
                st.text(f"Placa: {tt.placa} | Compañía: {tt.compania} | Tipo: {tt.tipo}")
                st.text(f"Status: {tt.status} | Tonelaje: {tt.tonelaje} | Longitud: {tt.longitud}")
                st.text(f"Cédula: {tt.cedula} | Celular: {tt.celular} | Observaciones: {tt.observaciones}")
                
                #entrada manual 
                fecha_entrada = st.date_input("Fecha de entrada", date.today(), key="fecha_entrada_manual")
                hora_entrada = st.time_input("Hora de entrada", key="hora_entrada_manual") #sin valor por defecto 

                #salida opcional 
                st.markdown("**Fecha y hora de salida (opcional)**")
                fecha_salida = st.date_input("Fecha de salida", value=None, key="fecha_salida_manual")
                hora_salida = st.time_input("Hora de salida", value=None, key="hora_salida_manual")

                if st.button("Registrar turno"):
                    entrada_str = datetime.combine(fecha_entrada, hora_entrada).strftime("%Y-%m-%d %H:%M:%S")
                    salida_str = None
                    if fecha_salida and hora_salida:
                        salida_str = datetime.combine(fecha_salida, hora_salida).strftime("%Y-%m-%d %H:%M:%S")
                    tt.turnos.append({"entrada": entrada_str, "salida": salida_str})
                    guardar_datos(transportistas)
                    st.success("✅ Turno registrado correctamente.")
            elif codigo_manual:
                st.warning("⚠️ Código no encontrado.")

        # -----------------------------
        # Asignaciones (Agregar / Modificar / Eliminar / Ver todas)
        # -----------------------------
        elif accion_admin == "Asignaciones":
            st.subheader("📌 Gestión de asignaciones")
            accion_asig = st.selectbox("Seleccione acción:", ["Agregar", "Modificar", "Eliminar", "Ver todas"])

            codigo_asig = st.text_input("Ingrese código del transportista (opcional):").strip().upper()
            fecha_asig = st.text_input("Filtrar por fecha (YYY-MM-DD) opcional:").strip()
            
            if codigo_asig and codigo_asig not in transportistas:
                st.warning("⚠️ Código no encontrado.")
            else:
                # Agregar
                if accion_asig == "Agregar" and codigo_asig:
                    tt = transportistas[codigo_asig]
                    if not tt.turnos: 
                        st.warning("este transportista no tiene turnos registrados.")
                    else:
                        turno_selec = st.selectbox(
                            "seleccione turno de entrada para asignar:",
                            [t["entrada"] for t in tt.turnos]
                    )
                    asignacion_texto = st.text_input("Ingrese asignación:")
                    color = st.selectbox("Seleccione color:", ["rojo", "blanco", "azul"])
                    destino = st.text_input("Ingrese el destino:")
                    observacion = st.text_area("Ingrese las observaciones:")
                    
                    if st.button("Agregar asignación"):
                        if asignacion_texto:
                            nueva_asig = {
                                "texto": asignacion_texto,
                                "color": color,
                                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                              "destino": destino,
                              "turno": turno_selec, #Guardamos solo un turno 
                              "observacion": observacion,
                            }
                            "solo una asignacion por turno"
                            tt.asignaciones = [a for a in tt.asignaciones if a.get("turno") !=turno_selec]
                            tt.asignaciones.append(nueva_asig)
                            
                            tt.asignado = True
                            guardar_datos(transportistas)
                            st.success(f"✅ Asignación '{asignacion_texto}' agregada a {tt.codigo} - {tt.nombre}"
                                       f"(Turno: {turno_selec}) con color {color}."
                            )
                    else:
                            st.warning("Ingrese el texto de la asignación.")

                # Modificar asignación
                elif accion_asig == "Modificar" and codigo_asig:
                    tt = transportistas[codigo_asig]
                    if tt.asignaciones:
                        seleccion = st.selectbox("Seleccione asignación a modificar:", [f"{a['texto']} (turno: {a.get('turno','-')})" for a in tt.asignaciones])
                        index = next((i for i,a in enumerate(tt.asignaciones) if f"{a['texto']} (turno: {a.get('turno','-')})" == seleccion), None)
                        if index is not None:
                           asignacion_actual = tt.asignaciones[index]
                           nueva_asig = st.text_input("Ingrese nueva asignación:", asignacion_actual ["texto"])
                           nuevo_color = st.selectbox("Nuevo color:", ["rojo", "blanco", "azul"],
                                                   index= ["rojo","blanco","azul"].index (asignacion_actual["color"]))
                           nuevo_destino = st.text_input("Nuevo destino:",tt.asignaciones[index].get("destino",""))
                           nueva_obs = st.text_area("Observaciones:", asignacion_actual.get("observacion", ""))
                           turno_actual = asignacion_actual.get("turno", "")
                           nuevo_turno = st.selectbox( 
                           "Seleccione turno de entrada:",
                            [t["entrada"] for t in tt.turnos],
                            index=[t["entrada"] for t in tt.turnos].index(turno_actual) if turno_actual in [t["entrada"] for t in tt.turnos] else 0)
                        
                        if st.button("Modificar asignación"):
                            # Si cambia de turno, reemplazar asignación anterior de ese turno
                             tt.asignaciones = [a for i, a in enumerate(tt.asignaciones) if i != index and a.get("turno") != nuevo_turno]
                             tt.asignaciones.append({
                                "texto": nueva_asig,
                                "color": nuevo_color,
                               "destino": nuevo_destino,
                               "observacion": nueva_obs,
                               "turno": nuevo_turno,
                               "fecha": asignacion_actual["fecha"],  # mantengo fecha original
                         })
                        guardar_datos(transportistas)
                        st.success(
                                f"✅ Asignación modificada a '{nueva_asig}' con color {nuevo_color}, "
                                f"destino '{nuevo_destino}' y turno '{nuevo_turno}'."
                        )
                    else:
                        st.info("❌ No tiene asignaciones.")

                # Eliminar asignación
                elif accion_asig == "Eliminar" and codigo_asig:
                    tt = transportistas[codigo_asig]
                    if tt.asignaciones:
                        seleccion = st.selectbox("Seleccione asignación a eliminar:", [f"{a['texto']} (turno: {a.get('turno','-')})" for a in tt.asignaciones])
                        if st.button("Eliminar asignación"):
                            tt.asignaciones = [a for a in tt.asignaciones if f"{a['texto']} (Turno: {a.get('turno','-')})" != seleccion]
                            if not tt.asignaciones:
                                tt.asignado = False
                            guardar_datos(transportistas)
                            st.success(f"✅ Asignación '{seleccion}' eliminada.")
                    else:
                        st.info("❌ No tiene asignaciones.")

                # Ver todas las asignaciones (filtrado opcional)
                elif accion_asig == "Ver todas":
                    st.markdown("**📌 Todos los transportistas con asignaciones y turnos:**")
                    tipos_vehiculo = ["TRAILERES", "MULAS", "SENCILLOS", "PEQUEÑOS"]

                    for tipo in tipos_vehiculo:
                        transportistas_tipo = [tx for tx in transportistas.values() if (tx.tipo or "").strip().upper() == tipo and tx.turnos and (not codigo_asig or tx.codigo == codigo_asig)]
                        if transportistas_tipo:
                            st.subheader(f"🚛 {tipo}")

                            asignados = [tx for tx in transportistas_tipo if tx.asignaciones]
                            no_asignados = [tx for tx in transportistas_tipo if not tx.asignaciones]

                            asignados.sort(key=lambda x: datetime.strptime(x.turnos[-1]['entrada'], "%Y-%m-%d %H:%M:%S"))
                            no_asignados.sort(key=lambda x: datetime.strptime(x.turnos[-1]['entrada'], "%Y-%m-%d %H:%M:%S"))

                            for lista in [asignados, no_asignados]:
                                cols = st.columns(4)
                                i = 0
                                for tx in lista:
                                    with cols[i % 4]:
                                        if tx.asignaciones:
                                            for asig in tx.asignaciones:
                                                if fecha_asig and not asig["fecha"].startswith(fecha_asig):
                                                    continue
                                                icon = "🔴" if asig.get("color")=="rojo" else ("⚪" if asig.get("color")=="blanco" else "🔵")
                                                st.markdown(f"{icon} **{tx.codigo} - {tx.nombre} | Placa: {tx.placa}**")
                                            st.text(
                                                   f"Asig.: {asig.get('texto')} | destino: {asig.get('destino')} | "
                                                   f"Turno: {asig.get('turno','-')} | Fecha: {asig.get('fecha')}\n"
                                                   f"Obs.: {asig.get('observacion','')}"
                                        )
                                        else:
                                            st.markdown(f"🟩 **{tx.codigo} - {tx.nombre} | Placa: {tx.placa}**")
                                            st.text("Sin asignaciones")
                                    i += 1
                        else:
                            st.info(f"❌ No hay transportistas con turnos para {tipo}")

        # -----------------------------
        # Listado de asignaciones (nuevo)
        # -----------------------------
        elif accion_admin == "Listado de asignaciones":
            st.subheader("📋 Listado de todas las asignaciones (por tipo)")
            
            
            #filtros opcionales 
            codigo_filtro=st.text_input("Filtrar por código de transportista (opcional):").strip().upper()
            fecha_filtro = st.text_input("Filtrar por fecha (YYY-MM-DD) opcional:").strip()
            
            tipos_vehiculo = ["TRAILERES", "MULAS", "SENCILLOS", "PEQUEÑOS"]

            for tipo in tipos_vehiculo:
                transportistas_tipo = [
                tx for tx in transportistas.values() 
                if (tx.tipo or "").strip().upper() == tipo
                and tx.asignaciones 
                and (not codigo_filtro or tx.codigo == codigo_filtro)
                ]
                if transportistas_tipo:
                    st.subheader(f"🚛 {tipo}")
                    for tx in transportistas_tipo:
                        #Filtrar asignaciones por fecha si se especifica 
                        asignaciones_filtradas = [
                            a for a in tx.asignaciones 
                            if not fecha_filtro or a.get ("fecha","").startswith(fecha_filtro)
                        ]
                        if asignaciones_filtradas:
                            st.markdown(f"**{tx.codigo} - {tx.nombre} | Placa: {tx.placa}**")
                        for a in asignaciones_filtradas:
                            icon = "🔴" if a.get("color")=="rojo" else ("⚪" if a.get("color")=="blanco" else "🔵")
                            st.text(f"{icon} {a.get('texto')} - Destino: {a.get('destino')}  —  Fecha: {a.get('fecha')}  —  Color: {a.get('color')}")
                        st.divider()
                    else:
                       st.info(f"❌ No hay asignaciones para {tx.codigo} en la fecha indicada")
                else:
                    st.info(f"❌ No hay asignaciones para {tipo}")
    else:
        if password:
            st.warning("⚠️ Contraseña incorrecta.")
