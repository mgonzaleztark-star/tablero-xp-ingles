# -*- coding: utf-8 -*-
"""Quest 0 · Diagnóstico de nivel (Inglés II). 15 preguntas, de fácil a difícil."""

# (sección, pregunta, opciones, índice correcto)
PREGUNTAS = [
    ("A", "My sister ___ a doctor.", ["are", "is", "am", "be"], 1),
    ("A", "___ you like pizza?", ["Does", "Do", "Are", "Is"], 1),
    ("A", "He ___ to school every day.", ["go", "goes", "going", "is go"], 1),
    ("A", "The opposite of \"cheap\" is...", ["small", "easy", "expensive", "new"], 2),
    ("A", "Be quiet! I'm ___ a movie right now.", ["watch", "watching", "watched", "watches"], 1),
    ("B", "Yesterday I ___ to the beach.", ["go", "went", "gone", "goes"], 1),
    ("B", "___ you study last night?", ["Do", "Were", "Did", "Was"], 2),
    ("B", "She didn't ___ the email.", ["sent", "send", "sends", "sending"], 1),
    ("B", "We ___ dinner when the phone rang.", ["were having", "had", "have", "are having"], 0),
    ("B", "Where ___ you at 9 pm last Friday?", ["was", "did", "were", "are"], 2),
    ("C", "\"Would you like to come to my party?\" Best answer:", ["I'd love to!", "Yes, I would like.", "I like parties.", "No, I don't."], 0),
    ("C", "This jacket is ___ than that one.", ["more cheap", "cheapest", "the cheaper", "cheaper"], 3),
    ("C", "I ___ never ___ sushi. I want to try it!", ["did / eat", "have / eaten", "has / ate", "am / eating"], 1),
    ("C", "You look sick. You ___ see a doctor.", ["would", "will", "should", "are"], 2),
    ("C", "I can't go out tonight. I ___ study for an exam.", ["has to", "must to", "need", "have to"], 3),
]
SECCIONES = {"A": "Presente y básico", "B": "Pasado", "C": "Inglés II"}
LETRAS = "ABCD"
COLUMNAS = ["id", "fecha", "nombre", "carrera", "autoevaluacion", "respuestas", "puntaje", "nivel"]


def nivel_diag(puntaje):
    """Nivel del juego según aciertos (de 15)."""
    if puntaje >= 12:
        return "Warrior", "Ya traes buena base: vas a poder retar al grupo."
    if puntaje >= 7:
        return "Explorer", "Tienes base: este curso la va a reforzar."
    return "Rookie", "Empiezas desde abajo, y aquí vas a subir de nivel rápido."


def calificar(respuestas):
    """respuestas: lista de índices (0-3) o None. Devuelve (puntaje, {sección: aciertos}, texto 'ABDC..')."""
    por_sec = {s: 0 for s in SECCIONES}
    total = 0
    for (sec, _, _, ok), r in zip(PREGUNTAS, respuestas):
        if r == ok:
            total += 1
            por_sec[sec] += 1
    texto = "".join(LETRAS[r] if r is not None else "-" for r in respuestas)
    return total, por_sec, texto


def desglose(texto):
    """Aciertos por sección a partir del texto de respuestas guardado."""
    por_sec = {s: 0 for s in SECCIONES}
    for (sec, _, _, ok), ch in zip(PREGUNTAS, str(texto)):
        if ch in LETRAS and LETRAS.index(ch) == ok:
            por_sec[sec] += 1
    return por_sec


def aciertos_por_pregunta(textos):
    """% de aciertos por pregunta en el grupo."""
    textos = [str(t) for t in textos if str(t)]
    out = []
    for i, (sec, q, opts, ok) in enumerate(PREGUNTAS):
        n = sum(1 for t in textos if len(t) > i and t[i] == LETRAS[ok])
        out.append((i + 1, sec, q, opts[ok], round(100 * n / len(textos)) if textos else 0))
    return out
