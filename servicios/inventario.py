from modelos.inventario import Inventario
from modelos.perecedero import ProductoPerecedero
from modelos.no_perecedero import ProductoNoPerecedero
from servicios.productos import ServicioProductos


class ServicioInventario:

    def __init__(self, autenticacion):

        self.__autenticacion = autenticacion
        self.__base_datos = autenticacion.base_datos

        self.__servicio_productos = ServicioProductos(
            autenticacion
        )

    def verificar_acceso(self, administrador=False):

        if not self.__autenticacion.sesion_activa():

            raise PermissionError(
                "Debes iniciar sesión"
            )

        if not self.__autenticacion.verificar_permiso(
            "ver_inventario"
        ):

            raise PermissionError(
                "Acceso no autorizado"
            )

        usuario = (
            self.__autenticacion.obtener_usuario_actual()
        )

        if administrador:

            if usuario.obtener_rol() != "Administrador":

                raise PermissionError(
                    "Operación exclusiva del administrador"
                )

    def es_administrador(self):

        self.verificar_acceso()

        usuario = (
            self.__autenticacion.obtener_usuario_actual()
        )

        return usuario.obtener_rol() == "Administrador"

    def construir_producto(self, datos):

        argumentos = {
            "codigo": datos["codigo"],
            "nombre": datos["nombre"],
            "categoria": datos["categoria"],
            "costo": datos["costo"],
            "precio": datos["precio"],
            "stock": datos["stock"],
            "stock_minimo": datos["stock_minimo"]
        }

        if datos["tipo"] == "Perecedero":

            return ProductoPerecedero(
                **argumentos,
                fecha_caducidad=datos["fecha_caducidad"]
            )

        return ProductoNoPerecedero(
            **argumentos
        )

    def cargar_inventario(self):

        self.verificar_acceso(administrador=True)

        inventario = Inventario()

        productos = (
            self.__servicio_productos.listar_productos()
        )

        for datos in productos:

            producto = self.construir_producto(datos)

            inventario.registrar_producto(producto)

        return inventario

    def listar_productos(self):

        self.verificar_acceso()

        productos = (
            self.__servicio_productos.listar_productos()
        )

        if not self.es_administrador():

            productos = [
                {
                    clave: valor
                    for clave, valor in producto.items()
                    if clave != "costo"
                }
                for producto in productos
            ]

        return productos

    def buscar_producto(self, codigo):

        self.verificar_acceso()

        producto = (
            self.__servicio_productos.buscar_producto(
                codigo
            )
        )

        if producto is None:

            return None

        if not self.es_administrador():

            producto = dict(producto)
            producto.pop("costo", None)

        return producto

    def registrar_movimiento(
        self,
        codigo,
        tipo,
        cantidad,
        motivo
    ):

        self.verificar_acceso(administrador=True)

        codigo = str(codigo or "").strip()
        tipo = str(tipo or "").strip()
        motivo = str(motivo or "").strip()

        if not codigo:

            raise ValueError(
                "El código del producto es obligatorio"
            )

        if tipo not in ("Entrada", "Salida"):

            raise ValueError(
                "Tipo de movimiento inválido"
            )

        try:

            cantidad = int(str(cantidad).strip())

        except (ValueError, TypeError):

            raise ValueError(
                "La cantidad debe ser un número entero"
            )

        if cantidad <= 0:

            raise ValueError(
                "La cantidad debe ser mayor a cero"
            )

        if not motivo:

            raise ValueError(
                "El motivo es obligatorio"
            )

        respuesta = (
            self.__base_datos.cliente.rpc(
                "registrar_movimiento_inventario",
                {
                    "p_codigo": codigo,
                    "p_tipo": tipo,
                    "p_cantidad": cantidad,
                    "p_motivo": motivo
                }
            )
            .execute()
        )

        resultado = respuesta.data

        if not isinstance(resultado, dict):

            raise RuntimeError(
                "Respuesta inesperada de Supabase"
            )

        if not resultado.get("exito"):

            raise RuntimeError(
                resultado.get(
                    "mensaje",
                    "No se confirmó el movimiento"
                )
            )

        return resultado

    def registrar_entrada(
        self,
        codigo,
        cantidad,
        motivo
    ):

        return self.registrar_movimiento(
            codigo,
            "Entrada",
            cantidad,
            motivo
        )

    def registrar_salida(
        self,
        codigo,
        cantidad,
        motivo
    ):

        return self.registrar_movimiento(
            codigo,
            "Salida",
            cantidad,
            motivo
        )

    def obtener_historial(
        self,
        codigo=None,
        tipo=None,
        limite=100
    ):

        self.verificar_acceso(administrador=True)

        if not isinstance(limite, int) or limite <= 0:

            raise ValueError(
                "El límite debe ser un entero positivo"
            )

        consulta = (
            self.__base_datos.obtener_tabla(
                "movimientos_inventario"
            )
            .select("*")
        )

        if codigo:

            consulta = consulta.eq(
                "producto_codigo",
                str(codigo).strip()
            )

        if tipo:

            if tipo not in ("Entrada", "Salida"):

                raise ValueError(
                    "Tipo de movimiento inválido"
                )

            consulta = consulta.eq(
                "tipo",
                tipo
            )

        respuesta = (
            consulta
            .order("fecha", desc=True)
            .order("id", desc=True)
            .limit(limite)
            .execute()
        )

        return respuesta.data or []

    def obtener_stock_bajo(self):

        productos = self.listar_productos()

        return [
            producto
            for producto in productos
            if 0 < producto["stock"]
            <= producto["stock_minimo"]
        ]

    def obtener_agotados(self):

        productos = self.listar_productos()

        return [
            producto
            for producto in productos
            if producto["stock"] == 0
        ]

    def obtener_caducados(self):

        from datetime import date

        hoy = date.today()

        productos = self.listar_productos()

        return [
            producto
            for producto in productos
            if producto["tipo"] == "Perecedero"
            and producto["fecha_caducidad"]
            and date.fromisoformat(
                producto["fecha_caducidad"]
            ) < hoy
        ]

    def obtener_proximos_a_caducar(self, dias=30):

        from datetime import date, timedelta

        if dias < 0:

            raise ValueError(
                "Los días no pueden ser negativos"
            )

        hoy = date.today()
        limite = hoy + timedelta(days=dias)

        productos = self.listar_productos()

        return [
            producto
            for producto in productos
            if producto["tipo"] == "Perecedero"
            and producto["fecha_caducidad"]
            and hoy <= date.fromisoformat(
                producto["fecha_caducidad"]
            ) <= limite
        ]

    def calcular_valor_inventario(self):

        self.verificar_acceso(administrador=True)

        inventario = self.cargar_inventario()

        return inventario.valor_total_inventario()

    def calcular_ganancia_potencial(self):

        self.verificar_acceso(administrador=True)

        inventario = self.cargar_inventario()

        return inventario.ganancia_potencial()

    def obtener_resumen(self):

        self.verificar_acceso()

        productos = self.listar_productos()

        resumen = {
            "productos": len(productos),

            "unidades": sum(
                p["stock"]
                for p in productos
            ),

            "stock_bajo": sum(
                1 for p in productos
                if 0 < p["stock"] <= p["stock_minimo"]
            ),

            "agotados": sum(
                1 for p in productos
                if p["stock"] == 0
            ),

            "caducados": len(
                self.obtener_caducados()
            ),

            "proximos_a_caducar": len(
                self.obtener_proximos_a_caducar()
            )
        }

        if self.es_administrador():

            inventario = self.cargar_inventario()

            resumen["valor_inventario"] = (
                inventario.valor_total_inventario()
            )

            resumen["ganancia_potencial"] = (
                inventario.ganancia_potencial()
            )

        return resumen