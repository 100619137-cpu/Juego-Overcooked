import pyxel
from constantes import ANCHO_PANTALLA, ALTO_TOTAL, FPS, ESCALA
from cocina import Cocina


class App:
    def __init__(self):
        # Inicializa la ventana con los valores de constantes.py
        pyxel.init(ANCHO_PANTALLA, ALTO_TOTAL, title="Overcooked Pyxel", fps=FPS, display_scale=ESCALA)
        pyxel.load("my_resource.pyxres")
        self.cocina = Cocina()
        pyxel.run(self.update, self.draw)

    def update(self):
        #si el tiempo llega a 0 pero no se han cometido todos los fallos, si le das al boton del espacio, se reinicia la partida pero contando los puntos de antes y con un pedido mas
        if self.cocina.juego_terminado:
            if pyxel.btnp(pyxel.KEY_SPACE):
                self.cocina = Cocina(self.cocina.nivel +1,self.cocina.puntuacion)
        #si el juego termina por fallos, se reinicia de 0 el juego si pulsas la r
        elif self.cocina.game_over:
            if pyxel.btnp(pyxel.KEY_R):
                self.cocina = Cocina()
        else:


        # si el juego no ha llegado a terminar, actualiza el tiempo de la partida en cada frame
            self.cocina.tiempo()
            self.cocina.mover_chefs()
            self.cocina.interactuar()
            self.cocina.actualizar_pedidos()

    def draw(self):
        # Borra la pantalla y dibuja la cocina
        pyxel.cls(0)
        self.cocina.dibujar()


if __name__ == "__main__":
    App()