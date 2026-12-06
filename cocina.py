import pyxel

from constantes import (ANCHO_PANTALLA, ALTO_TABLERO, FPS, DURACION_SERVICIO, POS_INICIAL_CHEF_1, POS_INICIAL_CHEF_2,
                        DIB_SUELO, DIB_SARTEN, DIB_BASURA, DIB_PLATOS, DIB_BATIDORA, DIB_TABLA, DIB_ENTREGA, DIB_PASO,
                        TAMANO_CASILLA, ALTO_COCINA, filas, columnas, DIB_INGREDIENTES, DIB_ENCIMERA, DIB_PARED, DIB_CAJONES)

from entidades import Chef, Estacion, Ingrediente, Plato

class Cocina:
    # Esta clase controla toda la partida: el tablero, el reloj, los puntos, los fallos y a los dos cocineros
    def __init__(self):
        # Creo y guardo todos los muebles de la cocina como objetos Estacion (tipo, x, y y lo que dan si es cajon) para saber donde estan y poder interactuar con ellos
        self.__estaciones = (
            Estacion("cajon", 0, 32, "cebolla"),
            # Cajon de cebolla arriba a la izquierda
            Estacion("cajon", 16, 32, "huevo"),
            # Cajon de huevo arriba
            Estacion("cajon", 32, 32, "chorizo"),
            # Cajon de chorizo arriba
            Estacion("cajon", 0, 160, "tomate"),
            # Cajon de tomate abajo a la izquierda
            Estacion("cajon", 16, 160, "patata"),
            # Cajon de patata abajo
            Estacion("tabla", 64, 32),
            # Tabla de cortar de arriba
            Estacion("batidora", 96, 32),
            # Batidora en la zona de arriba
            Estacion("entrega", 176, 32),
            # Zona de entrega de platos
            Estacion("basura", 80, 96),
            # Cubo de basura en el centro
            Estacion("tabla", 64, 160),
            # Tabla de cortar de abajo
            Estacion("sarten", 112, 160),
            # Sarten en la zona de abajo
            Estacion("platos", 144, 160),
            #estaciones de paso
            Estacion("paso", 16, 96),
            Estacion("paso", 48, 96),
            Estacion("paso", 112, 96),
            Estacion("paso", 160, 96),
            Estacion("mesa", 48, 32),
            Estacion("mesa", 80, 32),
            Estacion("mesa", 112, 32),
            Estacion("mesa", 128, 32),
            Estacion("mesa", 144, 32),
            Estacion("mesa", 160, 32),

            # Mesas de abajo (fila 8, y = 160), las casillas que no tienen otro mueble
            Estacion("mesa", 32, 160),
            Estacion("mesa", 48, 160),
            Estacion("mesa", 80, 160),
            Estacion("mesa", 96, 160),
            Estacion("mesa", 128, 160),
            Estacion("mesa", 160, 160),
            Estacion("mesa", 176, 160),)
            # Pila de platos abajo
        # Lista donde iremos metiendo las comandas que pidan los clientes
        self.__pedidos = []
        # Contador de puntos ganados y de platos fallados (si llega a 3 fallos se pierde)
        self.__puntuacion = 0
        self.__fallos = 0
        # Calculamos cuántos fotogramas dura la partida
        self.__frames_restantes = DURACION_SERVICIO * FPS
        # Creamos a los dos jugadores en sus casillas iniciales, pasándoles (x, y) y su número (1 o 2)
        self.__chef1 = Chef(POS_INICIAL_CHEF_1[0], POS_INICIAL_CHEF_1[1], 1)
        self.__chef2 = Chef(POS_INICIAL_CHEF_2[0], POS_INICIAL_CHEF_2[1], 2)



    # Propertys para leer los datos de la cocina desde otros archivos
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

    def mover_chefs(self):
        # Mueve a los dos cocineros según las teclas pulsadas
        self.__chef1.movimiento()
        self.__chef2.movimiento()

    def interactuar(self):
        # Compruebo si pulsa la E el chef 1 o ENTER el chef 2
        if pyxel.btnp(pyxel.KEY_E):
            self.accion_chef(self.__chef1)
        if pyxel.btnp(pyxel.KEY_SHIFT):
            self.accion_chef(self.__chef2)

    def accion_chef(self, chef):
        # Miro que casilla tiene delante el chef
        x_frente, y_frente = chef.casilla_enfrente()

        # Recorro todas las estaciones para ver si hay alguna delante
        for estacion in self.__estaciones:
            # Calculo la diferencia en X y en Y y miro que este entre -16 y 16
            dif_x = estacion.x - x_frente
            dif_y = estacion.y - y_frente
            if -10 < dif_x < 10 and -10 < dif_y < 10:
                # Si es la basura y lleva algo en la mano, lo tiro
                if estacion.tipo == "basura" and chef.objeto_en_mano is not None:
                    chef.objeto_en_mano = None

                # Si es un cajon y tiene las manos vacias, cojo el ingrediente
                elif estacion.tipo == "cajon" and chef.objeto_en_mano is None:
                    chef.objeto_en_mano = Ingrediente(estacion.ingrediente_dispensador, "entero")
                #Si es la pila de platos y tiene las manos vacias, cojo un plato
                elif estacion.tipo == "platos" and chef.objeto_en_mano is None:
                    chef.objeto_en_mano = Plato()
                    #Le doy un plato vacio para que lo lleve
                # Si es otro mueble (tabla, batidora, sarten...), dejo o cojo lo de encima

                elif estacion.tipo not in ("cajon", "basura", "entrega"):
                    if chef.objeto_en_mano is not None and estacion.objeto_encima is None:
                        estacion.objeto_encima = chef.objeto_en_mano
                        chef.objeto_en_mano = None
                        #si se mete dentro de la tabla de cortar, te lo devuelve automaticamente cortado el objeto que le hayas dado
                        if estacion.tipo == "tabla" and isinstance(estacion.objeto_encima,Ingrediente):
                            if "cortado" in DIB_INGREDIENTES[estacion.objeto_encima.nombre]:
                                estacion.objeto_encima.estado = "cortado"



                    elif chef.objeto_en_mano is None and estacion.objeto_encima is not None:
                        chef.objeto_en_mano = estacion.objeto_encima
                        estacion.objeto_encima = None





                # Salgo del bucle porque ya encontre el mueble de enfrente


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
        # --- 3. DIBUJO DE LA COMIDA, CAOJONES Y DE LOS CHEFS ---

            # Cajones e ingredientes de arriba (fila 0 -> y = 32)
            pyxel.blt(0, 32, 0, DIB_CAJONES["cebolla"][0], DIB_CAJONES["cebolla"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
            pyxel.blt(0, 32, 0, DIB_INGREDIENTES["cebolla"]["entero"][0], DIB_INGREDIENTES["cebolla"]["entero"][1],
                      TAMANO_CASILLA, TAMANO_CASILLA, 0)

            pyxel.blt(16, 32, 0, DIB_CAJONES["huevo"][0], DIB_CAJONES["huevo"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
            pyxel.blt(16, 32, 0, DIB_INGREDIENTES["huevo"]["entero"][0], DIB_INGREDIENTES["huevo"]["entero"][1],
                      TAMANO_CASILLA, TAMANO_CASILLA, 0)

            pyxel.blt(32, 32, 0, DIB_CAJONES["chorizo"][0], DIB_CAJONES["chorizo"][1], TAMANO_CASILLA, TAMANO_CASILLA,
                      0)
            pyxel.blt(32, 32, 0, DIB_INGREDIENTES["chorizo"]["entero"][0], DIB_INGREDIENTES["chorizo"]["entero"][1],
                      TAMANO_CASILLA, TAMANO_CASILLA, 0)

            # Cajones e ingredientes de abajo (fila 8 -> y = 160)
            pyxel.blt(0, 160, 0, DIB_CAJONES["tomate"][0], DIB_CAJONES["tomate"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
            pyxel.blt(0, 160, 0, DIB_INGREDIENTES["tomate"]["entero"][0], DIB_INGREDIENTES["tomate"]["entero"][1],
                      TAMANO_CASILLA, TAMANO_CASILLA, 0)

            pyxel.blt(16, 160, 0, DIB_CAJONES["patata"][0], DIB_CAJONES["patata"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
            pyxel.blt(16, 160, 0, DIB_INGREDIENTES["patata"]["entero"][0], DIB_INGREDIENTES["patata"]["entero"][1],
                      TAMANO_CASILLA, TAMANO_CASILLA, 0)

        # Dibujamos las casillas de comida individualmente en cada casilla correspondiente
        pyxel.blt(0, 32, 0, DIB_INGREDIENTES["cebolla"]["entero"][0],DIB_INGREDIENTES["cebolla"]["entero"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(16, 32, 0, DIB_INGREDIENTES["huevo"]["entero"][0],DIB_INGREDIENTES["huevo"]["entero"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(32, 32, 0, DIB_INGREDIENTES["chorizo"]["entero"][0],DIB_INGREDIENTES["chorizo"]["entero"][1] ,TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(0, 160, 0, DIB_INGREDIENTES["tomate"]["entero"][0],DIB_INGREDIENTES["tomate"]["entero"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(16, 160, 0, DIB_INGREDIENTES["patata"]["entero"][0],DIB_INGREDIENTES["patata"]["entero"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        # Si alguna estación tiene un ingrediente o plato encima, lo dibuja

        # Dibujamos las casillas de comida individualmente en cada casilla correspondiente


        pyxel.blt(0, 32, 0, DIB_INGREDIENTES["cebolla"]["entero"][0], DIB_INGREDIENTES["cebolla"]["entero"][1],
                  TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(16, 160, 0, DIB_INGREDIENTES["patata"]["entero"][0], DIB_INGREDIENTES["patata"]["entero"][1],
                  TAMANO_CASILLA, TAMANO_CASILLA, 0)

        # Fila 0 (y = 32): tabla, batidora, entrega


        pyxel.blt(64, 32, 0, DIB_TABLA[0], DIB_TABLA[1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(96, 32, 0, DIB_BATIDORA[0], DIB_BATIDORA[1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(176, 32, 0, DIB_ENTREGA[0], DIB_ENTREGA[1], TAMANO_CASILLA, TAMANO_CASILLA, 0)

        # Fila 4 (y = 96): cubo de basura


        pyxel.blt(80, 96, 0, DIB_BASURA[0], DIB_BASURA[1], TAMANO_CASILLA, TAMANO_CASILLA, 0)

        # Fila 8 (y = 160): tabla, sartén, pila de platos


        pyxel.blt(64, 160, 0, DIB_TABLA[0], DIB_TABLA[1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(112, 160, 0, DIB_SARTEN[0], DIB_SARTEN[1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(144, 160, 0, DIB_PLATOS[0], DIB_PLATOS[1], TAMANO_CASILLA, TAMANO_CASILLA, 0)

        for estacion in self.__estaciones:
            estacion.draw()

        # Dibujamos a los dos chefs por encima de todo
        self.__chef1.draw()
        self.__chef2.draw()