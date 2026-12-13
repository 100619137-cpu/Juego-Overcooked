import pyxel
from constantes import ANCHO_PANTALLA, ALTO_TOTAL, FPS, ESCALA
from cocina import Cocina


class Juego:
    def __init__(self):
        """Inicia la ventana con los valores de constantes.py"""
        pyxel.init(ANCHO_PANTALLA, ALTO_TOTAL, title="Overcooked Pyxel", fps=FPS, display_scale=ESCALA)
        pyxel.load("my_resource.pyxres")
        self.__cocina = Cocina()
        pyxel.run(self.update, self.draw)

    def update(self):
        """si el tiempo llega a 0 pero no se han cometido todos los fallos, si le das al boton del espacio, se reinicia la partida pero contando los puntos de antes y con un pedido mas"""
        if self.__cocina.juego_terminado:
            if pyxel.btnp(pyxel.KEY_SPACE):
                self.cocina = Cocina(self.__cocina.nivel +1,self.__cocina.puntuacion,self.__cocina.fallos)
            """#si el juego termina por fallos, se reinicia de 0 el juego si pulsas la r"""
        elif self.__cocina.game_over:
            if pyxel.btnp(pyxel.KEY_R):
                self.__cocina = Cocina()
        else:
            """si el juego no ha llegado a terminar, actualiza el tiempo de la partida en cada frame"""
            self.__cocina.tiempo()
            self.__cocina.mover_chefs()
            self.__cocina.interactuar()
            self.__cocina.actualizar_pedidos()

    def draw(self):
        """Dibuja la cocina frame x frame"""
        pyxel.cls(0)
        self.__cocina.dibujar()

Juego()