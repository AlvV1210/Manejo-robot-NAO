# -*- coding: utf-8 -*-
"""
Clasificador por palabras clave (baseline explicable para Machine Learning).
Sin dependencias externas: util para comparar luego con modelos entrenados.
"""

from __future__ import print_function

import re


CATEGORY_LABELS = {
    "machine_learning": "Machine Learning",
    "robotics": "Robotica",
    "career": "Carrera universitaria",
    "general": "General",
}


def category_label(category):
    return CATEGORY_LABELS.get(category, category)


CATEGORIES = {
    "machine_learning": {
        "keywords": [
            "aprendizaje", "machine", "learning", "datos", "dataset",
            "modelo", "entrenar", "entrenamiento", "clasificar",
            "clasificacion", "red", "neuronal", "neural", "prediccion",
            "regresion", "supervisado", "no supervisado", "tensorflow",
            "pytorch", "scikit", "feature", "overfitting", "precision",
        ],
        "responses": [
            "En Machine Learning aprendemos patrones a partir de datos.",
            "Un buen modelo equilibra sesgo y varianza. Eso lo vimos en clase.",
            "La clasificacion asigna etiquetas segun caracteristicas del texto.",
            "Entrenar un modelo es optimizar una funcion de perdida con ejemplos.",
        ],
    },
    "robotics": {
        "keywords": [
            "robot", "nao", "naoqi", "sensor", "actuador", "movimiento",
            "choregraphe", "proxy", "joint", "cabeza", "brazo", "led",
            "tactil", "simulacion", "autonomo",
        ],
        "responses": [
            "La robotica combina percepcion, decision y accion en tiempo real.",
            "NAO usa sensores tactiles y modulos ALMotion para gestos seguros.",
            "En este proyecto priorizamos seguridad: sin caminata ni piernas.",
            "Un robot social debe coordinar voz, LEDs y movimiento corporal.",
        ],
    },
    "career": {
        "keywords": [
            "carrera", "computacion", "universidad", "ciclo", "curso",
            "practica", "calificada", "profesor", "estudiante", "trabajo",
            "futuro", "ciencias", "ingenieria", "semestre",
        ],
        "responses": [
            "Ciencias de la Computacion abre caminos en IA, software y robotica.",
            "Esta practica integra ML con un sistema embebido real.",
            "En septimo ciclo ya aplicamos teoria a proyectos concretos.",
            "La interdisciplina entre algoritmos y hardware es clave hoy.",
        ],
    },
    "general": {
        "keywords": [
            "hola", "quien", "que", "como", "cuando", "donde", "porque",
            "ayuda", "nombre", "tiempo", "dia",
        ],
        "responses": [
            "Interesante pregunta. Puedo ayudarte con temas de ML o robotica.",
            "No tengo certeza, pero podemos explorarlo juntos en la demo.",
            "Gracias por preguntar. Sigamos con la demostracion interactiva.",
            "Mi objetivo es mostrar como un sistema simple toma decisiones.",
        ],
    },
}

EXAMPLE_QUESTIONS = [
    "Que es machine learning y como se entrena un modelo?",
    "Como funciona el sensor tactil del NAO?",
    "Para que sirve esta practica calificada en ciencias de la computacion?",
    "Que es overfitting en aprendizaje supervisado?",
    "Como se conecta Python con el robot mediante ALProxy?",
]


def tokenize(text):
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return [t for t in text.split() if t]


def classify(text):
    """
    Retorna dict: category, confidence, scores, tokens.
    Metodo: conteo de keywords (baseline explicable).
    """
    lowered = text.lower()
    tokens = tokenize(text)
    scores = {}

    for category, data in CATEGORIES.items():
        score = 0.0
        for keyword in data["keywords"]:
            if " " in keyword:
                if keyword in lowered:
                    score += 2.0
            elif keyword in tokens:
                score += 1.0
            elif keyword in lowered:
                score += 0.5
        scores[category] = score

    best_category = max(scores, key=lambda k: scores[k])
    best_score = scores[best_category]
    total = sum(scores.values())

    if best_score <= 0:
        best_category = "general"
        confidence = 0.0
    else:
        confidence = best_score / total if total > 0 else 0.0

    return {
        "category": best_category,
        "confidence": round(confidence, 3),
        "scores": scores,
        "tokens": tokens,
    }


def pick_response(category):
    import random
    responses = CATEGORIES[category]["responses"]
    return random.choice(responses)


def format_scores(scores):
    parts = []
    for key in sorted(scores.keys()):
        parts.append("{0}={1}".format(key, scores[key]))
    return ", ".join(parts)
