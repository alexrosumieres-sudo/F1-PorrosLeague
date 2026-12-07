import streamlit as st
import pandas as pd
from streamlit_gsheets import GSheetsConnection
from datetime import datetime

# 1. CONFIGURACIONES BÁSICAS
PILOTOS_2026 = sorted([
    "Norris", "Piastri", "Antonelli", "Russell", "Verstappen", "Hadjar",
    "Leclerc", "Hamilton", "Albon", "Sainz Jr.", "Lawson", "Lindblad",
    "Alonso", "Stroll", "Ocon", "Bearman", "Bortoleto", "Hülkenberg",
    "Gasly", "Colapinto", "Perez", "Bottas"
])

EQUIPOS_2026 = sorted([
    "McLaren", "Mercedes", "Red Bull", "Ferrari", "Williams",
    "Racing Bulls", "Aston Martin", "Haas", "Audi", "Alpine", "Cadillac"
])

GPS = [
    "01. GP de Australia", "02. GP de China", "03. GP de Japón", "04. GP de Baréin",
    "05. GP de Arabia Saudita", "06. GP de Miami", "07. GP de Canadá", "08. GP de Mónaco",
    "09. GP de Barcelona-Cataluña", "10. GP de Austria", "11. GP de Gran Bretaña", "12. GP de Bélgica",
    "13. GP de Hungría", "14. GP de los Países Bajos", "15. GP de Italia", "16. GP de España (Madrid)",
    "17. GP de Azerbaiyán", "18. GP de Singapur", "19. GP de Estados Unidos", "20. GP de Ciudad de México",
    "21. GP de São Paulo", "22. GP de Las Vegas", "23. GP de Catar", "24. GP de Abu Dabi"
]

# --- CONFIGURACIÓN VISUAL F1 ---
EQUIPOS_DATA = {
    "McLaren": {"emoji": "🟠", "color": "#FF8000", "logo": "https://www.formula1.com/content/dam/fom-website/teams/2024/mclaren-logo.png"},
    "Ferrari": {"emoji": "🔴", "color": "#E80020", "logo": "https://www.formula1.com/content/dam/fom-website/teams/2024/ferrari-logo.png"},
    "Mercedes": {"emoji": "⚪", "color": "#27F4D2", "logo": "https://www.formula1.com/content/dam/fom-website/teams/2024/mercedes-logo.png"},
    "Aston Martin": {"emoji": "🟢", "color": "#229971", "logo": "https://www.formula1.com/content/dam/fom-website/teams/2024/aston-martin-logo.png"},
    "Red Bull": {"emoji": "🔵", "color": "#3671C6", "logo": "https://www.formula1.com/content/dam/fom-website/teams/2024/red-bull-racing-logo.png"},
    "Williams": {"emoji": "🔵", "color": "#64C4FF", "logo": "https://www.formula1.com/content/dam/fom-website/teams/2024/williams-logo.png"},
    "Racing Bulls": {"emoji": "🔵", "color": "#6692FF", "logo": "https://www.formula1.com/content/dam/fom-website/teams/2024/rb-logo.png"},
    "Haas": {"emoji": "⚪", "color": "#B6BABD", "logo": "https://www.formula1.com/content/dam/fom-website/teams/2024/haas-f1-team-logo.png"},
    "Alpine": {"emoji": "🔵", "color": "#0093CC", "logo": "https://www.formula1.com/content/dam/fom-website/teams/2024/alpine-logo.png"},
    "Audi": {"emoji": "🔘", "color": "#F50A25", "logo": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/..."},
    "Cadillac": {"emoji": "🟡", "color": "#FFD700", "logo": "https://media.formula1.com/image/upload/..."}
}

PILOTO_A_EQUIPO = {
    "Norris": "McLaren", "Piastri": "McLaren", "Antonelli": "Mercedes", "Russell": "Mercedes",
    "Verstappen": "Red Bull", "Hadjar": "Red Bull", "Leclerc": "Ferrari", "Hamilton": "Ferrari",
    "Albon": "Williams", "Sainz Jr.": "Williams", "Lawson": "Racing Bulls", "Lindblad": "Racing Bulls",
    "Alonso": "Aston Martin", "Stroll": "Aston Martin", "Ocon": "Haas", "Bearman": "Haas",
    "Bortoleto": "Audi", "Hülkenberg": "Audi", "Gasly": "Alpine", "Colapinto": "Alpine",
    "Perez": "Cadillac", "Bottas": "Cadillac"
}

PILOTOS_CON_EMOJI = ["- Seleccionar -"] + [f"{EQUIPOS_DATA[PILOTO_A_EQUIPO[p]]['emoji']} {p}" for p in PILOTOS_2026]

OPCIONES_PILOTOS = ["- Seleccionar -"] + PILOTOS_2026
OPCIONES_EQUIPOS = ["- Seleccionar -"] + EQUIPOS_2026
OPCIONES_BINARIAS = ["- Seleccionar -", "SI", "NO"]
POSICIONES_CARRERA = ["- Seleccionar -", "DNF"] + [str(i) for i in range(1, 23)]

FECHA_LIMITE_TEMPORADA = datetime(2026, 3, 8, 5, 0)
MUNDIAL_BLOQUEADO = datetime.now() > FECHA_LIMITE_TEMPORADA

# 2. FUNCIONES DE CÁLCULO
def calcular_puntos_gp(u_preds, gp_results, detalle=False):
    pts = 0.0
    desglose = {"Qualy": 0.0, "Sprint": 0.0, "Carrera": 0.0, "Extras": 0.0}
    if u_preds.empty or gp_results.empty:
        return desglose if detalle else 0.0

    real_q = gp_results[gp_results['Variable'].str.contains('Q')].sort_values('Variable')['Valor'].tolist()
    real_s = gp_results[gp_results['Variable'].str.contains('S')].sort_values('Variable')['Valor'].tolist()
    real_c = gp_results[gp_results['Variable'].str.contains('C')].sort_values('Variable')['Valor'].tolist()

    for _, row in u_preds.iterrows():
        var, val_p = row['Variable'], row['Valor']
        res_row = gp_results[gp_results['Variable'] == var]
        if res_row.empty:
            continue
        val_r = res_row.iloc[0]['Valor']
        puntos_esta_var = 0.0
        if var.startswith('Q') or var.startswith('C'):
            lista_real = real_q if var.startswith('Q') else real_c
            try:
                pos_pred = int(var[1:])
                if val_p == val_r:
                    puntos_esta_var = 2.0
                elif val_p in lista_real:
                    pos_real = lista_real.index(val_p) + 1
                    puntos_esta_var = 1.5 if abs(pos_pred - pos_real) == 1 else 0.5
            except:
                pass
            if var.startswith('Q'):
                desglose["Qualy"] += puntos_esta_var
            else:
                desglose["Carrera"] += puntos_esta_var
        elif var.startswith('S'):
            if val_p == val_r:
                puntos_esta_var = 1.0
            desglose["Sprint"] += puntos_esta_var
        elif var in ['Alonso', 'Sainz']:
            try:
                if str(val_p) == str(val_r):
                    puntos_esta_var = 2.0
                elif val_p != "DNF" and val_r != "DNF" and abs(int(val_p) - int(val_r)) == 1:
                    puntos_esta_var = 1.0
            except:
                pass
            desglose["Extras"] += puntos_esta_var
        elif var in ['Safety', 'RedFlag']:
            if str(val_p).lower() == str(val_r).lower():
                puntos_esta_var = 2.0
            desglose["Extras"] += puntos_esta_var
        pts += puntos_esta_var
    return desglose if detalle else pts

def calcular_puntos_mundial(u_preds_temp, mundial_results):
    pts = 0.0
    if u_preds_temp.empty or mundial_results.empty:
        return 0.0
    real_p = mundial_results[mundial_results['Variable'].str.startswith('P')].sort_values('Variable')['Valor'].tolist()
    real_e = mundial_results[mundial_results['Variable'].str.startswith('E')].sort_values('Variable')['Valor'].tolist()
    for _, row in u_preds_temp.iterrows():
        var, val_p = row['Variable'], row['Valor']
        res_row = mundial_results[mundial_results['Variable'] == var]
        if res_row.empty:
            continue
        val_r = res_row.iloc[0]['Valor']
        try:
            pos_pred = int(var[1:])
            if val_p == val_r:
                pts += 5.0
            else:
                if var.startswith('P') and val_p in real_p:
                    pos_real = real_p.index(val_p) + 1
                    distancia = abs(pos_pred - pos_real)
                    if distancia == 1:
                        pts += 2.0
                    elif distancia == 2:
                        pts += 1.0
                elif var.startswith('E') and val_p in real_e:
                    pos_real = real_e.index(val_p) + 1
                    if abs(pos_pred - pos_real) == 1:
                        pts += 2.0
        except:
            pass

    return pts

def calcular_desviacion_mundial(u_preds_temp, mundial_results):
    if u_preds_temp.empty or mundial_results.empty:
        return None
    
    # Diccionario con la posición real: {'Verstappen': 1, 'McLaren': 1, ...}
    mapa_real = {r['Valor']: int(r['Variable'][1:]) for _, r in mundial_results.iterrows()}
    
    desv_pilotos = 0
    desv_equipos = 0
    
    for _, row in u_preds_temp.iterrows():
        var, val_p = row['Variable'], row['Valor']
        pos_pred = int(var[1:])
        if val_p in mapa_real:
            diff = abs(pos_pred - mapa_real[val_p])
            if var.startswith('P'):
                desv_pilotos += diff
            elif var.startswith('E'):
                desv_equipos += diff
                
    return {"Pilotos": desv_pilotos, "Equipos": desv_equipos, "Total": desv_pilotos + desv_equipos}

def get_idx_emoji(pilot_name):
    if pilot_name == "- Seleccionar -":
        return 0
    for i, p_emoji in enumerate(PILOTOS_CON_EMOJI):
        if p_emoji.endswith(pilot_name):
            return i
    return 0

# 3. INTERFAZ Y LOGIN
st.set_page_config(page_title="F1 Porra 2026", page_icon="🏎️", layout="wide")

# --- INYECCIÓN DE CSS F1 ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&display=swap');
    h1, h2, h3 { font-family: 'Orbitron', sans-serif !important; text-transform: uppercase; font-style: italic; color: #e10600 !important; border-left: 8px solid #e10600; padding-left: 15px; margin-top: 20px; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] { background-color: #15151e; border-radius: 4px 20px 0px 0px; color: white; padding: 10px 20px; }
    .stTabs [aria-selected="true"] { border-bottom: 4px solid #e10600 !important; background-color: #1e1e27; }
    [data-testid="stMetricValue"] { font-family: 'Orbitron', sans-serif; color: #00ff00 !important; background: black; padding: 10px; border-radius: 5px; border: 1px solid #e10600; }
    .stForm { border: 1px solid #333 !important; border-top: 4px solid #e10600 !important; }
    </style>
    """, unsafe_allow_html=True)

conn = st.connection("gsheets", type=GSheetsConnection)

def leer_datos(pestana):
    try: return conn.read(worksheet=pestana, ttl=0)
    except: return pd.DataFrame()

if 'auth' not in st.session_state: st.session_state.auth = False

if not st.session_state.auth:
    st.title("🏎️ F1 Pro Predictor")
    tab_login, tab_registro = st.tabs(["🔐 Entrar", "📝 Registrarse"])
    with tab_login:
        with st.form("Login"):
            u = st.text_input("Usuario")
            p = st.text_input("Contraseña", type="password")
            if st.form_submit_button("Entrar"):
                df_u = leer_datos("Usuarios")
                if not df_u.empty and u in df_u['Usuario'].values:
                    user_row = df_u[df_u['Usuario']==u]
                    if p == str(user_row['Password'].values[0]):
                        st.session_state.auth, st.session_state.user = True, u
                        st.session_state.rol = user_row['Rol'].values[0]
                        st.rerun()
                st.error("Usuario o contraseña incorrectos")
    with tab_registro:
        with st.form("Registro"):
            new_u = st.text_input("Nombre de Piloto (Usuario)")
            new_p = st.text_input("Contraseña", type="password")
            fav_team = st.selectbox("Tu Escudería Favorita", list(EQUIPOS_DATA.keys()))
            confirm_p = st.text_input("Confirma contraseña", type="password")
            if st.form_submit_button("🏎️ Unirse a la Parrilla"):
                df_u = leer_datos("Usuarios")
                if not new_u or not new_p: st.warning("Rellena todo.")
                elif new_p != confirm_p: st.error("Passwords no coinciden.")
                elif not df_u.empty and new_u in df_u['Usuario'].values: st.error("El usuario ya existe")
                else:
                    nuevo_reg = pd.DataFrame([{"Usuario": new_u, "Password": new_p, "Rol": "user", "Equipo": fav_team}])
                    conn.update(worksheet="Usuarios", data=pd.concat([df_u, nuevo_reg], ignore_index=True))
                    st.success("✅ ¡Fichaje completado!")

else:
    # 4. CARGA DE DATOS
    df_p = leer_datos("Predicciones")
    df_r = leer_datos("Resultados")
    df_temp = leer_datos("Temporada")
    df_cal = leer_datos("Calendario")
    df_r_mundial = leer_datos("ResultadosMundial")
    SPRINT_GPS = ["02. GP de China", "06. GP de Miami", "07. GP de Canadá", "11. GP de Gran Bretaña", "14. GP de los Países Bajos", "18. GP de Singapur"]

    if df_p.empty: df_p = pd.DataFrame(columns=['Usuario', 'GP', 'Variable', 'Valor'])
    if df_r.empty: df_r = pd.DataFrame(columns=['GP', 'Variable', 'Valor'])
    if df_temp.empty: df_temp = pd.DataFrame(columns=['Usuario', 'Variable', 'Valor'])
    if df_cal.empty: df_cal = pd.DataFrame(columns=['GP', 'LimiteQualy', 'LimiteSprint', 'LimiteCarrera'])

    # --- LÓGICA DE BARRA LATERAL Y BLOQUEO CON COUNTDOWN ---
    st.sidebar.title(f"Piloto: {st.session_state.user}")
    gp_sel = st.sidebar.selectbox("Gran Premio", GPS)
    
    es_sprint = gp_sel in SPRINT_GPS
    cal_row = df_cal[df_cal['GP'] == gp_sel]
    now = datetime.now()

    q_bloq, s_bloq, c_bloq = False, False, False
    
    if not cal_row.empty:
        q_lim = pd.to_datetime(cal_row.iloc[0]['LimiteQualy'])
        c_lim = pd.to_datetime(cal_row.iloc[0]['LimiteCarrera'])
        
        def obtener_countdown(fecha_limite):
            diff = fecha_limite - now
            if diff.total_seconds() <= 0: return "🔴 Cerrada"
            dias = diff.days
            horas, rem = divmod(diff.seconds, 3600)
            minutos, _ = divmod(rem, 60)
            if dias > 0: return f"🟢 Cierra en {dias}d {horas}h"
            elif horas > 0: return f"⏳ ¡Date prisa! Cierra en {horas}h {minutos}m"
            else: return f"🔥 ¡ÚLTIMOS MINUTOS! {minutos}m restantes"

        q_bloq = now > q_lim
        c_bloq = now > c_lim

        st.sidebar.markdown("---")
        st.sidebar.subheader("⏱️ Clasificación")
        st.sidebar.markdown(f"**{obtener_countdown(q_lim)}**")
        
        if es_sprint:
            s_lim = pd.to_datetime(cal_row.iloc[0]['LimiteSprint'])
            s_bloq = now > s_lim
            st.sidebar.subheader("🏎️ Sprint")
            st.sidebar.markdown(f"**{obtener_countdown(s_lim)}**")

        st.sidebar.subheader("🏁 Carrera")
        st.sidebar.markdown(f"**{obtener_countdown(c_lim)}**")
        st.sidebar.markdown("---")
    else:
        st.sidebar.warning("⚠️ Horarios no configurados")

    if st.sidebar.button("Cerrar Sesión"):
        st.session_state.auth = False
        st.rerun()

    # --- DEFINICIÓN DE PESTAÑAS ---
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["✍️ Mis Apuestas", "📊 Clasificación", "🏆 Mundial", "⚙️ Admin", "🔍 El Muro", "⚔️ Duelo 1 vs 1"])

    with tab1:
        st.header(f"✍️ Predicciones - {gp_sel}")
        if st.session_state.rol == 'admin':
            st.warning("⚠️ Los administradores no apuestan.")
        else:
            user_gp_preds = df_p[(df_p['Usuario'] == st.session_state.user) & (df_p['GP'] == gp_sel)]
            def get_val(var):
                match = user_gp_preds[user_gp_preds['Variable'] == var]
                return match.iloc[0]['Valor'] if not match.empty else "- Seleccionar -"

            with st.form("form_gp_global"):
                st.subheader("⏱️ Clasificación (Top 5)")
                cq = st.columns(5)
                q_res_raw = [cq[i].selectbox(f"P{i+1} Q", PILOTOS_CON_EMOJI, index=get_idx_emoji(get_val(f"Q{i+1}")), key=f"q_u_{i}", disabled=q_bloq) for i in range(5)]
                
                s_res_raw = []
                if es_sprint:
                    st.divider()
                    st.subheader("🏎️ Carrera Sprint (Top 3)")
                    cs = st.columns(3)
                    s_res_raw = [cs[i].selectbox(f"P{i+1} S", PILOTOS_CON_EMOJI, index=get_idx_emoji(get_val(f"S{i+1}")), key=f"s_u_{i}", disabled=s_bloq) for i in range(3)]

                st.divider()
                st.subheader("🏁 Carrera y Extras")
                cc1, cc2 = st.columns(2)
                with cc1:
                    c_res_raw = [st.selectbox(f"P{i+1} Carrera", PILOTOS_CON_EMOJI, index=get_idx_emoji(get_val(f"C{i+1}")), key=f"c_u_{i}", disabled=c_bloq) for i in range(5)]
                with cc2:
                    alo = st.selectbox("Pos. Alonso", POSICIONES_CARRERA, index=POSICIONES_CARRERA.index(get_val("Alonso")), disabled=c_bloq)
                    sai = st.selectbox("Pos. Sainz Jr.", POSICIONES_CARRERA, index=POSICIONES_CARRERA.index(get_val("Sainz")), disabled=c_bloq)
                    saf = st.selectbox("¿Safety Car?", OPCIONES_BINARIAS, index=OPCIONES_BINARIAS.index(get_val("Safety")), disabled=c_bloq)
                    red = st.selectbox("¿Bandera Roja?", OPCIONES_BINARIAS, index=OPCIONES_BINARIAS.index(get_val("RedFlag")), disabled=c_bloq)

                if st.form_submit_button("💾 Guardar Todo"):
                    # Limpiar emojis para guardar solo el nombre
                    q_res = [p.split(" ", 1)[-1] for p in q_res_raw]
                    s_res = [p.split(" ", 1)[-1] for p in s_res_raw]
                    c_res = [p.split(" ", 1)[-1] for p in c_res_raw]
                    
                    if "- Seleccionar -" in q_res + s_res + c_res + [alo, sai, saf, red]:
                        st.error("⚠️ Rellena todos los campos.")
                    else:
                        data = []
                        for i, v in enumerate(q_res): data.append({"Usuario": st.session_state.user, "GP": gp_sel, "Variable": f"Q{i+1}", "Valor": v})
                        for i, v in enumerate(s_res): data.append({"Usuario": st.session_state.user, "GP": gp_sel, "Variable": f"S{i+1}", "Valor": v})
                        for i, v in enumerate(c_res): data.append({"Usuario": st.session_state.user, "GP": gp_sel, "Variable": f"C{i+1}", "Valor": v})
                        data.extend([{"Usuario": st.session_state.user, "GP": gp_sel, "Variable": "Alonso", "Valor": alo},
                                     {"Usuario": st.session_state.user, "GP": gp_sel, "Variable": "Sainz", "Valor": sai},
                                     {"Usuario": st.session_state.user, "GP": gp_sel, "Variable": "Safety", "Valor": saf},
                                     {"Usuario": st.session_state.user, "GP": gp_sel, "Variable": "RedFlag", "Valor": red}])
                        df_p = pd.concat([df_p[~((df_p['Usuario'] == st.session_state.user) & (df_p['GP'] == gp_sel))], pd.DataFrame(data)])
                        conn.update(worksheet="Predicciones", data=df_p)
                        st.success("✅ ¡Guardado!")

    with tab2:
        # --- ESTILOS CSS PEDESTAL + RACE CONTROL ---
        st.markdown("""
            <style>
            .podium-container { display: flex; align-items: flex-end; justify-content: center; gap: 10px; padding: 40px 0 20px 0; }
            .podium-card { 
                text-align: center; padding: 20px 10px; border-radius: 10px 10px 5px 5px; 
                background: #1a1a24; width: 100%; display: flex; flex-direction: column;
                justify-content: space-between; box-shadow: 0 10px 30px rgba(0,0,0,0.5); position: relative;
            }
            .p1 { height: 320px; border-top: 8px solid #FFD700; z-index: 2; }
            .p2 { height: 260px; border-top: 8px solid #C0C0C0; opacity: 0.9; }
            .p3 { height: 230px; border-top: 8px solid #CD7F32; opacity: 0.8; }
            
            .podium-card h2, .podium-card h3, .podium-card p, .podium-card div { 
                border-left: none !important; padding-left: 0 !important; margin: 0 !important; font-style: normal !important;
            }
            .rank-label { font-size: 2.2em; font-weight: 900; color: #fff; font-family: 'Orbitron'; }
            .driver-name { font-size: 1.3em; color: #ffffff; font-weight: 700; margin-top: 15px !important; }
            .points-label { font-size: 1.5em; color: #00ff00; font-weight: 900; font-family: 'Orbitron'; padding-bottom: 15px !important; }

            /* Estilo para las filas de clasificación y Race Control */
            .driver-card { 
                display: flex; align-items: center; justify-content: space-between; 
                padding: 12px 25px; margin: 10px 0; border-radius: 5px; 
                background: #15151e; border-left: 10px solid; color: white;
            }
            .telemetry-box { display: flex; gap: 15px; font-size: 0.85em; opacity: 0.8; margin-right: 20px; }
            .telemetry-box b { color: #e10600; }
            </style>
        """, unsafe_allow_html=True)

        subtab_gen, subtab_gp, subtab_desv = st.tabs(["🌎 CLASIFICACIÓN MUNDIAL", "🏁 RACE CONTROL", "🎯 DESVIACIÓN MUNDIAL"])

        # --- LÓGICA DE DATOS ---
        df_users_ranking = leer_datos("Usuarios")
        if not df_users_ranking.empty:
            participantes = df_users_ranking[df_users_ranking['Rol'] == 'user']['Usuario'].unique()
            
            def get_team_info(usuario):
                row = df_users_ranking[df_users_ranking['Usuario'] == usuario]
                team = row['Equipo'].values[0] if not row.empty and 'Equipo' in row.columns else "McLaren"
                return EQUIPOS_DATA.get(team, EQUIPOS_DATA["McLaren"])

        # --- SUBPESTAÑA 1: MUNDIAL ---
        with subtab_gen:
            ranking_list = []
            for u in participantes:
                p_gps = sum([calcular_puntos_gp(df_p[(df_p['Usuario']==u) & (df_p['GP']==g)], df_r[df_r['GP']==g]) for g in GPS])
                p_mundial = calcular_puntos_mundial(df_temp[df_temp['Usuario']==u], df_r_mundial)
                ranking_list.append({"Piloto": u, "TOTAL": p_gps + p_mundial})
            
            df_final = pd.DataFrame(ranking_list).sort_values("TOTAL", ascending=False)

            if not df_final.empty:
                top_3 = df_final.head(3).to_dict('records')
                st.markdown('<div class="podium-container">', unsafe_allow_html=True)
                cols = st.columns([1, 1.2, 1])
                orden = [{"idx": 1, "css": "p2", "lbl": "P2"}, {"idx": 0, "css": "p1", "lbl": "P1"}, {"idx": 2, "css": "p3", "lbl": "P3"}]
                
                for i, c in enumerate(orden):
                    if c["idx"] < len(top_3):
                        d = top_3[c["idx"]]
                        team = get_team_info(d['Piloto'])
                        with cols[i]:
                            st.markdown(f"""
                                <div class="podium-card {c['css']}">
                                    <div class="rank-label">{c['lbl']}</div>
                                    <div style="flex-grow: 1; display: flex; align-items: center; justify-content: center;">
                                        <img src="{team['logo']}" width="80">
                                    </div>
                                    <div class="driver-name">{d['Piloto']}</div>
                                    <div class="points-label">{int(d['TOTAL'])} PTS</div>
                                </div>
                            """, unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
                st.divider()

                if len(df_final) > 3:
                    for i, row in df_final.iloc[3:].iterrows():
                        team = get_team_info(row['Piloto'])
                        st.markdown(f"""
                            <div class="driver-card" style="border-left-color: {team['color']};">
                                <div style="display:flex; align-items:center; gap:20px;">
                                    <span style="font-family:Orbitron; font-size:1.6em; width:45px; font-weight:800;">{list(df_final['Piloto']).index(row['Piloto'])+1}</span>
                                    <img src="{team['logo']}" width="40">
                                    <span style="font-size:1.2em; font-weight:700;">{row['Piloto']}</span>
                                </div>
                                <div style="text-align:right;">
                                    <span style="font-family:Orbitron; color:#00ff00; font-size:1.4em; font-weight:800;">{int(row['TOTAL'])} PTS</span>
                                </div>
                            </div>
                        """, unsafe_allow_html=True)

        # --- SUBPESTAÑA 2: RACE CONTROL (GP ESPECÍFICO) ---
        with subtab_gp:
            gp_sel_rank = st.selectbox("Analizar Gran Premio:", GPS, key="gp_rank_control")
            res_real = df_r[df_r['GP'] == gp_sel_rank]
            
            if res_real.empty:
                st.info("📢 Resultados no disponibles. Esperando a que el Admin publique los datos oficiales.")
            else:
                detalles_gp = []
                for u in participantes:
                    # Usamos detalle=True para el desglose
                    d = calcular_puntos_gp(df_p[(df_p['Usuario']==u) & (df_p['GP']==gp_sel_rank)], res_real, detalle=True)
                    detalles_gp.append({"Piloto": u, **d, "Total": sum(d.values())})
                
                df_det = pd.DataFrame(detalles_gp).sort_values("Total", ascending=False)
                
                for i, r in df_det.iterrows():
                    team = get_team_info(r['Piloto'])
                    pos = list(df_det['Piloto']).index(r['Piloto']) + 1
                    
                    st.markdown(f"""
                        <div class="driver-card" style="border-left-color: {team['color']}; background: #0e0e12; margin: 5px 0;">
                            <div style="display:flex; align-items:center; gap:15px; flex-grow:1;">
                                <span style="font-family:Orbitron; font-size:1.2em; width:30px; opacity:0.6;">{pos}</span>
                                <img src="{team['logo']}" width="30">
                                <span style="font-weight:700;">{r['Piloto']}</span>
                            </div>
                            <div class="telemetry-box">
                                <span>Q:<b>{r['Qualy']}</b></span>
                                <span>S:<b>{r['Sprint']}</b></span>
                                <span>C:<b>{r['Carrera']}</b></span>
                                <span>+:<b>{r['Extras']}</b></span>
                            </div>
                            <div style="color:#00ff00; font-weight:800; font-family:Orbitron; font-size:1.1em; width:90px; text-align:right;">
                                {int(r['Total'])} PTS
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
        # --- SUBPESTAÑA 3: DESVIACIÓN MUNDIAL (MENOS ES MEJOR) ---
        with subtab_desv:
            st.subheader("🎯 Ranking por Precisión (Menor desviación gana)")
            st.caption("Suma de puestos de diferencia entre tu predicción y la clasificación real final (0 = pleno absoluto).")
            
            if df_r_mundial.empty:
                st.info("📢 Aún no se han publicado los resultados finales del Mundial.")
            else:
                lista_desv = []
                for u in participantes:
                    res_d = calcular_desviacion_mundial(df_temp[df_temp['Usuario'] == u], df_r_mundial)
                    if res_d is not None:
                        lista_desv.append({"Piloto": u, **res_d})
                
                if not lista_desv:
                    st.warning("No hay predicciones del Mundial registradas.")
                else:
                    # Ordenamos de MENOR a MAYOR desviación (ascending=True)
                    df_desv = pd.DataFrame(lista_desv).sort_values("Total", ascending=True).reset_index(drop=True)
                    
                    for idx, r in df_desv.iterrows():
                        team = get_team_info(r['Piloto'])
                        pos = idx + 1
                        medalla = "🥇" if pos == 1 else ("🥈" if pos == 2 else ("🥉" if pos == 3 else f"{pos}º"))
                        
                        st.markdown(f"""
                            <div class="driver-card" style="border-left-color: {team['color']}; background: #0e0e12; margin: 8px 0;">
                                <div style="display:flex; align-items:center; gap:15px; flex-grow:1;">
                                    <span style="font-family:Orbitron; font-size:1.3em; width:40px;">{medalla}</span>
                                    <img src="{team['logo']}" width="32">
                                    <span style="font-weight:700; font-size:1.1em;">{r['Piloto']}</span>
                                </div>
                                <div class="telemetry-box" style="color:#9CA3AF; opacity:1;">
                                    <span>Pilotos: <b style="color:#F3F4F6;">+{r['Pilotos']}</b></span>
                                    <span>Equipos: <b style="color:#F3F4F6;">+{r['Equipos']}</b></span>
                                </div>
                                <div style="color:#38BDF8; font-weight:800; font-family:Orbitron; font-size:1.2em; width:110px; text-align:right;">
                                    +{int(r['Total'])} POS
                                </div>
                            </div>
                        """, unsafe_allow_html=True)

    with tab3:
        st.header("🏆 Mundial de Temporada")
        if st.session_state.rol == 'admin':
            st.warning("⚠️ Los administradores no participan en el Mundial.")
        else:
            if MUNDIAL_BLOQUEADO:
                st.info("🔒 El mercado de fichajes está cerrado. Estas son tus apuestas:")
                df_u_temp = df_temp[df_temp['Usuario'] == st.session_state.user]
                if not df_u_temp.empty:
                    st.dataframe(df_u_temp[['Variable', 'Valor']], use_container_width=True, hide_index=True)
                else:
                    st.error("No realizaste predicciones antes del cierre.")
            else:
                st.success(f"⏳ Tienes hasta el {FECHA_LIMITE_TEMPORADA.strftime('%d/%m %H:%M')} para configurar tu parrilla.")
                df_u_temp = df_temp[df_temp['Usuario'] == st.session_state.user]
                
                with st.form("form_mundial_completo"):
                    c_pil, c_equ = st.columns(2)
                    
                    with c_pil:
                        st.subheader("👤 Top Pilotos")
                        res_p_raw = []
                        for i in range(22):
                            v_actual = df_u_temp[df_u_temp['Variable'] == f"P{i+1}"]['Valor'].values
                            idx = get_idx_emoji(v_actual[0]) if len(v_actual)>0 else 0
                            res_p_raw.append(st.selectbox(f"P{i+1}", PILOTOS_CON_EMOJI, index=idx, key=f"m_p_{i}"))
                    
                    with c_equ:
                        st.subheader("🏎️ Top Equipos")
                        res_e = []
                        for i in range(11):
                            v_actual = df_u_temp[df_u_temp['Variable'] == f"E{i+1}"]['Valor'].values
                            idx = (EQUIPOS_2026.index(v_actual[0])+1) if (len(v_actual)>0 and v_actual[0] in EQUIPOS_2026) else 0
                            res_e.append(st.selectbox(f"E{i+1}", ["- Seleccionar -"] + EQUIPOS_2026, index=idx, key=f"m_e_{i}"))
                    
                    if st.form_submit_button("💾 Guardar Mundial 2026"):
                        # Limpiamos emojis
                        res_p = [p.split(" ", 1)[-1] for p in res_p_raw]
                        if "- Seleccionar -" in res_p or "- Seleccionar -" in res_e:
                            st.error("⚠️ Debes completar todas las posiciones.")
                        elif len(set(res_p)) < 22 or len(set(res_e)) < 11:
                            st.error("⚠️ ¡Hay duplicados! Revisa que no hayas repetido pilotos o equipos.")
                        else:
                            new_m = []
                            for i, v in enumerate(res_p): new_m.append({"Usuario": st.session_state.user, "Variable": f"P{i+1}", "Valor": v})
                            for i, v in enumerate(res_e): new_m.append({"Usuario": st.session_state.user, "Variable": f"E{i+1}", "Valor": v})
                            df_temp = pd.concat([df_temp[df_temp['Usuario'] != st.session_state.user], pd.DataFrame(new_m)])
                            conn.update(worksheet="Temporada", data=df_temp)
                            st.success("✅ ¡Mundial guardado! Nos vemos en Abu Dabi.")


    with tab4:
        if st.session_state.rol == 'admin':
            adm_gp, adm_final, adm_fechas = st.tabs(["🏁 Resultados GP", "🌎 Mundial Final", "📅 Fechas Límite"])
            
            with adm_gp:
                st.subheader(f"Publicar Resultados Reales: {gp_sel}")
                with st.form("admin_gp_results"):
                    ac1, ac2 = st.columns(2)
                    with ac1:
                        st.markdown("**Top 5 Clasificación**")
                        aq_raw = [st.selectbox(f"Q{i+1} Real", PILOTOS_CON_EMOJI, index=0, key=f"arq{i}") for i in range(5)]
                        st.markdown("**Top 5 Carrera**")
                        ac_raw = [st.selectbox(f"C{i+1} Real", PILOTOS_CON_EMOJI, index=0, key=f"arc{i}") for i in range(5)]
                    
                    with ac2:
                        st.markdown("**Eventos y Españoles**")
                        res_alo = st.selectbox("Alonso Real", POSICIONES_CARRERA, index=0, key="ara_adm")
                        res_sai = st.selectbox("Sainz Real", POSICIONES_CARRERA, index=0, key="ars_adm")
                        res_sf = st.selectbox("Safety / VSC Real", OPCIONES_BINARIAS, index=0, key="arsf_adm")
                        res_rf = st.selectbox("Red Flag Real", OPCIONES_BINARIAS, index=0, key="arrf_adm")
                        
                        as_raw = []
                        if es_sprint:
                            st.markdown("---")
                            st.markdown("**Top 3 Sprint**")
                            as_raw = [st.selectbox(f"S{i+1} Real", PILOTOS_CON_EMOJI, index=0, key=f"arsprint{i}") for i in range(3)]
                    
                    if st.form_submit_button("📢 Publicar Resultados"):
                        # Limpiamos los emojis antes de guardar en la base de datos
                        aq = [v.split(" ", 1)[-1] for v in aq_raw]
                        ac = [v.split(" ", 1)[-1] for v in ac_raw]
                        as_res = [v.split(" ", 1)[-1] for v in as_raw]
                        
                        check_list = aq + ac + as_res + [res_alo, res_sai, res_sf, res_rf]
                        if "- Seleccionar -" in check_list:
                            st.error("⚠️ Error: Selecciona todos los resultados.")
                        else:
                            r_data = []
                            for i, v in enumerate(aq): r_data.append({"GP": gp_sel, "Variable": f"Q{i+1}", "Valor": v})
                            for i, v in enumerate(ac): r_data.append({"GP": gp_sel, "Variable": f"C{i+1}", "Valor": v})
                            for i, v in enumerate(as_res): r_data.append({"GP": gp_sel, "Variable": f"S{i+1}", "Valor": v})
                            r_data.extend([
                                {"GP": gp_sel, "Variable": "Alonso", "Valor": res_alo},
                                {"GP": gp_sel, "Variable": "Sainz", "Valor": res_sai},
                                {"GP": gp_sel, "Variable": "Safety", "Valor": res_sf},
                                {"GP": gp_sel, "Variable": "RedFlag", "Valor": res_rf}
                            ])
                            df_r = pd.concat([df_r[df_r['GP'] != gp_sel], pd.DataFrame(r_data)])
                            conn.update(worksheet="Resultados", data=df_r)
                            st.success(f"✅ Resultados de {gp_sel} publicados.")
                            st.balloons()

            with adm_final:
                st.subheader("Resultados Finales del Campeonato")
                with st.form("admin_mundial_final"):
                    am1, am2 = st.columns(2)
                    f_p_raw = [am1.selectbox(f"P{i+1} Mundial", PILOTOS_CON_EMOJI, index=0, key=f"fin_p_{i}") for i in range(22)]
                    f_e = [am2.selectbox(f"E{i+1} Mundial", OPCIONES_EQUIPOS, index=0, key=f"fin_e_{i}") for i in range(11)]
                    if st.form_submit_button("🏆 Publicar Mundial Final"):
                        f_p = [v.split(" ", 1)[-1] for v in f_p_raw]
                        if "- Seleccionar -" in f_p or "- Seleccionar -" in f_e:
                            st.error("⚠️ Parrilla incompleta.")
                        else:
                            m_f = []
                            for i, v in enumerate(f_p): m_f.append({"Variable": f"P{i+1}", "Valor": v})
                            for i, v in enumerate(f_e): m_f.append({"Variable": f"E{i+1}", "Valor": v})
                            conn.update(worksheet="ResultadosMundial", data=pd.DataFrame(m_f))
                            st.success("🏆 Resultados mundiales guardados.")

            with adm_fechas:
                st.subheader("Configurar Horarios")
                with st.form("f_cal_admin"):
                    f_gp = st.selectbox("Gran Premio", GPS, key="f_gp_cal")
                    c_q, c_s, c_c = st.columns(3)
                    dq, tq = c_q.date_input("Fecha Qualy"), c_q.time_input("Hora Qualy")
                    ds, ts = c_s.date_input("Fecha Sprint"), c_s.time_input("Hora Sprint")
                    dc, tc = c_c.date_input("Fecha Carrera"), c_c.time_input("Hora Carrera")
                    if st.form_submit_button("📅 Guardar Calendario"):
                        c_data = {
                            "GP": f_gp, 
                            "LimiteQualy": datetime.combine(dq, tq).strftime('%Y-%m-%d %H:%M:%S'),
                            "LimiteSprint": datetime.combine(ds, ts).strftime('%Y-%m-%d %H:%M:%S'),
                            "LimiteCarrera": datetime.combine(dc, tc).strftime('%Y-%m-%d %H:%M:%S')
                        }
                        df_cal = pd.concat([df_cal[df_cal['GP'] != f_gp], pd.DataFrame([c_data])])
                        conn.update(worksheet="Calendario", data=df_cal)
                        st.success(f"✅ Horarios para {f_gp} actualizados.")
        else:
            st.error("⛔ Acceso restringido.")

    with tab5:
        st.header("🔍 El Muro de la Verdad")
        df_muro = df_p[df_p['GP'] == gp_sel].copy()
        if not df_muro.empty:
            # Creamos el pivote
            df_piv = df_muro.pivot_table(index='Usuario', columns='Variable', values='Valor', aggfunc='last')
            
            # Definimos el orden lógico de las columnas
            orden_columnas = (
                [f"Q{i+1}" for i in range(5)] + 
                ([f"S{i+1}" for i in range(3)] if es_sprint else []) + 
                [f"C{i+1}" for i in range(5)] + 
                ["Alonso", "Sainz", "Safety", "RedFlag"]
            )
            
            # Solo mostramos las columnas que realmente existan en el DF
            cols_a_mostrar = [c for c in orden_columnas if c in df_piv.columns]
            
            st.dataframe(
                df_piv[cols_a_mostrar], 
                use_container_width=True,
                column_config={
                    "Usuario": st.column_config.TextColumn("Piloto")
                }
            )
        else:
            st.info("Todavía no hay apuestas registradas para este Gran Premio.")

    with tab6:
        st.header("⚔️ Duelo Final de Temporada: 1 vs 1")

        # Detectar automáticamente los usuarios que enviaron predicciones del Mundial
        jugadores_mundial = df_temp['Usuario'].unique().tolist() if not df_temp.empty else []

        if df_r_mundial.empty:
            st.info("📢 Aún no se han publicado los resultados finales en 'ResultadosMundial'. Pídele al Admin que los cargue en la pestaña ⚙️ Admin > 🌎 Mundial Final.")
        elif len(jugadores_mundial) < 2:
            st.warning(f"⚠️ Se necesitan al menos 2 participantes con predicciones guardadas en 'Temporada' (actualmente hay {len(jugadores_mundial)}).")
        else:
            # Si hubiera más de 2 en un futuro, permitimos elegir; si son 2, los carga directos
            if len(jugadores_mundial) == 2:
                j1, j2 = jugadores_mundial[0], jugadores_mundial[1]
            else:
                c_sel1, c_sel2 = st.columns(2)
                j1 = c_sel1.selectbox("Jugador 1", jugadores_mundial, index=0)
                j2 = c_sel2.selectbox("Jugador 2", jugadores_mundial, index=1)

            # --- FUNCIÓN AUXILIAR DE ANÁLISIS ---
            def analizar_categoria(prefijo, total_items, es_piloto=True):
                # Mapas: {Nombre: Posición_Real (int)}
                real_df = df_r_mundial[df_r_mundial['Variable'].str.startswith(prefijo)].copy()
                real_df['Pos'] = real_df['Variable'].str[1:].astype(int)
                mapa_real = dict(zip(real_df['Valor'], real_df['Pos']))

                def get_mapa_user(usuario):
                    u_df = df_temp[(df_temp['Usuario'] == usuario) & (df_temp['Variable'].str.startswith(prefijo))].copy()
                    u_df['Pos'] = u_df['Variable'].str[1:].astype(int)
                    return dict(zip(u_df['Valor'], u_df['Pos']))

                mapa_j1 = get_mapa_user(j1)
                mapa_j2 = get_mapa_user(j2)

                filas = []
                # Ordenamos por la clasificación real (1º a 22º / 1º a 11º)
                for entidad, pos_real in sorted(mapa_real.items(), key=lambda x: x[1]):
                    p1 = mapa_j1.get(entidad, None)
                    p2 = mapa_j2.get(entidad, None)

                    # Desviación con signo (+ significa que quedó mejor de lo predicho; - que decepcionó)
                    diff1 = (p1 - pos_real) if p1 is not None else 0
                    diff2 = (p2 - pos_real) if p2 is not None else 0
                    abs1, abs2 = abs(diff1), abs(diff2)

                    if abs1 < abs2:
                        ganador_fila = f"🏅 {j1}"
                    elif abs2 < abs1:
                        ganador_fila = f"🏅 {j2}"
                    else:
                        ganador_fila = "🤝 Empate"

                    emoji = EQUIPOS_DATA[PILOTO_A_EQUIPO[entidad]]['emoji'] if es_piloto and entidad in PILOTO_A_EQUIPO else (
                            EQUIPOS_DATA[entidad]['emoji'] if not es_piloto and entidad in EQUIPOS_DATA else "")

                    filas.append({
                        "PosReal": pos_real,
                        "Entidad": f"{emoji} {entidad}",
                        "NombreLimpio": entidad,
                        "Pred_J1": p1,
                        "Diff_J1": diff1,
                        "Abs_J1": abs1,
                        "Pred_J2": p2,
                        "Diff_J2": diff2,
                        "Abs_J2": abs2,
                        "Duelo": ganador_fila
                    })
                return pd.DataFrame(filas)

            df_comp_pilotos = analizar_categoria("P", 22, es_piloto=True)
            df_comp_equipos = analizar_categoria("E", 11, es_piloto=False)
            df_todo = pd.concat([df_comp_pilotos, df_comp_equipos], ignore_index=True)

            # --- 1. MARCADOR GLOBAL: PUNTOS VS PRECISIÓN ---
            pts_j1 = calcular_puntos_mundial(df_temp[df_temp['Usuario'] == j1], df_r_mundial)
            pts_j2 = calcular_puntos_mundial(df_temp[df_temp['Usuario'] == j2], df_r_mundial)

            err_tot_j1 = int(df_comp_pilotos['Abs_J1'].sum())
            err_tot_j2 = int(df_comp_pilotos['Abs_J2'].sum())
            mae_j1 = df_comp_pilotos['Abs_J1'].mean()
            mae_j2 = df_comp_pilotos['Abs_J2'].mean()

            plenos_j1 = int((df_todo['Abs_J1'] == 0).sum())
            plenos_j2 = int((df_todo['Abs_J2'] == 0).sum())

            duelos_j1 = int((df_todo['Duelo'] == f"🏅 {j1}").sum())
            duelos_j2 = int((df_todo['Duelo'] == f"🏅 {j2}").sum())
            empates = int((df_todo['Duelo'] == "🤝 Empate").sum())

            st.subheader("📊 El Marcador del Duelo")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric(f"Puntos Oficiales ({j1} vs {j2})", f"{int(pts_j1)} vs {int(pts_j2)}",
                      delta=f"Gana {j1 if pts_j1 > pts_j2 else j2}" if pts_j1 != pts_j2 else "Empate")
            m2.metric("Desviación Media (Pilotos)", f"{mae_j1:.2f} vs {mae_j2:.2f} pos",
                      delta=f"Más preciso: {j1 if mae_j1 < mae_j2 else j2}", delta_color="normal")
            m3.metric("Plenos Exactos (0 error)", f"{plenos_j1} vs {plenos_j2}",
                      delta=f"De {len(df_todo)} predicciones")
            m4.metric("Cara a Cara (33 filas)", f"{duelos_j1} - {duelos_j2}",
                      delta=f"{empates} empates")

            st.divider()

            # --- 2. TARJETAS DE SALSEO: VISIONARIO, PATINAZO Y ESCUDERÍA FAVORITA ---
            st.subheader("🎭 Premios del Duelo")

            # Mayor patinazo de cada uno
            peor_j1 = df_comp_pilotos.loc[df_comp_pilotos['Abs_J1'].idxmax()]
            peor_j2 = df_comp_pilotos.loc[df_comp_pilotos['Abs_J2'].idxmax()]

            # Mayor golpe de efecto (donde uno estuvo a <=1 puesto y le sacó más ventaja al otro)
            df_comp_pilotos['Ventaja_J1'] = df_comp_pilotos['Abs_J2'] - df_comp_pilotos['Abs_J1']
            df_comp_pilotos['Ventaja_J2'] = df_comp_pilotos['Abs_J1'] - df_comp_pilotos['Abs_J2']
            vis_j1 = df_comp_pilotos.loc[df_comp_pilotos['Ventaja_J1'].idxmax()]
            vis_j2 = df_comp_pilotos.loc[df_comp_pilotos['Ventaja_J2'].idxmax()]

            c_p1, c_p2, c_p3 = st.columns(3)

            with c_p1:
                st.markdown(f"""
                <div style="background:#15151e; padding:18px; border-radius:8px; border-top:4px solid #22C55E; color:#9CA3AF;">
                    <h4 style="margin:0; color:#4ADE80 !important;">🔮 Golpe Maestro</h4>
                    <p style="font-size:0.92em; margin-top:12px; color:#9CA3AF;">
                        <b style="color:#F3F4F6;">{j1} con {vis_j1['Entidad']}:</b><br>
                        Lo puso <b style="color:#F3F4F6;">{vis_j1['Pred_J1']}º</b> (Real: {vis_j1['PosReal']}º), mientras {j2} lo puso {vis_j1['Pred_J2']}º.
                    </p>
                    <hr style="border-color:#2D2D3A; margin:12px 0;">
                    <p style="font-size:0.92em; margin:0; color:#9CA3AF;">
                        <b style="color:#F3F4F6;">{j2} con {vis_j2['Entidad']}:</b><br>
                        Lo puso <b style="color:#F3F4F6;">{vis_j2['Pred_J2']}º</b> (Real: {vis_j2['PosReal']}º), mientras {j1} lo puso {vis_j2['Pred_J1']}º.
                    </p>
                </div>
                """, unsafe_allow_html=True)

            with c_p2:
                st.markdown(f"""
                <div style="background:#15151e; padding:18px; border-radius:8px; border-top:4px solid #EF4444; color:#9CA3AF;">
                    <h4 style="margin:0; color:#F87171 !important;">🤡 Mayor Patinazo</h4>
                    <p style="font-size:0.92em; margin-top:12px; color:#9CA3AF;">
                        <b style="color:#F3F4F6;">{j1} con {peor_j1['Entidad']}:</b><br>
                        Predijo <b style="color:#F3F4F6;">{peor_j1['Pred_J1']}º</b> y acabó <b style="color:#F3F4F6;">{peor_j1['PosReal']}º</b> (desvío de {peor_j1['Abs_J1']} puestos).
                    </p>
                    <hr style="border-color:#2D2D3A; margin:12px 0;">
                    <p style="font-size:0.92em; margin:0; color:#9CA3AF;">
                        <b style="color:#F3F4F6;">{j2} con {peor_j2['Entidad']}:</b><br>
                        Predijo <b style="color:#F3F4F6;">{peor_j2['Pred_J2']}º</b> y acabó <b style="color:#F3F4F6;">{peor_j2['PosReal']}º</b> (desvío de {peor_j2['Abs_J2']} puestos).
                    </p>
                </div>
                """, unsafe_allow_html=True)

            with c_p3:
                # Comprobar escudería favorita de Usuarios
                df_u_info = leer_datos("Usuarios")
                def texto_fanboy(usuario):
                    row_u = df_u_info[df_u_info['Usuario'] == usuario]
                    if row_u.empty or 'Equipo' not in row_u.columns:
                        return f"<b style='color:#F3F4F6;'>{usuario}:</b> Sin equipo asignado."
                    fav = row_u.iloc[0]['Equipo']
                    fila_eq = df_comp_equipos[df_comp_equipos['NombreLimpio'] == fav]
                    if fila_eq.empty:
                        return f"<b style='color:#F3F4F6;'>{usuario} ({fav}):</b> Datos no disponibles."
                    r_eq = fila_eq.iloc[0]
                    veredicto = "Clavado 🎯" if r_eq['Diff_J1' if usuario == j1 else 'Diff_J2'] == 0 else (
                        "Muy optimista ❤️" if (r_eq['Diff_J1' if usuario == j1 else 'Diff_J2']) < 0 else "Pesimista 🛡️"
                    )
                    pred_u = r_eq['Pred_J1' if usuario == j1 else 'Pred_J2']
                    return f"<b style='color:#F3F4F6;'>{usuario} ({fav}):</b> Predijo <b style='color:#F3F4F6;'>{pred_u}º</b> vs Real <b style='color:#F3F4F6;'>{r_eq['PosReal']}º</b> → <i style='color:#E5E7EB;'>{veredicto}</i>"

                st.markdown(f"""
                <div style="background:#15151e; padding:18px; border-radius:8px; border-top:4px solid #FACC15; color:#9CA3AF;">
                    <h4 style="margin:0; color:#FDE047 !important;">❤️ Test del Fanboy</h4>
                    <p style="font-size:0.92em; margin-top:12px; color:#9CA3AF;">{texto_fanboy(j1)}</p>
                    <hr style="border-color:#2D2D3A; margin:12px 0;">
                    <p style="font-size:0.92em; margin:0; color:#9CA3AF;">{texto_fanboy(j2)}</p>
                </div>
                """, unsafe_allow_html=True)

            # --- 3. GRÁFICO DE DESVIACIÓN POR PILOTO ---
            st.subheader("📉 Gráfico de Desviación (0 = Acierto Exacto)")
            st.caption("Barras hacia arriba (+): el piloto superó la expectativa. Barras hacia abajo (-): el piloto decepcionó respecto a la apuesta.")
            chart_df = df_comp_pilotos.set_index("NombreLimpio")[["Diff_J1", "Diff_J2"]].rename(
                columns={"Diff_J1": f"Desvío {j1}", "Diff_J2": f"Desvío {j2}"}
            )
            st.bar_chart(chart_df, height=320)

            st.divider()

            # --- 4. TABLAS CARA A CARA DETALLADAS ---
            def formatear_tabla_duelo(df_in):
                def fmt_celda(pred, diff):
                    if diff == 0:
                        return f"{pred}º (✅ 0)"
                    elif diff > 0:
                        return f"{pred}º (▲ +{diff})"
                    else:
                        return f"{pred}º (▼ {diff})"

                tabla = pd.DataFrame({
                    "Real": df_in["PosReal"].apply(lambda x: f"{x}º"),
                    "Piloto / Equipo": df_in["Entidad"],
                    f"Apuesta {j1}": [fmt_celda(p, d) for p, d in zip(df_in["Pred_J1"], df_in["Diff_J1"])],
                    f"Apuesta {j2}": [fmt_celda(p, d) for p, d in zip(df_in["Pred_J2"], df_in["Diff_J2"])],
                    "Ganador Fila": df_in["Duelo"]
                })
                return tabla

            sub_p, sub_e = st.tabs(["👤 Parrilla de Pilotos (22)", "🏎️ Mundial de Constructores (11)"])
            with sub_p:
                st.dataframe(formatear_tabla_duelo(df_comp_pilotos), use_container_width=True, hide_index=True)
            with sub_e:
                st.dataframe(formatear_tabla_duelo(df_comp_equipos), use_container_width=True, hide_index=True)
