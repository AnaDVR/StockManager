from decimal import Decimal


class ServicioProductos:

    COLUMNAS_PUBLICAS = (
        "codigo,nombre,categoria,precio,"
        "stock,stock_minimo,tipo,"
        "fecha_caducidad,activo,fecha_registro"
    )

    def __init__(self, autenticacion):

        self.__autenticacion = autenticacion
        self.__base_datos = autenticacion.base_datos

    # =====================================
    # VERIFICAR ACCESO
    # =====================================

    def verificar_acceso(self, administrador=False):

        if not self.__autenticacion.sesion_activa():

            raise PermissionError(
                "Debes iniciar sesión"
            )

        if not self.__autenticacion.verificar_permiso(
            "ver_productos"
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

    # =====================================
    # VERIFICAR ADMINISTRADOR
    # =====================================

    def es_administrador(self):

        self.verificar_acceso()

        usuario = (
            self.__autenticacion.obtener_usuario_actual()
        )

        return usuario.obtener_rol() == "Administrador"

    # =====================================
    # OBTENER TABLA
    # =====================================

    def obtener_tabla(self):

        return self.__base_datos.obtener_tabla(
            "productos"
        )

    # =====================================
    # LISTAR PRODUCTOS
    # =====================================

    def listar_productos(self, incluir_inactivos=False):

        self.verificar_acceso(
            administrador=incluir_inactivos
        )

        if self.es_administrador():

            respuesta = (
                self.__base_datos.cliente.rpc(
                    "obtener_productos_administrador",
                    {
                        "p_incluir_inactivos": (
                            incluir_inactivos
                        )
                    }
                )
                .execute()
            )

        else:

            respuesta = (
                self.obtener_tabla()
                .select(self.COLUMNAS_PUBLICAS)
                .eq("activo", True)
                .order("nombre")
                .execute()
            )

        return respuesta.data or []

    # =====================================
    # BUSCAR PRODUCTO POR CODIGO
    # =====================================

    def buscar_producto(self, codigo):

        self.verificar_acceso()

        codigo = str(codigo).strip()

        if self.es_administrador():

            productos = self.listar_productos()

            for producto in productos:

                if str(producto["codigo"]) == codigo:

                    return producto

            return None

        respuesta = (
            self.obtener_tabla()
            .select(self.COLUMNAS_PUBLICAS)
            .eq("codigo", codigo)
            .eq("activo", True)
            .limit(1)
            .execute()
        )

        if respuesta.data:

            return respuesta.data[0]

        return None

    # =====================================
    # BUSCAR PRODUCTOS
    # =====================================

    def buscar_productos(self, texto):

        productos = self.listar_productos()

        texto = str(texto or "").strip().lower()

        return [
            producto
            for producto in productos
            if texto in producto["nombre"].lower()
            or texto in str(producto["codigo"]).lower()
            or texto in producto["categoria"].lower()
        ]

    # =====================================
    # FILTRAR CATEGORIA
    # =====================================

    def filtrar_categoria(self, categoria):

        productos = self.listar_productos()

        return [
            producto
            for producto in productos
            if producto["categoria"] == categoria
        ]

    # =====================================
    # OBTENER CATEGORIAS
    # =====================================

    def obtener_categorias(self):

        productos = self.listar_productos()

        categorias = {
            producto["categoria"]
            for producto in productos
            if producto["categoria"]
        }

        return sorted(categorias)

    # =====================================
    # REGISTRAR PRODUCTO
    # =====================================

    def registrar_producto(
        self,
        producto,
        fecha_caducidad=None
    ):

        self.verificar_acceso(administrador=True)

        datos = producto.convertir_diccionario()

        if datos["tipo"] == "No perecedero":

            datos["fecha_caducidad"] = None

        elif fecha_caducidad is not None:

            if hasattr(fecha_caducidad, "isoformat"):

                fecha_caducidad = (
                    fecha_caducidad.isoformat()
                )

            datos["fecha_caducidad"] = fecha_caducidad

        datos["activo"] = True

        respuesta = (
            self.obtener_tabla()
            .insert(datos)
            .select(self.COLUMNAS_PUBLICAS)
            .execute()
        )

        return respuesta.data

    # =====================================
    # ACTUALIZAR PRODUCTO
    # =====================================

    def actualizar_producto(
        self,
        codigo,
        producto,
        fecha_caducidad=None
    ):

        self.verificar_acceso(administrador=True)

        datos = producto.convertir_diccionario()

        datos.pop("codigo", None)

        # Las existencias se modifican desde inventario.
        datos.pop("stock", None)

        if datos["tipo"] == "No perecedero":

            datos["fecha_caducidad"] = None

        elif fecha_caducidad is not None:

            if hasattr(fecha_caducidad, "isoformat"):

                fecha_caducidad = (
                    fecha_caducidad.isoformat()
                )

            datos["fecha_caducidad"] = fecha_caducidad

        respuesta = (
            self.obtener_tabla()
            .update(datos)
            .eq("codigo", str(codigo).strip())
            .select(self.COLUMNAS_PUBLICAS)
            .execute()
        )

        return respuesta.data

    # =====================================
    # DESACTIVAR PRODUCTO
    # =====================================

    def desactivar_producto(self, codigo):

        self.verificar_acceso(administrador=True)

        respuesta = (
            self.obtener_tabla()
            .update({"activo": False})
            .eq("codigo", str(codigo).strip())
            .select(self.COLUMNAS_PUBLICAS)
            .execute()
        )

        return respuesta.data

    # =====================================
    # REACTIVAR PRODUCTO
    # =====================================

    def reactivar_producto(self, codigo):

        self.verificar_acceso(administrador=True)

        respuesta = (
            self.obtener_tabla()
            .update({"activo": True})
            .eq("codigo", str(codigo).strip())
            .select(self.COLUMNAS_PUBLICAS)
            .execute()
        )

        return respuesta.data

    # =====================================
    # OBTENER PRODUCTOS CON STOCK BAJO
    # =====================================

    def obtener_stock_bajo(self):

        productos = self.listar_productos()

        return [
            producto
            for producto in productos
            if producto["stock"] > 0
            and producto["stock"] <= producto["stock_minimo"]
        ]

    # =====================================
    # OBTENER PRODUCTOS AGOTADOS
    # =====================================

    def obtener_agotados(self):

        productos = self.listar_productos()

        return [
            producto
            for producto in productos
            if producto["stock"] == 0
        ]

    # =====================================
    # CALCULAR VALOR DEL INVENTARIO
    # =====================================

    def calcular_valor_inventario(self):

        self.verificar_acceso(administrador=True)

        productos = self.listar_productos()

        total = Decimal("0.00")

        for producto in productos:

            costo = Decimal(str(producto["costo"]))

            cantidad = producto["stock"]

            total += costo * cantidad

        return total

    # =====================================
    # OBTENER RESUMEN
    # =====================================

    def obtener_resumen(self):

        productos = self.listar_productos()

        stock_bajo = 0

        agotados = 0

        unidades = 0

        for producto in productos:

            unidades += producto["stock"]

            if producto["stock"] == 0:

                agotados += 1

            elif producto["stock"] <= producto["stock_minimo"]:

                stock_bajo += 1

        return {
            "total_productos": len(productos),
            "stock_bajo": stock_bajo,
            "agotados": agotados,
            "unidades": unidades
        }