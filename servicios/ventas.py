from decimal import Decimal

from modelos.venta import Venta
from modelos.perecedero import ProductoPerecedero
from modelos.no_perecedero import ProductoNoPerecedero
from servicios.productos import ServicioProductos


class ServicioVentas:

    def __init__(self, autenticacion):

        self.__autenticacion = autenticacion
        self.__base_datos = autenticacion.base_datos

        self.__servicio_productos = ServicioProductos(
            autenticacion
        )

    def verificar_acceso(self):

        if not self.__autenticacion.sesion_activa():

            raise PermissionError(
                "Debes iniciar sesión"
            )

        if not self.__autenticacion.verificar_permiso(
            "registrar_ventas"
        ):

            raise PermissionError(
                "No tienes permiso para registrar ventas"
            )

    def es_administrador(self):

        self.verificar_acceso()

        usuario = (
            self.__autenticacion.obtener_usuario_actual()
        )

        return usuario.obtener_rol() == "Administrador"

    def crear_venta(self):

        self.verificar_acceso()

        return Venta()

    def construir_producto(self, datos):

        argumentos = {
            "codigo": datos["codigo"],
            "nombre": datos["nombre"],
            "categoria": datos["categoria"],
            "costo": Decimal("0.00"),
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

    def listar_productos_disponibles(self):

        self.verificar_acceso()

        registros = (
            self.__base_datos.obtener_tabla("productos")
            .select(
                "codigo,nombre,categoria,precio,"
                "stock,stock_minimo,tipo,fecha_caducidad"
            )
            .eq("activo", True)
            .gt("stock", 0)
            .order("nombre")
            .execute()
        )

        productos = []

        for datos in registros.data or []:

            if (
                datos["tipo"] == "Perecedero"
                and not datos["fecha_caducidad"]
            ):
                continue

            producto = self.construir_producto(datos)

            if producto.disponible():

                productos.append(producto)

        return productos

    def buscar_productos(self, texto):

        self.verificar_acceso()

        texto = str(texto or "").strip().lower()

        productos = self.listar_productos_disponibles()

        return [
            producto
            for producto in productos
            if texto in str(producto.codigo).lower()
            or texto in producto.nombre.lower()
            or texto in producto.categoria.lower()
        ]

    def buscar_producto(self, codigo):

        self.verificar_acceso()

        codigo = str(codigo).strip()

        productos = self.listar_productos_disponibles()

        for producto in productos:

            if str(producto.codigo) == codigo:

                return producto

        return None

    def agregar_producto(self, venta, codigo, cantidad=1):

        self.verificar_acceso()

        if not isinstance(venta, Venta):

            raise TypeError("Venta inválida")

        producto = self.buscar_producto(codigo)

        if producto is None:

            raise ValueError(
                "Producto no encontrado o no disponible"
            )

        venta.agregar_producto(
            producto,
            cantidad
        )

        return venta

    def aplicar_descuento(self, venta, descuento):

        self.verificar_acceso()

        if not isinstance(venta, Venta):

            raise TypeError("Venta inválida")

        if not self.es_administrador():

            raise PermissionError(
                "Solo el administrador puede aplicar descuentos"
            )

        venta.aplicar_descuento(descuento)

    def registrar_venta(self, venta):

        self.verificar_acceso()

        if not isinstance(venta, Venta):

            raise TypeError("Venta inválida")

        if venta.descuento > 0:

            if not self.es_administrador():

                raise PermissionError(
                    "No tienes permiso para aplicar descuentos"
                )

        venta.validar_venta()

        parametros = venta.convertir_diccionario()

        respuesta = (
            self.__base_datos.cliente.rpc(
                "registrar_venta",
                parametros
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
                    "No se pudo confirmar la venta"
                )
            )

        venta.confirmar_venta(resultado)

        return resultado

    def generar_ticket(self, resultado):

        self.verificar_acceso()

        if not resultado.get("exito"):

            raise ValueError(
                "La venta no está confirmada"
            )

        lineas = [
            "================================",
            "          STOCKMANAGER",
            "         TICKET DE VENTA",
            "================================",
            f"Venta: #{resultado['venta_id']}",
            f"Fecha: {resultado['fecha']}",
            "--------------------------------"
        ]

        for producto in resultado["productos"]:

            precio = Decimal(
                str(producto["precio_unitario"])
            )

            subtotal = Decimal(
                str(producto["subtotal"])
            )

            lineas.extend([
                producto["nombre"],
                (
                    f"{producto['cantidad']} x "
                    f"${precio:,.2f} = "
                    f"${subtotal:,.2f}"
                )
            ])

        subtotal = Decimal(str(resultado["subtotal"]))
        descuento = Decimal(str(resultado["descuento"]))
        total = Decimal(str(resultado["total"]))

        lineas.extend([
            "--------------------------------",
            f"Subtotal:  ${subtotal:,.2f}",
            f"Descuento: ${descuento:,.2f}",
            f"TOTAL:     ${total:,.2f}",
            f"Pago: {resultado['metodo_pago']}"
        ])

        if resultado["metodo_pago"] == "Efectivo":

            efectivo = Decimal(
                str(resultado["efectivo"])
            )

            cambio = Decimal(
                str(resultado["cambio"])
            )

            lineas.extend([
                f"Efectivo: ${efectivo:,.2f}",
                f"Cambio:   ${cambio:,.2f}"
            ])

        lineas.extend([
            "================================",
            "     Gracias por su compra",
            "================================"
        ])

        return "\n".join(lineas)