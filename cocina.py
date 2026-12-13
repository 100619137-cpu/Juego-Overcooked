import pyxel
import random

from constantes import (MAPA_ESTACIONES, ALTO_TABLERO, FPS, DURACION_SERVICIO, POS_INICIAL_CHEF_1, POS_INICIAL_CHEF_2,
                        DIB_SUELO, DIB_SARTEN, DIB_BASURA, DIB_PLATOS, DIB_BATIDORA, DIB_TABLA, DIB_ENTREGA, DIB_PASO,
                        TAMANO_CASILLA, filas, columnas, DIB_INGREDIENTES, DIB_ENCIMERA, DIB_PARED,
                        DIB_CAJONES, DIB_PLATOS_TERMINADOS, RECETAS, MAX_FALLOS, MAX_PEDIDOS_MISMOTIEMPO, PEDIDOS_NIVEL_INICIAL, ANCHO_PANTALLA)

from entidades import Chef, Estacion, Ingrediente, Plato, Pedido

class Cocina:
    # Esta clase controla toda la partida: el tablero, el reloj, los puntos, los fallos y a los dos cocineros
    def __init__(self, nivel = 1, puntuacion = 0, fallos = 0):

        # saco cada estacion de la lista de constantes para no repetir Estacion(...) a mano
        lista_estaciones = []
        for datos in MAPA_ESTACIONES:
            tipo = datos[0]
            x = datos[1]
            y = datos[2]
            # los cajones tienen 4 datos porque llevan ingrediente, el resto solo 3
            if len(datos) > 3:
                ing = datos[3]
            else:
                ing = None
            # creo la estacion y la meto en la lista temporal
            lista_estaciones.append(Estacion(tipo, x, y, ing))

        # lo guardo como tupla igual que antes
        self.__estaciones = tuple(lista_estaciones)
        # Lista donde iremos metiendo las comandas que pidan los clientes
        self.__pedidos = []
        # Contador de puntos ganados y de platos fallados (si llega a 3 fallos se pierde)
        self.__puntuacion = puntuacion
        self.__fallos = fallos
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
        # Compruebo si pulsa Shift izquierdo el chef 1 o Shift derecho el chef 2
        if pyxel.btnp(pyxel.KEY_LSHIFT):
            self.accion_chef(self.__chef1)
        if pyxel.btnp(pyxel.KEY_RSHIFT):
            self.accion_chef(self.__chef2)

    def buscar_receta_terminada(self, plato, tipo_aparato):
        # Preparo la lista de lo que lleva el plato ahora mismo
        estado_plato = []
        for ing in plato.ingredientes:
            if ing.estado == "cortado":
                estado_plato.append(f"{ing.nombre}_cortado")
            else:
                estado_plato.append(ing.nombre)

        # Miro si coincide con alguna receta del aparato actual
        for nombre_receta, datos_receta in RECETAS.items():
            if datos_receta[1] == tipo_aparato:
                ingredientes_receta = datos_receta[0]
                if len(estado_plato) == len(ingredientes_receta):
                    coinciden = True
                    for item in ingredientes_receta:
                        if item not in estado_plato:
                            coinciden = False
                    if coinciden:
                        return nombre_receta

        return None

    def usar_mueble_cocina(self, chef, estacion):
        objeto = chef.objeto_en_mano
        tiene_plato = objeto is not None

        # Si lleva un plato y hay ingredientes en el mueble, los paso al plato
        if tiene_plato and len(estacion.objeto_encima) > 0:
            for ing in estacion.objeto_encima:
                objeto.anadir_ingrediente(ing)
            estacion.objeto_encima = []

            if estacion.tipo in ("batidora", "sarten"):
                receta = self.buscar_receta_terminada(objeto, estacion.tipo)
                if receta is not None:
                    objeto.receta_terminada = receta

        # Si lleva un plato con ingredientes y el mueble está libre, los dejo ahí
        elif tiene_plato and len(objeto.ingredientes) > 0 and len(estacion.objeto_encima) == 0:
            lista_objetos = list(objeto.ingredientes)
            for ing in lista_objetos:
                if estacion.tipo == "tabla" and "cortado" in DIB_INGREDIENTES[ing.nombre]:
                    ing.estado = "cortado"
            estacion.objeto_encima = lista_objetos
            objeto.vaciar()

        # Si tiene las manos vacías y el mueble tiene ingredientes, los corto si es tabla
        elif not tiene_plato and len(estacion.objeto_encima) > 0:
            if estacion.tipo == "tabla":
                for ing in estacion.objeto_encima:
                    if "cortado" in DIB_INGREDIENTES[ing.nombre]:
                        ing.estado = "cortado"

    def accion_chef(self, chef):
        # Busco la casilla que tiene justo enfrente el chef
        x_frente, y_frente = chef.casilla_enfrente()

        # Miro todas las estaciones para ver cuál pilla delante
        for estacion in self.__estaciones:
            dif_x = estacion.x - x_frente
            dif_y = estacion.y - y_frente
            if -10 < dif_x < 10 and -10 < dif_y < 10:
                objeto = chef.objeto_en_mano
                tiene_plato = objeto is not None

                # Basura: vacía el plato si lleva uno
                if estacion.tipo == "basura" and tiene_plato:
                    objeto.vaciar()

                # Cajón: mete un ingrediente entero si lleva un plato
                elif estacion.tipo == "cajon" and tiene_plato:
                    if estacion.ingrediente_cajon is not None:
                        ingrediente_nuevo = Ingrediente(estacion.ingrediente_cajon, "entero")
                        objeto.anadir_ingrediente(ingrediente_nuevo)

                # Platos: da un plato nuevo si tiene las manos vacías
                elif estacion.tipo == "platos" and not tiene_plato:
                    chef.objeto_en_mano = Plato()

                # Entrega: comprueba si el plato coincide con algún pedido activo
                elif estacion.tipo == "entrega" and tiene_plato:
                    entregado_ok = False
                    for pedido in self.__pedidos:
                        if (
                                not entregado_ok
                                and objeto.receta_terminada is not None
                                and pedido.receta == objeto.receta_terminada
                        ):
                            self.__puntuacion += pedido.puntos
                            self.__pedidos.remove(pedido)
                            entregado_ok = True

                    if not entregado_ok:
                        self.__fallos += 1

                    chef.objeto_en_mano = None

                # Mesa o paso: deja o recoge el plato
                elif estacion.tipo in ("mesa", "paso"):
                    if tiene_plato and len(estacion.objeto_encima) == 0:
                        estacion.objeto_encima = [objeto]
                        chef.objeto_en_mano = None
                    elif not tiene_plato and len(estacion.objeto_encima) > 0:
                        chef.objeto_en_mano = estacion.objeto_encima[0]
                        estacion.objeto_encima = []

                # Tabla, batidora o sartén
                elif estacion.tipo in ("tabla", "batidora", "sarten"):
                    self.usar_mueble_cocina(chef, estacion)

    def actualizar_pedidos(self):
        # Sumo 1 frame al contador de pedidos
        self.__contador_pedidos += 1

        # Calculo total de pedidos del nivel y cada cuántos frames sale uno
        total_pedidos = PEDIDOS_NIVEL_INICIAL + self.__nivel - 1
        intervalo = (DURACION_SERVICIO * FPS) // total_pedidos

        # Miro si toca sacar pedido nuevo y si hay hueco
        toca_primero = self.__pedidos_creados == 0 and self.__contador_pedidos == 3 * FPS
        toca_siguiente = (0 < self.__pedidos_creados < total_pedidos
                          and self.__contador_pedidos >= self.__pedidos_creados * intervalo)

        if (toca_primero or toca_siguiente) and len(self.__pedidos) < MAX_PEDIDOS_MISMOTIEMPO:
            receta = random.choice(list(RECETAS.keys()))
            datos = RECETAS[receta]
            pedido_nuevo = Pedido(receta, datos[2], datos[3] * FPS, datos[4])
            self.__pedidos.append(pedido_nuevo)
            self.__pedidos_creados += 1

        # Resto tiempo a cada pedido y anoto los caducados
        caducados = []
        for pedido in self.__pedidos:
            pedido.descontar_tiempo()
            if pedido.tiempo_restante <= 0:
                caducados.append(pedido)

        # Quito los caducados, sumo fallo y resto puntos sin bajar de 0
        for pedido in caducados:
            self.__pedidos.remove(pedido)
            self.__fallos += 1
            self.__puntuacion -= pedido.penalizacion
            if self.__puntuacion < 0:
                self.__puntuacion = 0

        # Si llego al máximo de fallos, game over
        if self.__fallos >= MAX_FALLOS:
            self.__game_over = True

    def dibujar(self):
        # Borramos toda la pantalla pintándola de negro antes de dibujar el nuevo fotograma
        pyxel.cls(0)

        # Calculamos los segundos que quedan
        segundos_totales = self.__frames_restantes // FPS
        minutos = segundos_totales // 60
        segundos = segundos_totales % 60

        # Pintamos la franja azul oscura de arriba y las dos líneas separadoras
        pyxel.rect(0, 0, ANCHO_PANTALLA, ALTO_TABLERO, 1)
        pyxel.line(64, 0, 64, 12, 7)
        pyxel.line(128, 0, 128, 12, 7)

        # Escribimos errores, puntuación y reloj
        pyxel.text(16, 5, f"ERR:{self.__fallos}/3", 8)
        pyxel.text(80, 4, f"PTS:{self.__puntuacion:03d}", 10)
        pyxel.text(144, 4, f"T:{minutos:02d}:{segundos:02d}", 7)

        # Dibujamos todas las filas de manera que se divida el mapa en filas y columnas, y de ahí pintamos cada casilla como el suelo
        for fila in range(filas):
            for col in range(columnas):
                x = col * TAMANO_CASILLA
                y = ALTO_TABLERO + fila * TAMANO_CASILLA

                pyxel.blt(x, y, 0, DIB_SUELO[0], DIB_SUELO[1], TAMANO_CASILLA, TAMANO_CASILLA)
                # Aquí usamos las filas creadas para remplazar la fila de suelos por la de las mesas y dibujarlas sin tener que hacerlo individualmente
                if fila == 0 or fila == 8:
                    pyxel.blt(x, y, 0, DIB_ENCIMERA[0], DIB_ENCIMERA[1], TAMANO_CASILLA, TAMANO_CASILLA)
                # Aquí lo mismo pero en vez de mesa que sea para la pared. Pero dentro de esa fila, dibujamos las casillas de paso
                elif fila == 4:
                    pyxel.blt(x, y, 0, DIB_PARED[0], DIB_PARED[1], TAMANO_CASILLA, TAMANO_CASILLA)

        for x in (16, 48, 112, 160):
            pyxel.blt(x, 96, 0, DIB_PASO[0], DIB_PASO[1], TAMANO_CASILLA, TAMANO_CASILLA)

        # Cajones e ingredientes de arriba (fila 0 -> y = 32)
        pyxel.blt(0, 32, 0, DIB_CAJONES["cebolla"][0], DIB_CAJONES["cebolla"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(0, 32, 0, DIB_INGREDIENTES["cebolla"]["entero"][0], DIB_INGREDIENTES["cebolla"]["entero"][1],
                  TAMANO_CASILLA, TAMANO_CASILLA, 0)

        pyxel.blt(16, 32, 0, DIB_CAJONES["huevo"][0], DIB_CAJONES["huevo"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(16, 32, 0, DIB_INGREDIENTES["huevo"]["entero"][0], DIB_INGREDIENTES["huevo"]["entero"][1],
                  TAMANO_CASILLA, TAMANO_CASILLA, 0)

        pyxel.blt(32, 32, 0, DIB_CAJONES["chorizo"][0], DIB_CAJONES["chorizo"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(32, 32, 0, DIB_INGREDIENTES["chorizo"]["entero"][0], DIB_INGREDIENTES["chorizo"]["entero"][1],
                  TAMANO_CASILLA, TAMANO_CASILLA, 0)

        # Cajones e ingredientes de abajo (fila 8 -> y = 160)
        pyxel.blt(0, 160, 0, DIB_CAJONES["tomate"][0], DIB_CAJONES["tomate"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
        pyxel.blt(0, 160, 0, DIB_INGREDIENTES["tomate"]["entero"][0], DIB_INGREDIENTES["tomate"]["entero"][1],
                  TAMANO_CASILLA, TAMANO_CASILLA, 0)

        pyxel.blt(16, 160, 0, DIB_CAJONES["patata"][0], DIB_CAJONES["patata"][1], TAMANO_CASILLA, TAMANO_CASILLA, 0)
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

        # Si alguna estación tiene ingredientes encima, los dibuja
        for estacion in self.__estaciones:
            estacion.draw()

        # Dibujamos a los dos chefs por encima de todo
        self.__chef1.draw()
        self.__chef2.draw()

        # Dibujamos las tarjetas de los pedidos activos encima de la cocina
        self.dibujar_pedidos()

        # Hacemos que si el juego ha terminado por fallos, la pantalla se ponga en negro y salga la puntuación alcanzada
        if self.__game_over:
            pyxel.cls(0)
            pyxel.text(78, 78, "GAME OVER", 7)
            pyxel.text(78, 87, f"PUNTOS: {self.__puntuacion:03d}", 7)
            pyxel.text(70, 95, "Pulsa R para empezar de nuevo", 7)

        # Si el juego termina porque el tiempo se agota pero no se han cometido 3 errores, sale pantalla para cambiar de nivel
        elif self.__frames_restantes == 0:
            pyxel.cls(0)
            pyxel.text(74, 78, "BIEN JUGADO", 7)
            pyxel.text(74, 87, f"PUNTOS: {self.__puntuacion:03d}", 7)
            pyxel.text(46, 100, "PULSA ESPACIO PARA SEGUIR", 7)

    def dibujar_pedidos(self):
        # Posición inicial y tamaño fijo de las cajitas de pedidos
        x_base = 3
        y_base = 14
        alto = 17
        ancho = 60
        espacio = 2
        x_actual = x_base

        # Recorro los pedidos activos y los dibujo uno al lado del otro
        for pedido in self.__pedidos:
            # Calculo los segundos restantes sin bajar de 0
            segundos = pedido.tiempo_restante // FPS
            if segundos < 0:
                segundos = 0

            # Caja del pedido
            pyxel.rect(x_actual, y_base, ancho, alto, 1)
            pyxel.rectb(x_actual, y_base, ancho, alto, 7)

            # Icono del plato terminado
            if pedido.receta in DIB_PLATOS_TERMINADOS:
                u, v = DIB_PLATOS_TERMINADOS[pedido.receta]
                pyxel.blt(x_actual + 2, y_base + 1, 0, u, v, TAMANO_CASILLA, TAMANO_CASILLA, 0)

            # Segundos restantes arriba a la derecha del icono
            pyxel.text(x_actual + 20, y_base + 2, f"{segundos}s", 7)

            # Siglas de ingredientes según la receta
            texto_ing = ""
            if pedido.receta == "gazpacho":
                texto_ing = "T+C"
            elif pedido.receta == "tortilla":
                texto_ing = "P+C+H"
            elif pedido.receta == "huevos_rotos":
                texto_ing = "P+H+Ch"

            # Dibujo las siglas debajo del tiempo
            pyxel.text(x_actual + 20, y_base + 9, texto_ing, 7)

            # Avanzo en X para el siguiente pedido
            x_actual += ancho + espacio