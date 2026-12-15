# -*- coding: utf-8 -*-
"""Listening missions: formato de preguntas, calificación y misiones sugeridas de la guía.

Formato de preguntas (una por bloque, el docente lo escribe en un cuadro de texto):
    ? Pregunta abierta (la revisa el docente)
    * Pregunta de opción múltiple
    + opción correcta
    - opción incorrecta
"""
import json

import pandas as pd

PESO_LISTENING = 15  # % del parcial

PLANTILLA_M1 = """* "Went" is the past of...
+ go
- want
- win
? Write the title and the artist of the song.
? Write 5 verbs in the PAST that you heard in the song.
? Choose 2 of those verbs and write their present form (example: went → go).
? What happened in the song? Write 1 or 2 sentences in English."""

# (número, título, parcial, instrucciones) según la guía docente
SUGERIDAS = [
    (1, "A song with past verbs", "1", "Listen to the song (2 times). Then answer the questions."),
    (2, "A short recipe video", "1", "Watch the video. Write the ingredients and the quantities."),
    (3, "Product review: which one?", "1", "Watch the review of two products. Which one does the person recommend? Why?"),
    (4, "At the doctor's", "2", "Watch the doctor's appointment. Complete the patient's information."),
    (5, "Tips for students", "2", "Listen to the podcast or video. Write three tips."),
    (6, "Hotel check-in", "2", "Watch the check-in. Write the dates, the type of room and the price."),
    (7, "Interview: my job", "3", "Watch the interview. What does the person enjoy about the job? What don't they enjoy?"),
    (8, "Opening a bank account", "3", "Watch the video. Complete the form."),
]


def parse(texto):
    """Convierte el texto del docente en lista de preguntas. Devuelve (preguntas, errores)."""
    qs, errs = [], []
    for n, raw in enumerate(str(texto or "").splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        tag, body = line[0], line[1:].strip()
        if tag == "?":
            qs.append({"q": body, "tipo": "open"})
        elif tag == "*":
            qs.append({"q": body, "tipo": "mc", "opts": [], "ok": None})
        elif tag in "+-":
            if not qs or qs[-1]["tipo"] != "mc":
                errs.append(f"Línea {n}: la opción no tiene una pregunta * antes.")
                continue
            if tag == "+":
                qs[-1]["ok"] = len(qs[-1]["opts"])
            qs[-1]["opts"].append(body)
        else:
            errs.append(f"Línea {n}: debe empezar con ?, *, + o -.")
    for i, q in enumerate(qs, 1):
        if not q["q"]:
            errs.append(f"Pregunta {i}: está vacía.")
        if q["tipo"] == "mc" and (len(q["opts"]) < 2 or q["ok"] is None):
            errs.append(f"Pregunta {i}: necesita al menos 2 opciones y una marcada con +.")
    return qs, errs


def to_text(qs):
    out = []
    for q in qs:
        if q["tipo"] == "open":
            out.append(f"? {q['q']}")
        else:
            out.append(f"* {q['q']}")
            out += [f"{'+' if j == q['ok'] else '-'} {o}" for j, o in enumerate(q["opts"])]
    return "\n".join(out)


def preguntas(row):
    try:
        return json.loads(row["preguntas"] or "[]")
    except (TypeError, ValueError):
        return []


def auto_score(qs, resp):
    """Aciertos de opción múltiple."""
    return sum(1 for q, r in zip(qs, resp) if q["tipo"] == "mc" and r == q["ok"])


def n_abiertas(qs):
    return sum(1 for q in qs if q["tipo"] == "open")


def es_youtube(url):
    u = str(url or "").lower()
    return "youtube.com" in u or "youtu.be" in u


def calificaciones(alumnos, misiones, entregas, parcial):
    """Listening (sobre 15) = promedio de (puntaje / preguntas) de las misiones ya dejadas del parcial
    (abiertas o con alguna entrega); sin entrega = 0."""
    dejadas = (misiones["abierta"] == "1") | misiones["id"].isin(entregas["mision"])
    ms = misiones[(misiones["parcial"].astype(str) == str(parcial)) & dejadas].sort_values("numero")
    t = alumnos[["id", "nombre", "clan"]].copy()
    cols = []
    for _, m in ms.iterrows():
        n = len(preguntas(m)) or 1
        e = entregas[entregas["mision"] == m["id"]].drop_duplicates("alumno", keep="last").set_index("alumno")["puntaje"]
        col = f"M{int(m['numero'])}"
        t[col] = t["id"].map(e).fillna(0).astype(float) / n * 10
        cols.append(col)
    t["listening_15"] = (t[cols].mean(axis=1) / 10 * PESO_LISTENING).round(1) if cols else 0.0
    for c in cols:
        t[c] = t[c].round(1)
    return t.sort_values(["clan", "nombre"]).reset_index(drop=True), cols


def resumen_entregas(entregas_m, qs, nombres):
    """Tabla para revisar: una columna por pregunta con lo que contestó cada alumno."""
    rows = []
    for _, e in entregas_m.iterrows():
        try:
            resp = json.loads(e["respuestas"] or "[]")
        except ValueError:
            resp = []
        r = {"id": e["id"], "alumno": nombres.get(e["alumno"], e["alumno"]), "fecha": e["fecha"],
             "auto": int(e["auto"]), "abiertas_ok": int(e["abiertas_ok"]), "revisada": e["revisada"] == "1"}
        for i, q in enumerate(qs):
            a = resp[i] if i < len(resp) else ""
            if q["tipo"] == "mc":
                a = ("✅ " if a == q["ok"] else "❌ ") + (q["opts"][a] if isinstance(a, int) and 0 <= a < len(q["opts"]) else "—")
            r[f"P{i + 1}"] = a
        rows.append(r)
    return pd.DataFrame(rows)
