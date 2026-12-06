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
        # Actualiza el tiempo de la partida en cada frame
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