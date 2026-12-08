import pyxel
import random

from constantes import (ANCHO_PANTALLA, ALTO_TABLERO, FPS, DURACION_SERVICIO, POS_INICIAL_CHEF_1, POS_INICIAL_CHEF_2,
                        DIB_SUELO, DIB_SARTEN, DIB_BASURA, DIB_PLATOS, DIB_BATIDORA, DIB_TABLA, DIB_ENTREGA, DIB_PASO,
                        TAMANO_CASILLA, ALTO_COCINA, filas, columnas, DIB_INGREDIENTES, DIB_ENCIMERA, DIB_PARED,
                        DIB_CAJONES,
                        RECETAS, MAX_PEDIDOS_MISMOTIEMPO, PEDIDOS_NIVEL_INICIAL)

from entidades import Chef, Estacion, Ingrediente, Plato, Pedido

class Cocina:
    # Esta clase controla toda la partida: el tablero, el reloj, los puntos, los fallos y a los dos cocineros
    def __init__(self, nivel = 1, puntuacion = 0):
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
        self.__puntuacion = puntuacion
        self.__fallos = 0
        self.__game_over = False
        # Contador de fotogramas para saber cuándo toca sacar pedidos y el nivel en el que estamos y los pedidos
        self.__contador_pedidos = 0
        self.__nivel = nivel
        self.__pedidos_creados = 0
        self.__juego_terminado = False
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
    def game_over(self):
        return self.__game_over
    @property
    def juego_terminado(self):
        return self.__juego_terminado

    @property
    def chef1(self):
        return self.__chef1

    @property
    def chef2(self):
        return self.__chef2
    @property
    def nivel(self):
        return self.__nivel

    def tiempo(self):
        # Restamos un fotograma al tiempo restante en cada frame
        if self.__frames_restantes > 0:
            self.__frames_restantes -= 1
            if self.__frames_restantes == 0:
                self.__juego_terminado = True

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

                elif estacion.tipo == "cajon" and isinstance(chef.objeto_en_mano, Plato):
                    # Meto el ingrediente del cajon directo en el plato que llevo
                    chef.objeto_en_mano.anadir_ingrediente(Ingrediente(estacion.ingrediente_dispensador, "entero"),
                    RECETAS)

                #Si es la pila de platos y tiene las manos vacias, cojo un plato
                elif estacion.tipo == "platos" and chef.objeto_en_mano is None:
                    chef.objeto_en_mano = Plato()
                    #Le doy un plato vacio para que lo lleve
                # Si es otro mueble (tabla, batidora, sarten...), dejo o cojo lo de encima

                elif estacion.tipo == "entrega" and isinstance(chef.objeto_en_mano, Plato):
                    plato = chef.objeto_en_mano
                    entregado_ok = False

                    for pedido in self.__pedidos:
                        if not entregado_ok and plato.receta_terminada is not None and pedido.receta == plato.receta_terminada:
                            self.__puntuacion += pedido.puntos
                            self.__pedidos.remove(pedido)
                            entregado_ok = True

                    if not entregado_ok:
                        self.__fallos += 1

                    chef.objeto_en_mano = None
                    accion_realizada = True
                elif estacion.tipo not in ("cajon", "basura", "entrega"):
                    # Si llevo un plato y encima hay un ingrediente, lo meto en el plato
                    if isinstance(chef.objeto_en_mano, Plato) and isinstance(estacion.objeto_encima, Ingrediente):
                        chef.objeto_en_mano.anadir_ingrediente(estacion.objeto_encima, RECETAS)
                        estacion.objeto_encima = None

                    elif (isinstance(chef.objeto_en_mano, Plato) and len(chef.objeto_en_mano.ingredientes) == 0 and
                    chef.objeto_en_mano.receta_terminada is None and estacion.objeto_encima is not None and estacion.tipo in (
                    "tabla", "batidora", "sarten")):
                        # Saco lo que habia en la tabla, batidora o sarten al plato vacio
                        if isinstance(estacion.objeto_encima, str):
                            chef.objeto_en_mano.receta_terminada = estacion.objeto_encima
                        elif isinstance(estacion.objeto_encima, list):
                            for cosa in estacion.objeto_encima:
                                chef.objeto_en_mano.ingredientes.append(cosa)

                            # Compruebo si lo que sacamos de batidora o sarten forma una receta
                            if estacion.tipo in ("batidora", "sarten"):
                                # Recorro todas las recetas disponibles
                                for nombre_receta, datos_receta in RECETAS.items():
                                    # Compruebo si la receta se hace en este aparato
                                    if datos_receta[1] == estacion.tipo:
                                        ingredientes_receta = datos_receta[0]
                                        # Miro si tiene la misma cantidad de ingredientes
                                        if len(chef.objeto_en_mano.ingredientes) == len(ingredientes_receta):
                                            coincide = True
                                            # Compruebo que esten todos los ingredientes necesarios
                                            for ing_req in ingredientes_receta:
                                                if ing_req not in chef.objeto_en_mano.ingredientes:
                                                    coincide = False
                                            # Si coincide todo, marco la receta como terminada en el plato
                                            if coincide:
                                                chef.objeto_en_mano.receta_terminada = nombre_receta

                            estacion.objeto_encima = None

                        estacion.objeto_encima = None

                        # Compruebo si lo que sacamos de batidora o sarten forma una receta
                        if estacion.tipo in ("batidora", "sarten"):
                            # Recorro todas las recetas disponibles
                            for nombre_receta, datos_receta in RECETAS.items():
                                # Compruebo si la receta se hace en este aparato
                                if datos_receta[0] == estacion.tipo:
                                    ingredientes_receta = datos_receta[1]
                                    # Miro si tiene la misma cantidad de ingredientes
                                    if len(chef.objeto_en_mano.ingredientes) == len(ingredientes_receta):
                                        coincide = True
                                        # Compruebo que esten todos los ingredientes necesarios
                                        for ing_req in ingredientes_receta:
                                            if ing_req not in chef.objeto_en_mano.ingredientes:
                                                coincide = False
                                        # Si coincide todo, marco la receta como terminada en el plato
                                        if coincide:
                                            chef.objeto_en_mano.receta_terminada = nombre_receta

                    elif isinstance(chef.objeto_en_mano, Plato) and estacion.tipo in ("tabla", "batidora",
                    "sarten") and estacion.objeto_encima is None:
                        # Si hay cosas en el plato, las paso al aparato y vacio el plato para no duplicarlo
                        if len(chef.objeto_en_mano.ingredientes) > 0:
                            if chef.objeto_en_mano.receta_terminada is not None:
                                estacion.objeto_encima = chef.objeto_en_mano.receta_terminada
                            else:
                                estacion.objeto_encima = list(chef.objeto_en_mano.ingredientes)
                                if estacion.tipo == "tabla":
                                    lista_nueva = []
                                    for cosa in estacion.objeto_encima:
                                        if cosa in ("tomate", "patata", "cebolla", "chorizo"):
                                            lista_nueva.append(cosa + "_cortada")
                                        else:
                                            lista_nueva.append(cosa)
                                    estacion.objeto_encima = lista_nueva
                            chef.objeto_en_mano.vaciar()

                    elif chef.objeto_en_mano is not None and estacion.objeto_encima is None:
                        estacion.objeto_encima = chef.objeto_en_mano
                        chef.objeto_en_mano = None
                        # si se mete dentro de la tabla de cortar, te lo devuelve automaticamente cortado el objeto que le hayas dado
                        if estacion.tipo == "tabla" and isinstance(estacion.objeto_encima, Ingrediente):
                            if "cortado" in DIB_INGREDIENTES[estacion.objeto_encima.nombre]:
                                estacion.objeto_encima.estado = "cortado"


                        # Si se deja dentro de la batidora, cambia su estado a batido
                        elif estacion.tipo == "batidora" and isinstance(estacion.objeto_encima, Ingrediente):
                            # Marcamos el ingrediente como batido
                            estacion.objeto_encima.estado = "batido"

                        # Si se deja dentro de la sartén, cambia su estado a cocinado
                        elif estacion.tipo == "sarten" and isinstance(estacion.objeto_encima, Ingrediente):
                            # Marcamos el ingrediente como cocinado
                            estacion.objeto_encima.estado = "cocinado"


                    # Si tiene las manos vacías, solo puede recogerlo si no es tabla, batidora ni sartén
                    elif chef.objeto_en_mano is None and estacion.objeto_encima is not None:
                        # Comprobamos que no sea un aparato donde hace falta plato para sacar
                        if estacion.tipo != "tabla" and estacion.tipo != "batidora" and estacion.tipo != "sarten":
                            # Pasamos el objeto de la estación a la mano del chef
                            chef.objeto_en_mano = estacion.objeto_encima
                            # Dejamos vacía la estación
                            estacion.objeto_encima = None

                    # Si llevo un plato vacio y en tabla, batidora o sarten hay algo, lo paso al plato
                    elif (isinstance(chef.objeto_en_mano, Plato) and len(chef.objeto_en_mano.ingredientes) == 0 and
                    chef.objeto_en_mano.receta_terminada is None and estacion.objeto_encima is not None and
                    estacion.tipo in ("tabla", "batidora", "sarten")):
                        if isinstance(estacion.objeto_encima, str):
                            chef.objeto_en_mano.receta_terminada = estacion.objeto_encima
                        elif isinstance(estacion.objeto_encima, list):
                            for cosa in estacion.objeto_encima:
                                chef.objeto_en_mano.ingredientes.append(cosa)
                        estacion.objeto_encima = None
    # Actualiza el contador y crea pedidos cuando toca

    def actualizar_pedidos(self):
        # Sumamos 1 fotograma cada vez que se ejecuta este metodo
        self.__contador_pedidos += 1

        # Total de pedidos del nivel y cada cuántos fotogramas toca repartirlos
        total_pedidos = PEDIDOS_NIVEL_INICIAL + (self.__nivel - 1)
        intervalo = (DURACION_SERVICIO * FPS) // total_pedidos

        # Comprobamos si toca sacar el primero o uno de los siguientes
        toca_primero = (self.__pedidos_creados == 0 and self.__contador_pedidos == 3 * FPS)

        toca_siguiente = (self.__pedidos_creados > 0 and self.__pedidos_creados < total_pedidos
                          and self.__contador_pedidos >= self.__pedidos_creados * intervalo)
        # Lo ultimo significa que el contador sea mayor a la duración del servicio(fps) entre el total de pedidos
        # para que salgan distribuidos entre el tiempo del intervalo

        # Creamos pedido solo si toca y no superamos el máximo a la vez
        if (toca_primero or toca_siguiente) and len(self.__pedidos) < MAX_PEDIDOS_MISMOTIEMPO:
            receta = random.choice(list(RECETAS.keys()))
            puntos = RECETAS[receta][2]
            tiempo_frames = RECETAS[receta][3] * FPS
            penalizacion = RECETAS[receta][4]

            self.__pedidos.append(Pedido(receta, puntos, tiempo_frames, penalizacion))
            self.__pedidos_creados += 1

        # Guardamos aquí los pedidos a los que se les ha acabado el tiempo
        pedidos_caducados = []

        # Restamos 1 fotograma a cada pedido activo y miramos si ha caducado
        for pedido in self.__pedidos:
            pedido.descontar_tiempo()
            if pedido.tiempo_restante <= 0:
                pedidos_caducados.append(pedido)

        # Quitamos los pedidos caducados, sumamos fallo y restamos puntos sin bajar de 0
        for pedido in pedidos_caducados:
            self.__pedidos.remove(pedido)
            self.__fallos += 1
            self.__puntuacion = max(0, self.__puntuacion - pedido.penalizacion)
        #si llega a 3 fallos, el juego termina por gameover
        if self.__fallos >= 3:
            self.__game_over = True






    def dibujar(self):
        # Borramos toda la pantalla pintándola de negro antes de dibujar el nuevo fotograma
        pyxel.cls(0)

        #Calculamos los segundos que quedan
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
        #dibujamos la comida donde tiene que ir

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

            for estacion in self.__estaciones:
                estacion.draw()
                # Si hay una lista encima (p. ej. al dejar cosas en la tabla), dibujo el último elemento
                if isinstance(estacion.objeto_encima, list) and len(estacion.objeto_encima) > 0:
                    ultimo = estacion.objeto_encima[-1]
                    # Quito "_cortada" para buscar el sprite que toca
                    if ultimo.endswith("_cortada"):
                        ing = ultimo.replace("_cortada", "")
                        if ing in DIB_INGREDIENTES and "cortado" in DIB_INGREDIENTES[ing]:
                            spr = DIB_INGREDIENTES[ing]["cortado"]
                            pyxel.blt(estacion.x, estacion.y, 0, spr[0], spr[1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
                    elif ultimo in DIB_INGREDIENTES and "entero" in DIB_INGREDIENTES[ultimo]:
                        spr = DIB_INGREDIENTES[ultimo]["entero"]
                        pyxel.blt(estacion.x, estacion.y, 0, spr[0], spr[1], TAMANO_CASILLA, TAMANO_CASILLA, 0)

        # Dibujamos a los dos chefs por encima de todo
        self.__chef1.draw()
        self.__chef2.draw()

        # Dibujamos las tarjetas de los pedidos activos encima de la cocina
        self.dibujar_pedidos()
        #hacemos q si el juego ha terminado por fallos, que la pantalla se ponga en negro y salga la puntuacion alcanzada
        if self.__game_over:
            pyxel.cls(0)

            pyxel.text(78,78, "GAME OVER", 7)
            pyxel.text(78, 87, f"PUNTOS: {self.__puntuacion:03d}", 7)
            pyxel.text(70, 95, f"Pulsa R para empezar de nuevo", 7)
        #si el juego termina porque el tiempo se agota pero no se han cometido 3 errores, sale pantalla para cambiar de nivel
        if self.__frames_restantes == 0:
            pyxel.cls(0)
            pyxel.text(74, 78, "BIEN JUGADO", 7)
            pyxel.text(74, 87, f"PUNTOS: {self.__puntuacion:03d}", 7)
            pyxel.text(46, 100, "PULSA ESPACIO PARA SEGUIR", 7)
    def dibujar_pedidos(self):
        # Posición inicial y tamaño compacto en la franja superior
        x_base = 3
        y_base = 15
        alto = 13
        espacio = 2
        x_actual = x_base

        # Recorremos los pedidos activos y los colocamos uno al lado del otro
        for pedido in self.__pedidos:
            segundos = max(0, pedido.tiempo_restante // FPS)
            nombre = str(pedido.receta).replace("_", " ")
            texto = f"{nombre} {segundos}s"

            # Cada carácter en pyxel.text mide 4 píxeles de ancho + márgenes laterales
            ancho = max(44, len(texto) * 4 + 6)

            # Fondo y borde ajustados al tamaño del texto
            pyxel.rect(x_actual, y_base, ancho, alto, 1)
            pyxel.rectb(x_actual, y_base, ancho, alto, 7)

            # Pintamos el texto dentro del recuadro
            pyxel.text(x_actual + 3, y_base + 4, texto, 7)

            # Avanzamos la X para el siguiente pedido en horizontal
            x_actual += ancho + espacio