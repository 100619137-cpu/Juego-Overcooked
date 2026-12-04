import pyxel
from constantes import TAMANO_CASILLA, DIB_INGREDIENTES, DIB_CHEF_1, DIB_CHEF_2


class Ingrediente:
    # Representa cada alimento individual
    def __init__(self, nombre, estado="entero"):
        # Cada alimento tiene su nombre y su estado inicial "entero"
        self._nombre = nombre
        self._estado = estado

    @property
    def nombre(self):
        return self._nombre

    @property
    def estado(self):
        return self._estado

    @estado.setter
    def estado(self, nuevo_estado):
        # Permite cambiar el estado cuando cortamos o cocinamos el ingrediente
        self._estado = nuevo_estado

    def draw(self, x, y):
        # Dibuja el ingrediente en (x, y) usando el sprite de su estado actual
        if self._estado in DIB_INGREDIENTES[self._nombre]:
            u, v = DIB_INGREDIENTES[self._nombre][self._estado]
            pyxel.blt(x, y, 0, u, v, TAMANO_CASILLA, TAMANO_CASILLA, 0)


class Plato:
    # Representa un plato donde vamos juntando ingredientes hasta conseguir una receta acabada
    def __init__(self):
        self._ingredientes = []
        self._receta_terminada = None

    @property
    def ingredientes(self):
        return self._ingredientes

    @property
    def receta_terminada(self):
        return self._receta_terminada

    @receta_terminada.setter
    def receta_terminada(self, receta):
        self._receta_terminada = receta

    def vaciar(self):
        # Limpia el plato dejando la lista vacía y quitando la receta
        self._ingredientes = []
        self._receta_terminada = None


class Estacion:
    # Representa cada mueble o casilla con la que puede interactuar el chef
    def __init__(self, tipo, x, y, ingrediente_dispensador=None):
        self._tipo = tipo
        self._x = x
        self._y = y
        self._ingrediente_dispensador = ingrediente_dispensador
        self._objeto_encima = None

    @property
    def tipo(self):
        return self._tipo

    @property
    def x(self):
        return self._x

    @property
    def y(self):
        return self._y

    @property
    def ingrediente_dispensador(self):
        return self._ingrediente_dispensador

    @property
    def objeto_encima(self):
        return self._objeto_encima

    @objeto_encima.setter
    def objeto_encima(self, nuevo_objeto):
        self._objeto_encima = nuevo_objeto

    def draw(self):
        # Si el mueble tiene un plato o ingrediente encima, lo dibuja en su posición
        if self._objeto_encima is not None:
            self._objeto_encima.draw(self._x, self._y)


class Chef:
    # Representa a cada uno de los dos jugadores que se mueven y cocinan
    def __init__(self, x, y, numerochef=1, acciones=False, cocina=None, direccion="derecha"):
        self._x = x
        self._y = y
        self._numerochef = numerochef
        self._acciones = acciones
        self._cocina = cocina
        self._direccion = direccion
        self._objeto_en_mano = None

    @property
    def x(self):
        return self._x

    @property
    def y(self):
        return self._y

    @property
    def direccion(self):
        return self._direccion

    @property
    def acciones(self):
        return self._acciones

    @acciones.setter
    def acciones(self, acciones):
        self._acciones = acciones

    def movimiento(self):
        # Controles del Chef 1 (WASD, zona de arriba)
        if self._numerochef == 1:
            if pyxel.btn(pyxel.KEY_A) and self._x >= 0:
                self._x -= 2
                self._direccion = "izquierda"
            if pyxel.btn(pyxel.KEY_D) and self._x <= 176:
                self._x += 2
                self._direccion = "derecha"
            if pyxel.btn(pyxel.KEY_W) and self._y >= 48:
                self._y -= 2
            if pyxel.btn(pyxel.KEY_S) and self._y <= 80:
                self._y += 2

        # Controles del Chef 2 (Flechas, zona de abajo)
        elif self._numerochef == 2:
            if pyxel.btn(pyxel.KEY_LEFT) and self._x >= 0:
                self._x -= 2
                self._direccion = "izquierda"
            if pyxel.btn(pyxel.KEY_RIGHT) and self._x <= 176:
                self._x += 2
                self._direccion = "derecha"
            if pyxel.btn(pyxel.KEY_UP) and self._y >= 112:
                self._y -= 2
            if pyxel.btn(pyxel.KEY_DOWN) and self._y <= 144:
                self._y += 2

    def draw(self):
        # Si mira a la izquierda usamos ancho negativo (-16) para darle la vuelta al dibujo
        if self._direccion == "izquierda":
            ancho = -TAMANO_CASILLA
        else:
            ancho = TAMANO_CASILLA

        # AQUÍ ES DONDE SE CARGAN LOS CHEFS DE TU constantes.py:
        # Chef 1 -> DIB_CHEF_1 = (0, 112) | Chef 2 -> DIB_CHEF_2 = (0, 128)
        if self._numerochef == 1:
            u, v = DIB_CHEF_1
        else:
            u, v = DIB_CHEF_2

        # Pintamos al chef en su posición actual (el 0 del final quita el fondo negro)
        pyxel.blt(self._x, self._y, 0, u, v, ancho, TAMANO_CASILLA, 0)

        # Si el chef lleva comida o un plato en la mano, se dibuja encima de su cabeza
        if self._objeto_en_mano is not None:
            self._objeto_en_mano.draw(self._x, self._y - 10)
