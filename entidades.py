import pyxel
from constantes import TAMANO_CASILLA, DIB_INGREDIENTES, DIB_CHEF_1, DIB_CHEF_2, DIB_PLATO_VACIO, DIB_PLATOS_TERMINADOS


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

    def anadir_ingrediente(self, ingrediente, recetas):
        # Si está cortado, uso "nombre_cortada"; si no, solo su nombre
        if ingrediente.estado == "cortado":
            clave = f"{ingrediente.nombre}_cortada"
        else:
            clave = ingrediente.nombre

        # Meto el ingrediente dentro del plato
        self._ingredientes.append(clave)

    def draw(self, x, y):
        # Si el plato ya tiene una receta terminada, pintamos su dibujo final directamente
        if self._receta_terminada in DIB_PLATOS_TERMINADOS:
            u, v = DIB_PLATOS_TERMINADOS[self._receta_terminada]
            pyxel.blt(x, y, 0, u, v, TAMANO_CASILLA, TAMANO_CASILLA, 0)
            return

        # Si todavía no está hecha la receta, primero pintamos el plato vacío
        u, v = DIB_PLATO_VACIO
        pyxel.blt(x, y, 0, u, v, TAMANO_CASILLA, TAMANO_CASILLA, 0)

        # Recorremos cada ingrediente que hemos ido metiendo en el plato
        for ing in self._ingredientes:
            if ing.endswith("_cortada"):
                nombre = ing.replace("_cortada", "")
                estado = "cortado"
            else:
                nombre = ing
                estado = "entero"

            if nombre in DIB_INGREDIENTES and estado in DIB_INGREDIENTES[nombre]:
                u, v = DIB_INGREDIENTES[nombre][estado]
                pyxel.blt(x, y, 0, u, v, TAMANO_CASILLA, TAMANO_CASILLA, 0)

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
        # Si hay algo encima de la estacion, lo dibujo segun el tipo que sea
        if self._objeto_encima is not None:
            # Si es una lista (por ejemplo lo que dejamos en tabla, batidora o sarten), dibujo cada cosa
            if isinstance(self._objeto_encima, list):
                for item in self._objeto_encima:
                    if item.endswith("_cortado"):
                        nombre = item[:-8]
                        estado = "cortado"
                    else:
                        nombre = item
                        estado = "entero"
                    if nombre in DIB_INGREDIENTES and estado in DIB_INGREDIENTES[nombre]:
                        u, v = DIB_INGREDIENTES[nombre][estado]
                        pyxel.blt(self._x, self._y, 0, u, v, TAMANO_CASILLA, TAMANO_CASILLA, 0)
            # Si no es una lista (un Ingrediente o Plato), uso su propio draw
            else:
                self._objeto_encima.draw(self._x, self._y)


class Chef:
    # Representa a cada uno de los dos jugadores que se mueven y cocinan
    def __init__(self, x, y, numerochef=1, direccion="derecha"):
        # Guardamos posicion, numero de jugador (1 o 2), direccion hacia la que mira y lo que lleva en la mano
        self._x = x
        self._y = y
        self._numerochef = numerochef


        self._direccion = direccion
        # Guarda el Ingrediente o Plato que lleva cogido el chef (empieza con las manos vacias: None)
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



    def movimiento(self):
        # Controles para el Chef 1 (WASD para moverse)
        if self._numerochef == 1:
            if pyxel.btn(pyxel.KEY_A):
                #esto va para todo. Primero cambia de direccion, porque sino si esta en un borde no se puede girar, y luego, si esta dentro de su rango de movimiento, se puede mover
                self._direccion = "izquierda"
                if self._x >= 0:
                    self._x -= 2
            if pyxel.btn(pyxel.KEY_D):
                self._direccion = "derecha"
                if self._x <= 176:
                    self._x += 2
            if pyxel.btn(pyxel.KEY_W):
                self._direccion = "arriba"
                if self._y >= 48:
                    self._y -= 2
            if pyxel.btn(pyxel.KEY_S):
                self._direccion = "abajo"
                if self._y <= 80:
                    self._y += 2
            # Controles para el Chef 2 (Flechas)
        elif self._numerochef == 2:
            if pyxel.btn(pyxel.KEY_LEFT):
                self._direccion = "izquierda"
                if self._x >= 0:
                    self._x -= 2
            if pyxel.btn(pyxel.KEY_RIGHT):
                self._direccion = "derecha"
                if self._x <= 176:
                    self._x += 2
            if pyxel.btn(pyxel.KEY_UP):
                self._direccion = "arriba"
                if self._y >= 112:
                    self._y -= 2
            if pyxel.btn(pyxel.KEY_DOWN):
                self._direccion = "abajo"
                if self._y <= 144:
                    self._y += 2


    def draw(self):
        # Elegimos coordenadas segun el chef y hacia donde mira
        if self._numerochef == 1:
            if self._direccion == "izquierda":
                u, v = (32, 112)
            elif self._direccion == "derecha":
                u, v = (48, 112)
            elif self._direccion == "arriba":
                u, v = (16, 112)
            else:
                u, v = DIB_CHEF_1
        else:
            if self._direccion == "izquierda":
                u, v = (32, 128)
            elif self._direccion == "derecha":
                u, v = (48, 128)
            elif self._direccion == "arriba":
                u, v = (16, 128)
            else:
                u, v = DIB_CHEF_2

        pyxel.blt(self._x, self._y, 0, u, v, TAMANO_CASILLA, TAMANO_CASILLA, 0)

# Si el chef lleva un ingrediente o un plato en la mano, lo dibujamos encima
        if self._objeto_en_mano is not None:
            self._objeto_en_mano.draw(self._x, self._y - 10)
            #El menos 10 es para que no quede justo encima del chef el objeto

    # Devuelvo lo que lleva en la mano el chef (o None si tiene las manos vacias)
    @property
    def objeto_en_mano(self):
        return self._objeto_en_mano

    # Guardo el nuevo objeto en la mano del chef
    @objeto_en_mano.setter
    def objeto_en_mano(self, objeto):
        self._objeto_en_mano = objeto

    # Calculo las coordenadas (x, y) de la casilla que tiene justo delante el chef
    def casilla_enfrente(self):
        x_delante = self._x
        # Empiezo desde la x actual del chef
        y_delante = self._y
        # Empiezo desde la y actual del chef

        if self._direccion == "izquierda":
            x_delante -= 16
            # Miro una casilla a la izquierda
        elif self._direccion == "derecha":
            x_delante += 16
            # Miro una casilla a la derecha
        elif self._direccion == "arriba":
            y_delante -= 16
            # Miro una casilla hacia arriba
        elif self._direccion == "abajo":
            y_delante += 16
            # Miro una casilla hacia abajo

        return x_delante, y_delante
        # Devuelvo la casilla frontal
class Pedido:
    # Representa una comanda de un cliente con su receta, puntos, penalización y tiempo restante
    def __init__(self, receta, puntos, tiempo_limite, penalizacion):
        self._receta = receta
        self._puntos = puntos
        self._tiempo_restante = tiempo_limite
        self._penalizacion = penalizacion

    @property
    def receta(self):
        return self._receta

    @property
    def puntos(self):
        return self._puntos

    @property
    def tiempo_restante(self):
        return self._tiempo_restante

    @property
    def penalizacion(self):
        return self._penalizacion

    def descontar_tiempo(self):
        # Resta un fotograma al tiempo del pedido si aún queda tiempo
        if self._tiempo_restante > 0:
            self._tiempo_restante -= 1