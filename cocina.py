import pyxel

from constantes import (ANCHO_PANTALLA, ALTO_TABLERO, FPS, DURACION_SERVICIO, POS_INICIAL_CHEF_1, POS_INICIAL_CHEF_2,
                        DIB_SUELO, DIB_SARTEN, DIB_BASURA, DIB_PLATOS, DIB_BATIDORA, DIB_TABLA, DIB_ENTREGA, DIB_PASO,
                        TAMANO_CASILLA,ALTO_COCINA, filas, columnas, DIB_INGREDIENTES, DIB_ENCIMERA, DIB_PARED)
from entidades import Estacion, Chef


class Cocina:
    # Esta clase controla toda la partida: el tablero, el reloj, los puntos, los fallos y a los dos cocineros
    def __init__(self):
        # Tupla vacía donde guardaremos todos los muebles del mapa (encimeras, sartenes, cajas...)
        self.__estaciones = ()
        # Lista donde iremos metiendo las comandas que pidan los clientes
        self.__pedidos = []
        # Contador de puntos ganados y de platos fallados (si llega a 3 fallos se pierde)
        self.__puntuacion = 0
        self.__fallos = 0
        # Calculamos cuántos fotogramas dura la partida (ej: 180 segundos * 30 FPS = 5400 frames)
        self.__frames_restantes = DURACION_SERVICIO * FPS
        # Creamos a los dos jugadores en sus casillas iniciales, pasándoles (x, y) y su número (1 o 2)
        self.__chef1 = Chef(POS_INICIAL_CHEF_1[0], POS_INICIAL_CHEF_1[1], 1)
        self.__chef2 = Chef(POS_INICIAL_CHEF_2[0], POS_INICIAL_CHEF_2[1], 2)
        # Leemos el mapa nada más empezar para colocar todos los muebles en su sitio


    # --- PROPIEDADES PARA LEER LOS DATOS DE LA COCINA DESDE OTROS ARCHIVOS ---
    @property
    def estaciones(self):
        return self.__estaciones

    @property
    def pedidos(self):
        return self.__pedidos

    @property
    def puntuacion(self):
        return self.__puntuacion

    @property
    def fallos(self):
        return self.__fallos

    @property
    def chef1(self):
        return self.__chef1

    @property
    def chef2(self):
        return self.__chef2



    def tiempo(self):
        # Restamos un fotograma al tiempo restante en cada frame
        if self.__frames_restantes > 0:
            self.__frames_restantes -= 1

    def dibujar(self):
        # Borramos toda la pantalla pintándola de negro antes de dibujar el nuevo fotograma
        pyxel.cls(0)

        # --- 1. CÁLCULO Y DIBUJO DEL MARCADOR SUPERIOR ---
        segundos_totales = self.__frames_restantes // FPS
        minutos = segundos_totales // 60
        segundos = segundos_totales % 60

        # Pintamos la franja azul oscura de arriba y las dos líneas separadoras
        pyxel.rect(0, 0, ANCHO_PANTALLA, ALTO_TABLERO, 1)
        pyxel.line(64, 0, 64, ALTO_TABLERO - 1, 7)
        pyxel.line(128, 0, 128, ALTO_TABLERO - 1, 7)

        # Escribimos errores, puntuación y reloj
        pyxel.text(16, 5, f"ERR:{self.__fallos}/3", 8)
        pyxel.text(80, 4, f"PTS:{self.__puntuacion:03d}", 10)
        pyxel.text(144, 4, f"T:{minutos:02d}:{segundos:02d}", 7)

        # --- 2. DIBUJO DEL TABLERO (SUELO Y MUEBLES SEGÚN EL MAPA) ---
        # Dibujamos todas las filas de manera que se divida el mapa en filas y columnas, y de ahi pintamos cada casilla como el suelo
        for fila in range(filas):
            for col in range(columnas):
                x = col * TAMANO_CASILLA
                y = ALTO_TABLERO + fila * TAMANO_CASILLA



                pyxel.blt(x, y, 0, DIB_SUELO[0], DIB_SUELO[1], TAMANO_CASILLA, TAMANO_CASILLA)
                #aqui usamos las filas creadas para remplazar la fila de suelos por la de las mesas y dibujarlas sin tener que hacerlo individualmente
                if fila == 0 or fila == 8:
                    pyxel.blt(x, y, 0, DIB_ENCIMERA[0], DIB_ENCIMERA[1], TAMANO_CASILLA, TAMANO_CASILLA)
                #aqui lo mismo pero en vez de mesa que sea para la pared. Pero dentro de esa fila, dibujamos las casillas de paso
                elif fila == 4:
                    pyxel.blt(x, y, 0, DIB_PARED[0], DIB_PARED[1], TAMANO_CASILLA, TAMANO_CASILLA)
        for x in (16, 48, 112, 160):
            pyxel.blt(x, 96, 0, DIB_PASO[0], DIB_PASO[1], TAMANO_CASILLA, TAMANO_CASILLA)
        # --- 3. DIBUJO DE LA COMIDA ENCIMA DE LAS MESAS Y DE LOS CHEFS ---
        # Dibujamos las casillas de comida individualmente en cada casilla correspondiente
        pyxel.blt(0, 32, 0, DIB_INGREDIENTES["cebolla"]["entero"][0],DIB_INGREDIENTES["cebolla"]["entero"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(16, 32, 0, DIB_INGREDIENTES["huevo"]["entero"][0],DIB_INGREDIENTES["huevo"]["entero"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(32, 32, 0, DIB_INGREDIENTES["chorizo"]["entero"][0],DIB_INGREDIENTES["chorizo"]["entero"][1] ,TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(0, 160, 0, DIB_INGREDIENTES["tomate"]["entero"][0],DIB_INGREDIENTES["tomate"]["entero"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(16, 160, 0, DIB_INGREDIENTES["patata"]["entero"][0],DIB_INGREDIENTES["patata"]["entero"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        # Si alguna estación tiene un ingrediente o plato encima, lo dibuja
        for estacion in self.__estaciones:
            estacion.draw()

        # Dibujamos a los dos chefs por encima de todo
        self.__chef1.draw()
        self.__chef2.draw()