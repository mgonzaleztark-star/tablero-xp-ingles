# -*- coding: utf-8 -*-
"""Reglas del juego de Inglés II: XP, niveles, logros y conversión a calificación."""
import pandas as pd

# Acciones de la tabla de XP de la guía docente (nombre, puntos)
ACCIONES = [
    ("Participación", 10),
    ("Boss battle", 20),
    ("Ganó reto", 10),
    ("Exit ticket", 5),
    ("Replay", 15),
    ("Penalización", -10),
]
BONO_EQUIPO = ("Bono de equipo", 10, 60)   # (motivo, XP, mínimo de cada integrante)
BONO_CAMPEON = ("Clan campeón", 10)
ICONOS = {"Curación": "💚", "Bono de equipo": "🤝", "Clan campeón": "🛡️", "Participación": "💬", "Boss battle": "⚔️", "Ganó reto": "🏆", "Exit ticket": "🎟️",
          "Replay": "🎤", "Penalización": "💔"}

# Clases de personaje: (emoji, nombre en inglés, habilidad, descripción)
CLASES = {
    "Ranger": ("🏹", "Ranger", "Sharp Shot", "Replay = +20 XP (instead of +15)"),
    "Mage": ("🧙", "Mage", "Wisdom", "Exit ticket = +8 XP (instead of +5)"),
    "Bard": ("🎵", "Bard", "Inspiration", "Each participation = +12 XP (instead of +10)"),
    "Knight": ("⚔️", "Knight", "Shield", "The first penalty of each term doesn't count"),
    "Healer": ("💚", "Healer", "Heal", "Once per term: give +10 XP to a clanmate"),
}
ALIAS_CLASE = {"arquero": "Ranger", "archer": "Ranger", "mago": "Mage", "wizard": "Mage", "bardo": "Bard",
               "caballero": "Knight", "guerrero": "Knight", "sanador": "Healer", "curandero": "Healer"}
BONO_CLASE = {("Ranger", "Replay"): 20, ("Mage", "Exit ticket"): 8, ("Bard", "Participación"): 12}
CURAR = ("Curación", 10)


def norm_clase(x):
    x = str(x or "").strip()
    if not x:
        return ""
    for k in CLASES:
        if x.lower() == k.lower():
            return k
    return ALIAS_CLASE.get(x.lower(), "")


def emoji_clase(c):
    c = norm_clase(c)
    return CLASES[c][0] if c else ""


def puntos_con_clase(motivo, puntos, clase, xp_alumno_parcial):
    """Aplica la habilidad de la clase. Devuelve (puntos, motivo)."""
    c = norm_clase(clase)
    if (c, motivo) in BONO_CLASE:
        return BONO_CLASE[(c, motivo)], f"{motivo} ({CLASES[c][2]})"
    if c == "Knight" and motivo == "Penalización":
        ya = xp_alumno_parcial["motivo"].astype(str).str.startswith("Penalización").any()
        if not ya:
            return 0, "Penalización (Shield)"
    return puntos, motivo


def puede_curar(nombre_healer, xp, parcial):
    x = xp[(xp["parcial"] == str(parcial)) & (xp["motivo"].astype(str).str.startswith(CURAR[0]))]
    return not (x["motivo"].astype(str) == f"{CURAR[0]} (de {nombre_healer})").any()


NIVELES = [(0, "Rookie"), (100, "Explorer"), (250, "Warrior"), (450, "Hero"), (700, "Legend")]
META_DEFAULT = 120   # XP por parcial para tener el 20% completo
PESO = 20            # % de la calificación del parcial


def nivel(xp):
    """(nombre, número 1-5, xp del nivel, xp del siguiente o None)."""
    idx = 0
    for i, (minimo, _) in enumerate(NIVELES):
        if xp >= minimo:
            idx = i
    sig = NIVELES[idx + 1][0] if idx + 1 < len(NIVELES) else None
    return NIVELES[idx][1], idx + 1, NIVELES[idx][0], sig


def progreso(xp):
    """Fracción 0-1 hacia el siguiente nivel."""
    _, _, base, sig = nivel(xp)
    if sig is None:
        return 1.0
    return max(0.0, min(1.0, (xp - base) / (sig - base)))


def totales(alumnos, xp, parcial=None):
    """DataFrame id, nombre, clan, xp (total o de un parcial), ordenado."""
    x = xp if parcial in (None, "Todos") else xp[xp["parcial"] == str(parcial)]
    suma = x.groupby("alumno")["puntos"].sum() if not x.empty else pd.Series(dtype=float)
    df = alumnos.copy()
    df["xp"] = df["id"].map(suma).fillna(0).astype(int)
    return df.sort_values(["xp", "nombre"], ascending=[False, True]).reset_index(drop=True)


def clanes(tot):
    if tot.empty:
        return pd.DataFrame(columns=["clan", "xp", "integrantes", "promedio"])
    g = tot.groupby("clan").agg(xp=("xp", "sum"), integrantes=("id", "count")).reset_index()
    g["promedio"] = (g["xp"] / g["integrantes"]).round(0).astype(int)
    return g.sort_values("xp", ascending=False).reset_index(drop=True)


def logros(alumno_id, alumnos, xp):
    """Lista de (emoji, nombre, descripción) que el alumno ya desbloqueó."""
    mine = xp[xp["alumno"] == alumno_id]
    out = []
    if mine["motivo"].astype(str).str.startswith("Participación").any():
        out.append(("🗣️", "First words", "Primera participación voluntaria"))
    if (mine["motivo"] == "Boss battle").sum() >= 5:
        out.append(("💬", "Chatterbox", "5 Boss battles completos"))
    if mine["motivo"].astype(str).str.startswith("Replay").sum() >= 3:
        out.append(("🎤", "Showtime", "Pasó 3 veces al Replay"))
    if (mine["motivo"] == "Ganó reto").sum() >= 3:
        out.append(("🏆", "Champion", "Su clan ganó 3 retos"))
    # Clan MVP: el que más XP aporta a su clan en algún parcial
    me = alumnos[alumnos["id"] == alumno_id]
    if not me.empty and not xp.empty:
        clan = me.iloc[0]["clan"]
        for p in sorted(set(xp["parcial"])):
            t = totales(alumnos[alumnos["clan"] == clan], xp, p)
            if not t.empty and t.iloc[0]["id"] == alumno_id and t.iloc[0]["xp"] > 0:
                out.append(("👑", f"Clan MVP P{p}", f"El que más XP aportó a {clan} en el parcial {p}"))
    total = int(mine["puntos"].sum())
    if total >= 700:
        out.append(("🌟", "Legend", "Llegó a 700 XP"))
    return out


def calificaciones(alumnos, xp, parcial, meta=META_DEFAULT):
    """Participación (sobre 20) = min(XP del parcial / meta, 1) × 20."""
    t = totales(alumnos, xp, parcial)
    t["participacion_20"] = (t["xp"].clip(lower=0) / float(meta)).clip(upper=1).mul(PESO).round(1)
    return t.sort_values(["clan", "nombre"]).reset_index(drop=True)


def bonos_clan(alumnos, xp, parcial):
    """Bonos al cerrar un parcial. Devuelve lista de (alumno_id, motivo, puntos, clan).
    Se calculan con el XP del parcial SIN contar bonos, y no se repiten si ya se dieron."""
    parcial = str(parcial)
    motivos_bono = {BONO_EQUIPO[0], BONO_CAMPEON[0]}
    xp_p = xp[xp["parcial"] == parcial]
    ya = set(zip(xp_p["alumno"], xp_p["motivo"]))
    base = xp[~xp["motivo"].isin(motivos_bono)]
    tot = totales(alumnos, base, parcial)
    out = []
    if tot.empty:
        return out
    motivo, pts, minimo = BONO_EQUIPO
    for clan, g in tot.groupby("clan"):
        if len(g) and (g["xp"] >= minimo).all():
            out += [(a, motivo, pts, clan) for a in g["id"] if (a, motivo) not in ya]
    cl = clanes(tot)
    if not cl.empty and cl["xp"].max() > 0:
        top = cl[cl["xp"] == cl["xp"].max()]["clan"].tolist()
        motivo, pts = BONO_CAMPEON
        for clan in top:
            out += [(a, motivo, pts, clan) for a in tot[tot["clan"] == clan]["id"] if (a, motivo) not in ya]
    return out
