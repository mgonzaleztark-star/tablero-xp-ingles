# -*- coding: utf-8 -*-
"""Tablero de XP · Inglés II (Tronco Común). App del curso (Streamlit)."""
import html
import json
import uuid
import datetime as dt
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

import storage as db
import diagnostico as dg
import misiones as ms
from logic import (ACCIONES, ICONOS, META_DEFAULT, BONO_EQUIPO, BONO_CAMPEON, bonos_clan,
                   CLASES, CURAR, norm_clase, emoji_clase, puntos_con_clase, puede_curar, nivel, progreso, totales, clanes, logros, calificaciones)

TZ = ZoneInfo("America/Mexico_City")
st.set_page_config(page_title="English II · XP Board", page_icon="🎮", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap');
.block-container {padding-top: 2.6rem; max-width: 1200px;}
.px {font-family: 'Press Start 2P', monospace;}
h1.px, .stMarkdown h1.px {font-family:'Press Start 2P', monospace !important; color:#F2C230; font-size:1.35rem; line-height:1.5; margin:0;}
.sub {color:#2EC4D6; font-family:'Press Start 2P', monospace; font-size:.62rem; letter-spacing:.05em;}
.card {background:#221D5C; border:3px solid #7B4FD6; border-radius:6px; padding:12px 14px; margin-bottom:10px;}
.card.top1 {border-color:#F2C230; box-shadow:0 0 0 3px #14123A, 0 0 0 6px #F2C230;}
.card.top2 {border-color:#2EC4D6;} .card.top3 {border-color:#D4462F;}
.row {display:flex; align-items:center; gap:12px;}
.rank {font-family:'Press Start 2P', monospace; color:#F2C230; font-size:1rem; min-width:44px;}
.name {font-weight:700; font-size:1.05rem; color:#F5F2FC;}
.meta {color:#B9B0E6; font-size:.8rem;}
.xp {margin-left:auto; font-family:'Press Start 2P', monospace; color:#2EC4D6; font-size:.9rem; white-space:nowrap;}
.bar {height:12px; background:#14123A; border:2px solid #4A3F99; margin-top:8px;}
.bar > div {height:100%; background:repeating-linear-gradient(90deg,#F2C230 0 10px,#E0A91C 10px 12px);}
.lvl {display:inline-block; font-family:'Press Start 2P', monospace; font-size:.55rem; padding:4px 6px;
      background:#7B4FD6; color:#fff; margin-left:6px; vertical-align:middle;}
.badge {display:inline-block; background:#14123A; border:2px solid #F2C230; padding:4px 8px; margin:3px; font-size:.85rem;}
.live {color:#5BE37D; font-family:'Press Start 2P', monospace; font-size:.55rem;}
</style>""", unsafe_allow_html=True)


def now():
    return dt.datetime.now(TZ)


def esc(s):
    return html.escape(str(s))


# ---------- datos ----------
def load():
    cfg = {r["clave"]: r["valor"] for _, r in db.read("config").iterrows()}
    alumnos = db.read("alumnos").copy()
    for c in ("id", "nombre", "clan", "clase"):  # hojas viejas sin la columna clase
        if c not in alumnos.columns:
            alumnos[c] = ""
    alumnos["clase"] = alumnos["clase"].fillna("").astype(str)
    return alumnos, db.read("xp"), cfg


def set_cfg(**kw):
    cfg = {r["clave"]: r["valor"] for _, r in db.read("config").iterrows()}
    cfg.update({k: str(v) for k, v in kw.items()})
    db.write("config", pd.DataFrame(list(cfg.items()), columns=["clave", "valor"]))


def parcial_actual(cfg):
    return str(cfg.get("parcial", "1"))


def meta(cfg):
    try:
        return float(cfg.get("meta", META_DEFAULT))
    except ValueError:
        return float(META_DEFAULT)


def dar_xp(ids, motivo, puntos, parcial, con_clase=True):
    """Registra XP. Si con_clase, aplica la habilidad de la clase de cada alumno."""
    fecha = now().strftime("%Y-%m-%d %H:%M")
    alumnos, xp, _ = load()
    clase = alumnos.set_index("id")["clase"] if not alumnos.empty else {}
    for a in ids:
        pts, mot = puntos, motivo
        if con_clase:
            mine = xp[(xp["alumno"] == a) & (xp["parcial"] == str(parcial))]
            pts, mot = puntos_con_clase(motivo, puntos, clase.get(a, ""), mine)
        db.append("xp", {"id": uuid.uuid4().hex[:10], "fecha": fecha, "alumno": a,
                         "puntos": pts, "motivo": mot, "parcial": parcial})


# ---------- piezas visuales ----------
def card_jugador(i, r):
    nom, num, _, sig = nivel(r["xp"])
    cls = {0: "top1", 1: "top2", 2: "top3"}.get(i, "")
    falta = f"{sig - r['xp']} XP para el siguiente nivel" if sig else "Nivel máximo"
    return f"""<div class="card {cls}"><div class="row"><span class="rank">#{i+1}</span>
      <div><span class="name">{emoji_clase(r.get('clase', ''))} {esc(r['nombre'])}</span><span class="lvl">LV{num} {nom.upper()}</span>
      <div class="meta">{esc(r['clan'])}{(' · ' + esc(norm_clase(r.get('clase', '')))) if norm_clase(r.get('clase', '')) else ''} · {falta}</div></div>
      <span class="xp">{int(r['xp'])} XP</span></div>
      <div class="bar"><div style="width:{progreso(r['xp'])*100:.0f}%"></div></div></div>"""


def card_clan(i, r, maxxp):
    cls = {0: "top1", 1: "top2", 2: "top3"}.get(i, "")
    w = (r["xp"] / maxxp * 100) if maxxp > 0 else 0
    return f"""<div class="card {cls}"><div class="row"><span class="rank">#{i+1}</span>
      <div><span class="name">{esc(r['clan'])}</span>
      <div class="meta">{int(r['integrantes'])} jugadores · promedio {int(r['promedio'])} XP</div></div>
      <span class="xp">{int(r['xp'])} XP</span></div>
      <div class="bar"><div style="width:{w:.0f}%"></div></div></div>"""


def header():
    st.markdown('<h1 class="px">ENGLISH II · XP BOARD</h1>'
                '<div class="sub">TRONCO COMÚN · PRESS START · LEVEL UP YOUR ENGLISH</div>', unsafe_allow_html=True)


# ---------- vista pública ----------
@st.fragment(run_every=20)
def tablero_publico():
    alumnos, xp, cfg = load()
    if alumnos.empty:
        st.info("El tablero todavía no tiene jugadores. ¡Pronto empieza el juego!")
        return
    p = parcial_actual(cfg)
    vista = st.radio("Ver", [f"Parcial {p}", "Todo el curso"], horizontal=True, label_visibility="collapsed")
    par = p if vista.startswith("Parcial") else None
    tot = totales(alumnos, xp, par)
    st.markdown(f'<span class="live">● LIVE · actualizado {now():%H:%M:%S}</span>', unsafe_allow_html=True)
    c1, c2 = st.columns([1, 1.25])
    with c1:
        st.markdown("#### 🛡️ Clanes")
        cl = clanes(tot)
        mx = cl["xp"].max() if not cl.empty else 0
        st.markdown("".join(card_clan(i, r, mx) for i, r in cl.iterrows()), unsafe_allow_html=True)
    with c2:
        st.markdown("#### 🎮 Jugadores")
        n = st.select_slider("Mostrar", options=[10, 20, 50], value=10, label_visibility="collapsed")
        st.markdown("".join(card_jugador(i, r) for i, r in tot.head(n).iterrows()), unsafe_allow_html=True)


def mi_perfil():
    alumnos, xp, cfg = load()
    if alumnos.empty:
        return
    nombres = alumnos.sort_values("nombre")
    sel = st.selectbox("Busca tu nombre", ["—"] + nombres["nombre"].tolist())
    if sel == "—":
        return
    r = alumnos[alumnos["nombre"] == sel].iloc[0]
    tot = totales(alumnos, xp)
    me = tot[tot["id"] == r["id"]].iloc[0]
    pos = int(tot.index[tot["id"] == r["id"]][0]) + 1
    nom, num, _, sig = nivel(me["xp"])
    st.markdown(card_jugador(pos - 1, me), unsafe_allow_html=True)
    p = parcial_actual(cfg)
    xp_p = int(xp[(xp["alumno"] == r["id"]) & (xp["parcial"] == p)]["puntos"].sum())
    a, b, c = st.columns(3)
    a.metric("Lugar en el grupo", f"#{pos} de {len(tot)}")
    b.metric(f"XP del parcial {p}", xp_p)
    c.metric("Meta del parcial", f"{int(meta(cfg))} XP", f"{min(xp_p / meta(cfg), 1):.0%}")
    lg = logros(r["id"], alumnos, xp)
    st.markdown("**Logros**")
    st.markdown("".join(f'<span class="badge" title="{esc(d)}">{e} {esc(n)}</span>' for e, n, d in lg)
                if lg else "_Todavía ninguno. ¡Participa para desbloquear el primero!_", unsafe_allow_html=True)
    h = xp[xp["alumno"] == r["id"]].sort_values("fecha", ascending=False)
    if not h.empty:
        st.markdown("**Historial**")
        st.dataframe(h.assign(accion=h["motivo"].map(lambda m: f"{next((v for k, v in ICONOS.items() if str(m).startswith(k)), '⭐')} {m}"))[
            ["fecha", "accion", "puntos", "parcial"]], hide_index=True, width="stretch")


def reglas():
    st.markdown("#### Cómo se gana XP")
    st.dataframe(pd.DataFrame([(f"{ICONOS[a]} {a}", f"{p:+d}") for a, p in ACCIONES], columns=["Acción", "XP"]),
                 hide_index=True, width="stretch")
    st.markdown("""
**Clases (cada jugador elige una en el Level 1):**

""")
    st.dataframe(pd.DataFrame([(f"{e} {n}", h, d) for e, n, h, d in CLASES.values()], columns=["Class", "Ability", "Effect"]),
                 hide_index=True, width="stretch")
    st.markdown("""
**Niveles:** Rookie (0) · Explorer (100) · Warrior (250) · Hero (450) · Legend (700)

**Regla de oro:** el XP premia *intentar* en inglés, no hacerlo perfecto. Solo se pierden puntos por no participar en el Boss battle o por hablar en español durante él.

**Tu clan también cuenta:** al cerrar cada parcial, si todos los de tu clan llegan a 60 XP, cada uno gana +10 (🤝 Bono de equipo). El clan con más XP del parcial gana otros +10 cada uno (🛡️ Clan campeón). ¡Ayuda a tus compañeros a participar!

**Tu calificación:** el XP de cada parcial vale el 20% de participación. Con la meta del parcial tienes el 20% completo.
""")


def view_publica():
    header()
    t1, t2, t3, t4, t5 = st.tabs(["🏆 Ranking", "👤 Mi perfil", "🎧 Missions", "📜 Reglas", "🧪 Quest 0"])
    with t1:
        tablero_publico()
    with t2:
        mi_perfil()
    with t3:
        quest_misiones()
    with t4:
        reglas()
    with t5:
        quest_diagnostico()


# ---------- Quest 0 · diagnóstico ----------
def quest_diagnostico():
    st.markdown("#### 🧪 Quest 0 · Diagnostic")
    if st.session_state.get("diag_hecho"):
        p, nv, msg, sec = st.session_state["diag_hecho"]
        st.markdown(f"""<div class="card top1"><div class="row"><span class="rank">{p}/15</span>
          <div><span class="name">LEVEL: {nv.upper()}</span><div class="meta">{esc(msg)}</div></div></div></div>""",
                    unsafe_allow_html=True)
        st.caption(" · ".join(f"{dg.SECCIONES[k]}: {v}/5" for k, v in sec.items()))
        st.success("¡Listo! Tus respuestas ya le llegaron a Mike. No cuenta para calificación.")
        return
    st.caption("15 quick questions · no grade · it only helps us know your level. Sin diccionario ni traductor 😉")
    with st.form("diag"):
        nombre = st.text_input("Your name (nombre y apellido)")
        carrera = st.text_input("Your major (carrera)")
        auto = st.select_slider("How do you feel about your English?", options=["1 😰", "2 😕", "3 🙂", "4 😃", "5 😎"], value="3 🙂")
        resp = []
        for i, (sec, q, opts, _) in enumerate(dg.PREGUNTAS):
            resp.append(st.radio(f"**{i + 1}.** {q}", range(len(opts)), format_func=lambda j, o=opts: o[j],
                                 index=None, key=f"dq{i}"))
        enviar = st.form_submit_button("SUBMIT", type="primary", width="stretch")
    if enviar:
        faltan = [str(i + 1) for i, r in enumerate(resp) if r is None]
        if not nombre.strip():
            st.error("Escribe tu nombre.")
            return
        if faltan:
            st.error("Te faltan las preguntas " + ", ".join(faltan) + ".")
            return
        p, sec, texto = dg.calificar(resp)
        nv, msg = dg.nivel_diag(p)
        db.append("diagnostico", {"id": uuid.uuid4().hex[:8], "fecha": now().strftime("%Y-%m-%d %H:%M"),
                                  "nombre": nombre.strip(), "carrera": carrera.strip(), "autoevaluacion": auto[0],
                                  "respuestas": texto, "puntaje": p, "nivel": nv})
        st.session_state["diag_hecho"] = (p, nv, msg, sec)
        st.rerun()


def qr_png(url):
    import io
    import segno
    buf = io.BytesIO()
    segno.make(url, error="m").save(buf, kind="png", scale=14, border=2, dark="#14123A", light="#FFFFFF")
    return buf.getvalue()


def panel_diagnostico():
    base = str(getattr(st.context, "url", "") or "").split("?")[0].rstrip("/")
    st.markdown("##### 📱 Código QR para la diapositiva 4")
    url = st.text_input("Liga del diagnóstico", value=f"{base}/?quest=diagnostic" if base else "",
                        help="Es la liga de tu tablero con ?quest=diagnostic al final.")
    if url:
        png = qr_png(url)
        c1, c2 = st.columns([1, 2])
        c1.image(png, width=220)
        c2.download_button("Descargar QR (PNG)", png, file_name="qr_diagnostico.png", mime="image/png")
        c2.caption("Pégalo en el recuadro QR CODE de la diapositiva 4 del Level 1. "
                   "Los alumnos lo escanean y les abre directo el diagnóstico.")
    st.divider()
    d = db.read("diagnostico")
    if d.empty:
        st.info("Todavía nadie ha contestado el diagnóstico.")
        return
    d = d.copy()
    d["puntaje"] = d["puntaje"].round().astype(int)
    for k, nombre_s in dg.SECCIONES.items():
        d[nombre_s] = d["respuestas"].map(lambda t, k=k: dg.desglose(t)[k])
    a, b, c = st.columns(3)
    a.metric("Respuestas", len(d))
    b.metric("Promedio del grupo", f"{d['puntaje'].mean():.1f} / 15")
    c.metric("Autoevaluación promedio", f"{pd.to_numeric(d['autoevaluacion'], errors='coerce').mean():.1f} / 5")
    cont = d["nivel"].value_counts()
    st.markdown(" · ".join(f"**{n}**: {int(cont.get(n, 0))}" for n in ["Rookie", "Explorer", "Warrior"]))
    cols = ["nombre", "carrera", "puntaje", "nivel", *dg.SECCIONES.values(), "autoevaluacion", "fecha"]
    st.dataframe(d.sort_values("puntaje", ascending=False)[cols], hide_index=True, width="stretch")
    st.download_button("Descargar CSV", d[cols].to_csv(index=False).encode("utf-8-sig"),
                       file_name="diagnostico_ingles_ii.csv", mime="text/csv")
    st.markdown("##### Preguntas más difíciles para el grupo")
    pq = pd.DataFrame(dg.aciertos_por_pregunta(d["respuestas"].tolist()),
                      columns=["#", "Sección", "Pregunta", "Respuesta correcta", "% aciertos"])
    pq["Sección"] = pq["Sección"].map(dg.SECCIONES)
    st.dataframe(pq.sort_values("% aciertos"), hide_index=True, width="stretch")


# ---------- Listening missions ----------
def base_url():
    return str(getattr(st.context, "url", "") or "").split("?")[0].rstrip("/")


def quest_misiones():
    st.markdown("#### 🎧 Listening Missions")
    alumnos = db.read("alumnos")
    mis = db.read("misiones")
    abiertas = mis[mis["abierta"] == "1"].sort_values("numero")
    if abiertas.empty:
        st.info("No open missions right now. Check again after class!")
        return
    if alumnos.empty:
        st.info("Todavía no hay alumnos registrados.")
        return
    nums = [int(n) for n in abiertas["numero"]]
    try:
        pedida = int(st.query_params.get("m", nums[0]))
    except ValueError:
        pedida = nums[0]
    c1, c2 = st.columns(2)
    num = c1.selectbox("Mission", nums, index=nums.index(pedida) if pedida in nums else 0,
                       format_func=lambda n: f"Mission {n} · {abiertas[abiertas['numero'] == n].iloc[0]['titulo']}")
    nombres = alumnos.sort_values("nombre")
    aid = c2.selectbox("Your name", ["—"] + nombres["id"].tolist(),
                       format_func=lambda i: "—" if i == "—" else alumnos.set_index("id").at[i, "nombre"])
    m = abiertas[abiertas["numero"] == num].iloc[0]
    qs = ms.preguntas(m)
    st.markdown(f"**Mission {num}: {esc(m['titulo'])}**  \n{esc(m['instrucciones'])}")
    if m["url"]:
        if ms.es_youtube(m["url"]):
            st.video(m["url"])
        else:
            st.markdown(f"[▶ Open the audio / video]({m['url']})")
    if aid == "—":
        st.caption("Choose your name to answer.")
        return
    ent = db.read("entregas")
    prev = ent[(ent["mision"] == m["id"]) & (ent["alumno"] == aid)]
    if not prev.empty:
        e = prev.iloc[-1]
        st.success("✅ Mission complete! Your answers were sent.")
        if e["revisada"] == "1":
            st.markdown(f"**Score: {int(e['puntaje'])} / {len(qs)}**")
        else:
            st.markdown(f"Multiple choice: **{int(e['auto'])}** correct · open answers: *pending review*")
        return
    with st.form(f"mis-{m['id']}"):
        resp = []
        for i, q in enumerate(qs):
            if q["tipo"] == "mc":
                resp.append(st.radio(f"**{i + 1}.** {q['q']}", range(len(q["opts"])), index=None,
                                     format_func=lambda j, o=q["opts"]: o[j], key=f"mq{m['id']}{i}"))
            else:
                resp.append(st.text_area(f"**{i + 1}.** {q['q']}", key=f"mq{m['id']}{i}", height=80))
        enviar = st.form_submit_button("SEND MISSION", type="primary", width="stretch")
    if enviar:
        faltan = [str(i + 1) for i, r in enumerate(resp) if r is None or (isinstance(r, str) and not r.strip())]
        if faltan:
            st.error("Te faltan las preguntas " + ", ".join(faltan) + ".")
            return
        auto = ms.auto_score(qs, resp)
        db.append("entregas", {"id": uuid.uuid4().hex[:8], "fecha": now().strftime("%Y-%m-%d %H:%M"), "mision": m["id"],
                               "alumno": aid, "respuestas": json.dumps([r.strip() if isinstance(r, str) else r for r in resp], ensure_ascii=False),
                               "auto": auto, "abiertas_ok": 0, "puntaje": auto,
                               "revisada": "0" if ms.n_abiertas(qs) else "1"})
        st.rerun()


def panel_misiones(alumnos):
    mis = db.read("misiones")
    ent = db.read("entregas")
    if mis.empty:
        st.info("Todavía no hay misiones. Carga las 8 de la guía (quedan cerradas; las abres cuando les pongas el video).")
        if st.button("Cargar las 8 misiones de la guía", type="primary"):
            rows = []
            for n, t, p, ins in ms.SUGERIDAS:
                qs = ms.parse(ms.PLANTILLA_M1)[0] if n == 1 else []
                rows.append({"id": uuid.uuid4().hex[:8], "numero": n, "titulo": t, "parcial": p, "url": "",
                             "instrucciones": ins, "preguntas": json.dumps(qs, ensure_ascii=False), "abierta": "0"})
            db.write("misiones", pd.DataFrame(rows))
            st.rerun()
    else:
        cnt = ent.groupby("mision").size()
        vis = mis.sort_values("numero").assign(
            estado=lambda d: d["abierta"].map({"1": "🟢 abierta"}).fillna("🔒 cerrada"),
            preguntas_n=lambda d: d.apply(lambda r: len(ms.preguntas(r)), axis=1),
            video=lambda d: d["url"].map(lambda u: "✅" if u else "falta"),
            entregas_n=lambda d: d["id"].map(cnt).fillna(0).astype(int))
        st.dataframe(vis[["numero", "titulo", "parcial", "estado", "video", "preguntas_n", "entregas_n"]].rename(
            columns={"preguntas_n": "preguntas", "entregas_n": "entregas"}), hide_index=True, width="stretch")

    st.markdown("##### ✏️ Crear o editar una misión")
    opciones = ["nueva"] + mis.sort_values("numero")["id"].tolist()
    mid = st.selectbox("Misión", opciones, format_func=lambda i: "➕ Nueva misión" if i == "nueva" else
                       f"Mission {int(mis.set_index('id').at[i, 'numero'])} · {mis.set_index('id').at[i, 'titulo']}")
    cur = ({"numero": int(mis["numero"].max()) + 1 if not mis.empty else 1, "titulo": "", "parcial": "1", "url": "",
            "instrucciones": "", "preguntas": "[]", "abierta": "0"} if mid == "nueva" else mis.set_index("id").loc[mid].to_dict())
    k = f"ed-{mid}"
    c1, c2, c3 = st.columns([1, 3, 1])
    numero = c1.number_input("Número", 1, 30, int(cur["numero"]), key=k + "n")
    titulo = c2.text_input("Título", cur["titulo"], key=k + "t")
    parcial = c3.selectbox("Parcial", ["1", "2", "3"], index=["1", "2", "3"].index(str(cur["parcial"]) if str(cur["parcial"]) in "123" else "1"), key=k + "p")
    url = st.text_input("Liga del video (YouTube) o del audio", cur["url"], key=k + "u",
                        help="Si es de YouTube se ve dentro del tablero. Otra liga (Drive, etc.) aparece como botón.")
    ins = st.text_input("Instrucciones para el alumno (en inglés)", cur["instrucciones"], key=k + "i")
    txt = st.text_area("Preguntas", ms.to_text(ms.preguntas(cur)), height=220, key=k + "q",
                       help="? pregunta abierta · * pregunta de opción múltiple · + opción correcta · - opción incorrecta")
    st.caption("Formato: `? pregunta abierta` (la revisas tú) · `* pregunta de opción` seguida de `+ correcta` y `- incorrectas` (se califica sola).")
    abierta = st.checkbox("Abierta (los alumnos la pueden contestar)", cur["abierta"] == "1", key=k + "a")
    qs, errs = ms.parse(txt)
    for e in errs:
        st.error(e)
    b1, b2 = st.columns(2)
    if b1.button("Guardar misión", type="primary", disabled=bool(errs) or not titulo.strip() or not qs):
        row = {"id": uuid.uuid4().hex[:8] if mid == "nueva" else mid, "numero": numero, "titulo": titulo.strip(),
               "parcial": parcial, "url": url.strip(), "instrucciones": ins.strip(),
               "preguntas": json.dumps(qs, ensure_ascii=False), "abierta": "1" if abierta else "0"}
        otras = mis[mis["id"] != row["id"]]
        db.write("misiones", pd.concat([otras, pd.DataFrame([row])], ignore_index=True).sort_values("numero"))
        st.success("Misión guardada.")
        st.rerun()
    if mid != "nueva" and b2.button("Borrar misión"):
        db.write("misiones", mis[mis["id"] != mid])
        db.write("entregas", ent[ent["mision"] != mid])
        st.rerun()
    if mid != "nueva":
        base = base_url()
        link = st.text_input("Liga directa para los alumnos", f"{base}/?quest=mission&m={int(cur['numero'])}" if base else "", key=k + "l")
        if link:
            png = qr_png(link)
            q1, q2 = st.columns([1, 3])
            q1.image(png, width=160)
            q2.download_button("Descargar QR (PNG)", png, file_name=f"qr_mission_{int(cur['numero'])}.png", mime="image/png", key=k + "qr")
            q2.caption("Ponlo en la diapositiva Next Level o mándalo al grupo. También pueden entrar por la pestaña 🎧 Missions del tablero.")

        st.markdown("##### ✅ Revisar entregas")
        em = ent[ent["mision"] == mid]
        qcur = ms.preguntas(cur)
        na = ms.n_abiertas(qcur)
        if em.empty:
            st.info("Nadie ha entregado esta misión.")
        else:
            nom = alumnos.set_index("id")["nombre"].to_dict()
            tab = ms.resumen_entregas(em, qcur, nom)
            st.caption(f"Opción múltiple se califica sola (auto). En 'abiertas_ok' pon cuántas de las {na} preguntas abiertas están bien "
                       "y marca 'revisada'. Puntaje = auto + abiertas_ok, sobre " + str(len(qcur)) + ".")
            ed = st.data_editor(tab, hide_index=True, width="stretch", key=k + "rev",
                                disabled=[c for c in tab.columns if c not in ("abiertas_ok", "revisada")],
                                column_config={"id": None,
                                               "abiertas_ok": st.column_config.NumberColumn("abiertas_ok", min_value=0, max_value=na, step=1),
                                               "revisada": st.column_config.CheckboxColumn("revisada")})
            c1, c2 = st.columns(2)
            if c1.button("Guardar revisión", type="primary"):
                upd = ed.set_index("id")
                e2 = ent.copy()
                sel = e2["id"].isin(upd.index)
                e2.loc[sel, "abiertas_ok"] = e2.loc[sel, "id"].map(upd["abiertas_ok"]).astype(float).clip(0, na)
                e2.loc[sel, "revisada"] = e2.loc[sel, "id"].map(upd["revisada"]).map(lambda v: "1" if v else "0")
                e2.loc[sel, "puntaje"] = e2.loc[sel, "auto"].astype(float) + e2.loc[sel, "abiertas_ok"].astype(float)
                db.write("entregas", e2)
                st.success("Revisión guardada.")
                st.rerun()
            if na and c2.button("Marcar todas las abiertas como bien"):
                e2 = ent.copy()
                sel = e2["mision"] == mid
                e2.loc[sel, "abiertas_ok"] = na
                e2.loc[sel, "revisada"] = "1"
                e2.loc[sel, "puntaje"] = e2.loc[sel, "auto"].astype(float) + na
                db.write("entregas", e2)
                st.rerun()

    st.markdown("##### 📝 Calificación de listening (15%)")
    if mis.empty or alumnos.empty:
        return
    p = st.selectbox("Parcial ", ["1", "2", "3"], key="mis-parcial")
    cal, cols = ms.calificaciones(alumnos, mis, ent, p)
    if not cols:
        st.info("Todavía no has dejado misiones en este parcial (cuentan las abiertas o las que ya tienen entregas).")
        return
    st.caption("Cada misión sobre 10 (sin entrega = 0). Listening (15) = promedio de las misiones ya dejadas del parcial × 1.5. "
               "Las cerradas que nadie entregó no cuentan.")
    out = cal[["nombre", "clan", *cols, "listening_15"]]
    st.dataframe(out, hide_index=True, width="stretch")
    st.download_button("Descargar CSV", out.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"listening_parcial_{p}.csv", mime="text/csv")


# ---------- vista del docente ----------
def panel_clase(alumnos, xp, cfg):
    p = parcial_actual(cfg)
    if alumnos.empty:
        st.warning("Primero carga a los alumnos en la pestaña Alumnos.")
        return
    tot = totales(alumnos, xp, p).set_index("id")
    clanes_l = sorted(alumnos["clan"].unique())
    clan = st.radio("Clan", ["Todos"] + clanes_l, horizontal=True)
    grupo = alumnos if clan == "Todos" else alumnos[alumnos["clan"] == clan]
    grupo = grupo.sort_values(["clan", "nombre"])

    st.markdown("##### ⚡ A varios a la vez")
    c1, c2, c3 = st.columns([3, 1.4, 1])
    sel = c1.multiselect("Alumnos", grupo["id"].tolist(), format_func=lambda i: alumnos.set_index("id").at[i, "nombre"],
                         placeholder="Elige alumnos (o deja vacío y usa 'todo el clan')")
    acc = c2.selectbox("Acción", [a for a, _ in ACCIONES], format_func=lambda a: f"{ICONOS[a]} {a}")
    pts = dict(ACCIONES)[acc]
    with c3:
        st.write("")
        if st.button(f"Dar {pts:+d}", type="primary", width="stretch", disabled=not sel):
            dar_xp(sel, acc, pts, p)  # aplica habilidades de clase
            st.toast(f"{acc}: {pts:+d} XP a {len(sel)} alumno(s)")
            st.rerun()
    if clan != "Todos" and st.button(f"🏆 Todo el clan {clan} ganó el reto (+10 c/u)"):
        dar_xp(grupo["id"].tolist(), "Ganó reto", 10, p, con_clase=False)
        st.toast(f"+10 XP a cada integrante de {clan}")
        st.rerun()

    st.markdown(f"##### 🎮 Uno por uno · parcial {p}")
    rapidas = [a for a in ACCIONES if a[0] in ("Participación", "Boss battle", "Exit ticket", "Replay", "Penalización")]
    for _, r in grupo.iterrows():
        st.markdown(f"{emoji_clase(r.get('clase', ''))} **{esc(r['nombre'])}** <span class='meta'>· {esc(r['clan'])} · {int(tot.at[r['id'], 'xp'])} XP</span>",
                    unsafe_allow_html=True)
        with st.container(horizontal=True, gap="small"):
            for a, pt in rapidas:
                if st.button(f"{ICONOS[a]} {pt:+d}", key=f"{r['id']}-{a}", help=a):
                    dar_xp([r["id"]], a, pt, p)
                    st.toast(f"{r['nombre']}: {a} {pt:+d}")
                    st.rerun()

    healers = grupo[grupo["clase"].map(norm_clase) == "Healer"]
    if not healers.empty:
        st.markdown("##### 💚 Heal (una vez por parcial)")
        nomb = alumnos.set_index("id")["nombre"]
        h1, h2, h3 = st.columns([2, 2, 1])
        hid = h1.selectbox("Healer", healers["id"].tolist(), format_func=lambda i: nomb[i])
        clan_h = alumnos.set_index("id").at[hid, "clan"]
        mates = alumnos[(alumnos["clan"] == clan_h) & (alumnos["id"] != hid)]["id"].tolist()
        tid = h2.selectbox("Compañero a curar", mates, format_func=lambda i: nomb[i]) if mates else None
        ok = puede_curar(nomb[hid], xp, p)
        with h3:
            st.write("")
            if st.button(f"+{CURAR[1]} XP", disabled=not (ok and tid), width="stretch"):
                dar_xp([tid], f"{CURAR[0]} (de {nomb[hid]})", CURAR[1], p, con_clase=False)
                st.toast(f"{nomb[hid]} curó a {nomb[tid]}: +{CURAR[1]} XP")
                st.rerun()
        if not ok:
            st.caption(f"{nomb[hid]} ya usó su Heal en este parcial.")

    st.divider()
    if not xp.empty:
        ult = xp.sort_values("fecha").tail(8).iloc[::-1]
        nom = alumnos.set_index("id")["nombre"]
        st.markdown("##### Últimos movimientos")
        st.dataframe(ult.assign(alumno=ult["alumno"].map(nom))[["fecha", "alumno", "motivo", "puntos"]],
                     hide_index=True, width="stretch")
        if st.button("↩️ Deshacer el último movimiento"):
            last_id = xp.iloc[-1]["id"]
            db.write("xp", xp[xp["id"] != last_id])
            st.toast("Movimiento borrado")
            st.rerun()


def panel_alumnos(alumnos):
    st.markdown("Pega la lista (una línea por alumno, **Nombre, Clan, Clase**) o edita la tabla. El ID se genera solo. "
                "Clases: Ranger, Mage, Bard, Knight, Healer (también acepta arquero, mago, bardo, caballero, sanador).")
    txt = st.text_area("Agregar alumnos", placeholder="Ana López, Dragons, Mage\nLuis Pérez, Dragons, Ranger\n...", height=140)
    if st.button("Agregar a la lista", disabled=not txt.strip()):
        nuevos = []
        for line in txt.strip().splitlines():
            parts = [x.strip() for x in line.split(",")]
            if parts and parts[0]:
                nuevos.append({"id": uuid.uuid4().hex[:8], "nombre": parts[0], "clan": parts[1] if len(parts) > 1 else "Sin clan",
                               "clase": norm_clase(parts[2]) if len(parts) > 2 else ""})
        db.write("alumnos", pd.concat([alumnos, pd.DataFrame(nuevos)], ignore_index=True))
        st.success(f"{len(nuevos)} alumnos agregados.")
        st.rerun()
    st.markdown("##### Lista actual (puedes cambiar nombre o clan)")
    ed = st.data_editor(alumnos, hide_index=True, width="stretch", disabled=["id"],
                        num_rows="dynamic", key="ed_alumnos",
                        column_config={"clase": st.column_config.SelectboxColumn("clase", options=[""] + list(CLASES))})
    if st.button("Guardar cambios de la lista"):
        ed = ed.copy()
        ed["clase"] = ed["clase"].map(norm_clase)
        ed["id"] = ed["id"].fillna("").map(lambda v: v if str(v).strip() else uuid.uuid4().hex[:8])
        db.write("alumnos", ed[ed["nombre"].astype(str).str.strip() != ""])
        st.success("Lista guardada.")
        st.rerun()


def panel_calif(alumnos, xp, cfg):
    p = st.selectbox("Parcial", ["1", "2", "3"], index=["1", "2", "3"].index(parcial_actual(cfg)))
    c = calificaciones(alumnos, xp, p, meta(cfg))
    st.caption(f"Participación (20%) = XP del parcial ÷ {int(meta(cfg))}, con tope en 20.")
    st.dataframe(c[["nombre", "clan", "xp", "participacion_20"]], hide_index=True, width="stretch")
    st.download_button("Descargar CSV", c[["nombre", "clan", "xp", "participacion_20"]].to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"participacion_parcial_{p}.csv", mime="text/csv")


def panel_cierre(alumnos, xp, cfg):
    p = parcial_actual(cfg)
    st.markdown(f"##### 🏁 Cerrar el parcial {p}")
    st.caption(f"Bono de equipo: +{BONO_EQUIPO[1]} XP a cada integrante si TODOS en su clan llegan a {BONO_EQUIPO[2]} XP en el parcial. "
               f"Clan campeón: +{BONO_CAMPEON[1]} XP a cada integrante del clan con más XP. Se calculan sin contar bonos y no se repiten.")
    b = bonos_clan(alumnos, xp, p)
    if not b:
        st.info("No hay bonos pendientes para este parcial.")
    else:
        nom = alumnos.set_index("id")["nombre"]
        st.dataframe(pd.DataFrame([(c, nom.get(a, a), m, pt) for a, m, pt, c in b], columns=["clan", "alumno", "bono", "XP"]),
                     hide_index=True, width="stretch")
    sig = st.checkbox("Después, pasar al siguiente parcial", value=p != "3")
    if st.button("Dar bonos y cerrar parcial", type="primary"):
        fecha = now().strftime("%Y-%m-%d %H:%M")
        for a, m, pt, _ in b:
            db.append("xp", {"id": uuid.uuid4().hex[:10], "fecha": fecha, "alumno": a, "puntos": pt, "motivo": m, "parcial": p})
        if sig and p in ("1", "2"):
            set_cfg(parcial=str(int(p) + 1))
        st.success(f"{len(b)} bonos entregados.")
        st.rerun()


def panel_ajustes(cfg):
    p = st.selectbox("Parcial en curso (el XP nuevo se guarda en este)", ["1", "2", "3"],
                     index=["1", "2", "3"].index(parcial_actual(cfg)))
    m = st.number_input("Meta de XP por parcial (para el 20% completo)", 50, 500, int(meta(cfg)), step=10)
    if st.button("Guardar ajustes", type="primary"):
        set_cfg(parcial=p, meta=m)
        st.success("Guardado.")
        st.rerun()
    st.caption(f"Almacenamiento: {db.get_store().kind}")


def view_admin():
    alumnos, xp, cfg = load()
    header()
    st.caption(f"Modo docente · parcial {parcial_actual(cfg)}")
    t1, t2, t3, t4, t5, t6, t7 = st.tabs(["🎮 Clase", "🏆 Ranking", "👥 Alumnos", "📝 Calificaciones", "⚙️ Cierre y ajustes",
                                          "🎧 Missions", "🧪 Diagnóstico"])
    with t1:
        panel_clase(alumnos, xp, cfg)
    with t2:
        tablero_publico()
    with t3:
        panel_alumnos(alumnos)
    with t4:
        panel_calif(alumnos, xp, cfg)
    with t5:
        panel_cierre(alumnos, xp, cfg)
        st.divider()
        panel_ajustes(cfg)
    with t6:
        panel_misiones(alumnos)
    with t7:
        panel_diagnostico()
    if st.sidebar.button("Salir del modo docente"):
        st.session_state.pop("admin", None)
        st.rerun()


def main():
    if st.query_params.get("quest") == "diagnostic" and not st.session_state.get("admin"):
        header()
        quest_diagnostico()
        return
    if st.query_params.get("quest") == "mission" and not st.session_state.get("admin"):
        header()
        quest_misiones()
        return
    if st.session_state.get("admin"):
        view_admin()
        return
    view_publica()
    with st.sidebar:
        st.markdown("**Docente**")
        pw = st.text_input("Contraseña", type="password")
        if st.button("Entrar"):
            real = db.secret("admin_password")
            if real and pw == real:
                st.session_state["admin"] = True
                st.rerun()
            st.error("Contraseña incorrecta." if real else "Falta configurar admin_password en los secrets.")


main()
