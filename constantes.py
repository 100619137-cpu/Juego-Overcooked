"""aquí se encuentran todas las constantes que tiene el juego, tanto dimensiones, como tiempos,
puntuaciones, recetas y el mapa de la cocina"""

"""dimensiones de la pantalla y la escala"""

ANCHO_PANTALLA=192
ALTO_TABLERO=32
ALTO_COCINA=144
ALTO_TOTAL=ALTO_TABLERO+ALTO_COCINA
TAMANO_CASILLA=16
ESCALA=4

"""tiempos puntuacion y limites """

FPS=30
DURACION_SERVICIO=180
MAX_FALLOS=3
MAX_PEDIDOS_MISMOTIEMPO=3
TIEMPO_PEDIDO_PRIMERO=3
PEDIDOS_NIVEL_INICIAL=4

"""coordenadas de los dibujos dentro del archivo pyxres"""

DIB_SARTEN=(16, 32)
DIB_BASURA=(32, 32)
DIB_PLATOS=(48, 32)
DIB_PLATO_VACIO=(0, 48)
DIB_BATIDORA=(16, 80)
DIB_TABLA=(32, 80)
DIB_ENTREGA=(48, 80)
DIB_PASO=(0, 96)
DIB_SUELO=(16, 96)
DIB_ENCIMERA=(48, 96)
DIB_PARED=(32, 96)
DIB_CHEF_1=(0, 112)
DIB_CHEF_2=(0, 128)

"""coordenadas dentro del archivo pyxres de los ingredientes"""

DIB_INGREDIENTES = {
    "tomate": {"entero": (0, 0), "cortado": (0, 16)},
    "patata": {"entero": (16, 0), "cortado": (16, 16)},
    "cebolla": {"entero": (32, 0), "cortado": (32, 16)},
    "chorizo": {"entero": (48, 0), "cortado": (48, 16)},
    "huevo": {"entero": (0, 32)}}

"""coordenadas de los dibujos de los platos terminados en pyxres"""

DIB_PLATOS_TERMINADOS = {
    "gazpacho": (16, 48),
    "tortilla": (32, 48),
    "huevos_rotos": (48, 48)}

"""coordenadas de los dibujos de los cajones"""

DIB_CAJONES = {
    "chorizo": (0, 64),
    "tomate": (16, 64),
    "patata": (32, 64),
    "cebolla": (48, 64),
    "huevo": (0, 80)}

"""agrupamos estos en diccionarios para que vincular directamente el nombre
de cada elemento con su sprite "dibujo"."""

"""recetas: Nombre, ingredientes, elemento, puntuación, tiempo, penalización"""

RECETAS = {"gazpacho": (["tomate_cortado", "cebolla_cortado"], "batidora", 10, 48, 5),
    "tortilla": (["patata_cortado", "cebolla_cortado", "huevo"], "sarten", 12, 60, 6),
    "huevos_rotos": (["patata_cortado", "huevo", "chorizo_cortado"], "sarten", 12, 60, 6),}

"""lista con las coordenadas de las estaciones y si llevan ingredientes"""

MAPA_ESTACIONES = [
    ("cajon", 0, 32, "cebolla"),
    ("cajon", 16, 32, "huevo"),
    ("cajon", 32, 32, "chorizo"),
    ("cajon", 0, 160, "tomate"),
    ("cajon", 16, 160, "patata"),
    ("tabla", 64, 32, None),
    ("batidora", 96, 32, None),
    ("entrega", 176, 32, None),
    ("basura", 80, 96, None),
    ("tabla", 64, 160, None),
    ("sarten", 112, 160, None),
    ("platos", 144, 160, None),
    ("paso", 16, 96, None),
    ("paso", 48, 96, None),
    ("paso", 112, 96, None),
    ("paso", 160, 96, None),
    ("mesa", 48, 32, None),
    ("mesa", 80, 32, None),
    ("mesa", 112, 32, None),
    ("mesa", 128, 32, None),
    ("mesa", 144, 32, None),
    ("mesa", 160, 32, None),
    ("mesa", 32, 160, None),
    ("mesa", 48, 160, None),
    ("mesa", 80, 160, None),
    ("mesa", 96, 160, None),
    ("mesa", 128, 160, None),
    ("mesa", 160, 160, None),
    ("mesa", 176, 160, None)]

"""posicion inicial de los chefs"""

POS_INICIAL_CHEF_1=(5 * TAMANO_CASILLA + 8, ALTO_TABLERO + 2 * TAMANO_CASILLA)
POS_INICIAL_CHEF_2 = (5 * TAMANO_CASILLA + 8, ALTO_TABLERO + 6 * TAMANO_CASILLA)

"""velocidad chefs"""

VELOCIDAD_CHEFS=2

"""restricciones de movimiento, bordes, mesas y  pared"""

MOV_IZQUERDA=0
MOV_DERECHA=176
MOV_ARRIBA_CHEF1=48
MOV_ARRIBA_CHEF2=112
MOV_ABAJO_CHEF1=80
MOV_ABAJO_CHEF2=144

"""numero de filas y de columnas"""

filas =ALTO_COCINA//TAMANO_CASILLA
columnas= ANCHO_PANTALLA//TAMANO_CASILLA


