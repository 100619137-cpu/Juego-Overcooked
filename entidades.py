import pyxel
from constantes import TAMANO_CASILLA, DIB_INGREDIENTES, DIB_CHEF_1, DIB_CHEF_2, DIB_PLATO_VACIO, DIB_PLATOS_TERMINADOS, \
    MOV_IZQUERDA, MOV_DERECHA, MOV_ARRIBA_CHEF1, MOV_ABAJO_CHEF1, MOV_ARRIBA_CHEF2, MOV_ABAJO_CHEF2, VELOCIDAD_CHEFS


class Ingrediente:
    """Representa un alimento con su nombre y su estado actual"""
    def __init__(self, nombre, estado="entero"):
        """Crea el ingrediente con su nombre y el estado inicial"""
        self.__nombre = nombre
        self.__estado = estado

    @property
    def nombre(self):
        return self.__nombre

    @property
    def estado(self):
        return self.__estado

    @estado.setter
    def estado(self, nuevo_estado):
        """Cambia el estado al cortar o cocinar el ingrediente"""
        self.__estado = nuevo_estado



    def draw(self, x, y):
        """Dibuja el ingrediente en la posición indicada según su estado"""
        if self.__estado in DIB_INGREDIENTES[self.__nombre]:
            u, v = DIB_INGREDIENTES[self.__nombre][self.__estado]
            pyxel.blt(x, y, 0, u, v, TAMANO_CASILLA, TAMANO_CASILLA, 0)


class Plato:
    """Representa un plato donde se guardan ingredientes o una receta terminada.
    No se puede coger nada si no tienes un plato"""
    def __init__(self):
        """Empieza vacío y sin ninguna receta terminada"""
        self.__ingredientes = []
        self.__receta_terminada = None

    @property
    def ingredientes(self):
        return self.__ingredientes

    @property
    def receta_terminada(self):
        return self.__receta_terminada

    @receta_terminada.setter
    def receta_terminada(self, receta):
        self.__receta_terminada = receta

    def vaciar(self):
        """Quita los ingredientes y borra la receta terminada. """
        self.__ingredientes = []
        self.__receta_terminada = None

    def anadir_ingrediente(self, ingrediente):
        """Añade un ingrediente a la lista del plato"""
        self.__ingredientes.append(ingrediente)

    def draw(self, x, y):
        """Si ya tiene receta terminada, dibuja el plato final"""
        if self.__receta_terminada in DIB_PLATOS_TERMINADOS:
            u, v = DIB_PLATOS_TERMINADOS[self.__receta_terminada]
            pyxel.blt(x, y, 0, u, v, TAMANO_CASILLA, TAMANO_CASILLA, 0)
            return

        """Si no, dibuja el plato vacío y encima sus ingredientes"""
        u, v = DIB_PLATO_VACIO
        pyxel.blt(x, y, 0, u, v, TAMANO_CASILLA, TAMANO_CASILLA, 0)

        for ing in self.__ingredientes:
            ing.draw(x, y)

class Estacion:
    """Representa un mueble o estación de la cocina"""
    def __init__(self, tipo, x, y, ingrediente_cajon=None):
        self.__tipo = tipo
        self.__x = x
        self.__y = y
        self.__ingrediente_cajon = ingrediente_cajon
        """Lista de ingredientes colocados encima de la estación"""
        self.__objeto_encima = []

    @property
    def tipo(self):
        return self.__tipo

    @property
    def x(self):
        return self.__x

    @property
    def y(self):
        return self.__y

    @property
    def ingrediente_cajon(self):
        return self.__ingrediente_cajon

    @property
    def objeto_encima(self):
        return self.__objeto_encima

    @objeto_encima.setter
    def objeto_encima(self, nuevo_objeto):
        self.__objeto_encima = nuevo_objeto

    def draw(self):
        """Dibuja cada ingrediente que haya encima de la estación"""
        for item in self.__objeto_encima:
            item.draw(self.__x, self.__y)

class Chef:
    """Representa a cada uno de los dos jugadores que se mueven y cocinan"""
    def __init__(self, x, y, numerochef=1, direccion="derecha"):
        """Guardamos posicion, numero de jugador (1 o 2), direccion hacia la que mira y lo que lleva en la mano"""
        self.__x = x
        self.__y = y
        self.__numerochef = numerochef
        self.__direccion = direccion
        """Guarda el Ingrediente o Plato que lleva cogido el chef (empieza con las manos vacias: None)"""
        self.__objeto_en_mano = None

    @property
    def x(self):
        return self.__x

    @property
    def y(self):
        return self.__y

    @property
    def direccion(self):
        return self.__direccion

    @property
    def objeto_en_mano(self):
        return self.__objeto_en_mano

    @objeto_en_mano.setter
    def objeto_en_mano(self, objeto):
        self.__objeto_en_mano = objeto

    def movimiento(self):
        """Controles para el Chef 1 (WASD para moverse). Primero gira, y luego mira donde esta para
         ver si se puede mover o no, porque sino para girar en los bordes hay que hacer maniobras"""
        if self.__numerochef == 1:
            if pyxel.btn(pyxel.KEY_A):
                self.__direccion = "izquierda"
                if self.__x > MOV_IZQUERDA:
                    self.__x -= VELOCIDAD_CHEFS
            if pyxel.btn(pyxel.KEY_D):
                self.__direccion = "derecha"
                if self.__x < MOV_DERECHA:
                    self.__x += VELOCIDAD_CHEFS
            if pyxel.btn(pyxel.KEY_W):
                self.__direccion = "arriba"
                if self.__y > MOV_ARRIBA_CHEF1:
                    self.__y -= VELOCIDAD_CHEFS
            if pyxel.btn(pyxel.KEY_S):
                self.__direccion = "abajo"
                if self.__y < MOV_ABAJO_CHEF1:
                    self.__y += VELOCIDAD_CHEFS
            """Controles para el Chef 2 (Flechas para moverse)"""
        elif self.__numerochef == 2:
            if pyxel.btn(pyxel.KEY_LEFT):
                self.__direccion = "izquierda"
                if self.__x > MOV_IZQUERDA:
                    self.__x -= VELOCIDAD_CHEFS
            if pyxel.btn(pyxel.KEY_RIGHT):
                self.__direccion = "derecha"
                if self.__x < MOV_DERECHA:
                    self.__x += VELOCIDAD_CHEFS
            if pyxel.btn(pyxel.KEY_UP):
                self.__direccion = "arriba"
                if self.__y > MOV_ARRIBA_CHEF2:
                    self.__y -= VELOCIDAD_CHEFS
            if pyxel.btn(pyxel.KEY_DOWN):
                self.__direccion = "abajo"
                if self.__y < MOV_ABAJO_CHEF2:
                    self.__y += VELOCIDAD_CHEFS



    def draw(self):
        """Elegimos coordenadas segun el chef y hacia donde mira"""
        if self.__numerochef == 1:
            if self.__direccion == "izquierda":
                u, v = (32, 112)
            elif self.__direccion == "derecha":
                u, v = (48, 112)
            elif self.__direccion == "arriba":
                u, v = (16, 112)
            else:
                u, v = DIB_CHEF_1
        else:
            if self.__direccion == "izquierda":
                u, v = (32, 128)
            elif self.__direccion == "derecha":
                u, v = (48, 128)
            elif self.__direccion == "arriba":
                u, v = (16, 128)
            else:
                u, v = DIB_CHEF_2

        pyxel.blt(self.__x, self.__y, 0, u, v, TAMANO_CASILLA, TAMANO_CASILLA, 0)

        """Si el chef lleva un ingrediente o un plato en la mano, lo dibujamos encima"""
        if self.__objeto_en_mano is not None:
            self.__objeto_en_mano.draw(self.__x, self.__y - 10)
            """El menos 10 es para que no quede justo encima del chef el objeto"""

    def casilla_enfrente(self):
        """calculo la casilla que tiene justo delante mirando hacia donde apunta"""
        x_delante = self.__x
        y_delante = self.__y

        """sumo o resto el tamano de una casilla segun hacia donde mire el chef, 
        para que asi pueda coger las cosas que esten delante"""
        if self.__direccion == "izquierda":
            x_delante -= TAMANO_CASILLA
        elif self.__direccion == "derecha":
            x_delante += TAMANO_CASILLA
        elif self.__direccion == "arriba":
            y_delante -= TAMANO_CASILLA
        elif self.__direccion == "abajo":
            y_delante += TAMANO_CASILLA

        """devuelvo las coordenadas de esa casilla"""
        return x_delante, y_delante

class Pedido:
    """Representa un pedido de un cliente con su receta, puntos, penalización y tiempo restante"""
    def __init__(self, receta, puntos, tiempo_limite, penalizacion):
        self.__receta = receta
        self.__puntos = puntos
        self.__tiempo_restante = tiempo_limite
        self.__penalizacion = penalizacion

    @property
    def receta(self):
        return self.__receta

    @property
    def puntos(self):
        return self.__puntos

    @property
    def tiempo_restante(self):
        return self.__tiempo_restante

    @property
    def penalizacion(self):
        return self.__penalizacion

    def descontar_tiempo(self):
        """Resta un fotograma al tiempo del pedido si aún queda tiempo"""
        if self.__tiempo_restante > 0:
            self.__tiempo_restante -= 1