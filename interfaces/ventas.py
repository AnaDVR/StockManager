import flet as ft

from decimal import Decimal
from modelos.venta import Venta
from servicios.ventas import ServicioVentas


class InterfazVentas:

    def __init__(self, page, autenticacion, regresar):

        self.page = page
        self.autenticacion = autenticacion
        self.regresar = regresar

        self.servicio = ServicioVentas(autenticacion)

        self.es_administrador = (
            self.servicio.es_administrador()
        )

        self.venta = self.servicio.crear_venta()

        self.productos = []

        self.procesando = False

    def mostrar(self):

        self.page.clean()

        self.page.horizontal_alignment = (
            ft.CrossAxisAlignment.STRETCH
        )

        self.page.vertical_alignment = (
            ft.MainAxisAlignment.START
        )

        self.mensaje = ft.Text("", size=14)

        self.buscador = ft.TextField(
            label="Buscar por nombre o código",
            prefix_icon=ft.Icons.SEARCH,
            on_change=self.filtrar_productos
        )

        self.lista_productos = ft.ResponsiveRow(
            controls=[],
            spacing=12,
            run_spacing=12
        )

        self.lista_carrito = ft.Column(
            controls=[],
            spacing=10
        )

        self.texto_subtotal = ft.Text(
            "$0.00",
            size=18
        )

        self.texto_total = ft.Text(
            "$0.00",
            size=32,
            weight=ft.FontWeight.BOLD,
            color="#059669"
        )

        self.texto_unidades = ft.Text(
            "0 unidades",
            color="#64748B"
        )

        self.texto_cambio = ft.Text(
            "$0.00",
            size=22,
            color="#059669"
        )

        self.descuento = ft.TextField(
            label="Descuento ($)",
            value="0",
            visible=self.es_administrador,
            on_change=self.actualizar_totales
        )

        self.metodo_pago = ft.Dropdown(
            label="Método de pago",
            value="Efectivo",
            options=[
                ft.DropdownOption(key=metodo)
                for metodo in Venta.METODOS_PAGO
            ],
            on_select=self.cambiar_metodo_pago
        )

        self.efectivo = ft.TextField(
            label="Efectivo recibido ($)",
            on_change=self.actualizar_totales
        )

        self.boton_registrar = ft.Button(
            content="Registrar venta",
            icon=ft.Icons.CHECK_CIRCLE,
            bgcolor="#059669",
            color="#FFFFFF",
            height=50,
            disabled=True,
            on_click=self.registrar_venta
        )

        panel_productos = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "Productos disponibles",
                        size=23,
                        weight=ft.FontWeight.BOLD
                    ),
                    self.buscador,
                    self.lista_productos
                ],
                spacing=15
            ),
            bgcolor="#FFFFFF",
            padding=20,
            border_radius=15,
            col={
                "xs": 12,
                "md": 7
            }
        )

        panel_carrito = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.SHOPPING_CART,
                                color="#2563EB",
                                size=30
                            ),
                            ft.Text(
                                "Carrito de venta",
                                size=23,
                                weight=ft.FontWeight.BOLD
                            )
                        ]
                    ),
                    self.texto_unidades,
                    ft.Divider(),
                    self.lista_carrito,
                    ft.Button(
                        content="Vaciar carrito",
                        icon=ft.Icons.DELETE_OUTLINE,
                        color="#DC2626",
                        on_click=self.vaciar_carrito
                    ),
                    ft.Divider(),
                    ft.Row(
                        controls=[
                            ft.Text("Subtotal"),
                            self.texto_subtotal
                        ],
                        alignment=(
                            ft.MainAxisAlignment.SPACE_BETWEEN
                        )
                    ),
                    self.descuento,
                    ft.Row(
                        controls=[
                            ft.Text(
                                "TOTAL",
                                weight=ft.FontWeight.BOLD
                            ),
                            self.texto_total
                        ],
                        alignment=(
                            ft.MainAxisAlignment.SPACE_BETWEEN
                        )
                    ),
                    ft.Divider(),
                    self.metodo_pago,
                    self.efectivo,
                    ft.Row(
                        controls=[
                            ft.Text("Cambio"),
                            self.texto_cambio
                        ],
                        alignment=(
                            ft.MainAxisAlignment.SPACE_BETWEEN
                        )
                    ),
                    self.boton_registrar
                ],
                spacing=15
            ),
            bgcolor="#FFFFFF",
            padding=20,
            border_radius=15,
            col={
                "xs": 12,
                "md": 5
            }
        )

        self.page.add(
            ft.Column(
                controls=[
                    ft.Text(
                        "Punto de venta",
                        size=32,
                        weight=ft.FontWeight.BOLD,
                        color="#1E293B"
                    ),
                    ft.Text(
                        "StockManager | Nueva venta",
                        color="#64748B"
                    ),
                    ft.Row(
                        controls=[
                            ft.Button(
                                content="Regresar",
                                icon=ft.Icons.ARROW_BACK,
                                on_click=lambda e: (
                                    self.regresar_menu()
                                )
                            ),
                            ft.Button(
                                content="Actualizar productos",
                                icon=ft.Icons.REFRESH,
                                on_click=lambda e: (
                                    self.cargar_productos()
                                )
                            )
                        ],
                        wrap=True
                    ),
                    ft.Divider(),
                    self.mensaje,
                    ft.ResponsiveRow(
                        controls=[
                            panel_productos,
                            panel_carrito
                        ],
                        spacing=15,
                        run_spacing=15
                    )
                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.cargar_productos()

        self.actualizar_carrito()

    def mostrar_mensaje(self, mensaje, error=False):

        self.mensaje.value = mensaje

        self.mensaje.color = (
            "#DC2626"
            if error
            else "#059669"
        )

        self.page.update()

    def regresar_menu(self):

        if self.procesando:
            return

        if not self.venta.carrito_vacio():

            self.mostrar_mensaje(
                "Vacía el carrito antes de regresar.",
                error=True
            )

            return

        self.regresar()

    def cargar_productos(self):

        if self.procesando:
            return

        try:

            self.productos = (
                self.servicio.listar_productos_disponibles()
            )

            self.filtrar_productos()

        except Exception as error:

            self.mostrar_mensaje(
                str(error),
                error=True
            )

    def filtrar_productos(self, e=None):

        texto = (
            self.buscador.value or ""
        ).strip().lower()

        self.lista_productos.controls.clear()

        for producto in self.productos:

            coincide = (
                texto in str(producto.codigo).lower()
                or texto in producto.nombre.lower()
                or texto in producto.categoria.lower()
            )

            if coincide:

                self.lista_productos.controls.append(
                    self.crear_tarjeta_producto(producto)
                )

        if not self.lista_productos.controls:

            self.lista_productos.controls.append(
                ft.Text(
                    "No se encontraron productos disponibles."
                )
            )

        self.page.update()

    def crear_tarjeta_producto(self, producto):

        detalle = self.venta.buscar_detalle(
            producto.codigo
        )

        cantidad_carrito = (
            detalle.cantidad
            if detalle is not None
            else 0
        )

        disponibles = max(
            0,
            producto.stock - cantidad_carrito
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(
                        ft.Icons.INVENTORY_2,
                        size=35,
                        color="#2563EB"
                    ),
                    ft.Text(
                        producto.nombre,
                        size=18,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Text(
                        f"Código: {producto.codigo}",
                        size=12,
                        color="#64748B"
                    ),
                    ft.Text(
                        producto.categoria,
                        size=12,
                        color="#64748B"
                    ),
                    ft.Text(
                        f"${producto.precio:,.2f}",
                        size=25,
                        weight=ft.FontWeight.BOLD,
                        color="#059669"
                    ),
                    ft.Text(
                        f"Disponibles: {disponibles}"
                    ),
                    ft.Button(
                        content="Agregar",
                        icon=ft.Icons.ADD,
                        bgcolor="#2563EB",
                        color="#FFFFFF",
                        disabled=(
                            disponibles <= 0
                            or self.procesando
                        ),
                        on_click=lambda e: (
                            self.agregar_producto(producto)
                        )
                    )
                ],
                spacing=8
            ),
            bgcolor="#F1F5F9",
            padding=15,
            border_radius=12,
            col={
                "xs": 12,
                "sm": 6
            }
        )

    def agregar_producto(self, producto):

        if self.procesando:
            return

        try:

            self.venta.agregar_producto(
                producto,
                1
            )

            self.mensaje.value = ""

            self.actualizar_carrito()

            self.filtrar_productos()

        except Exception as error:

            self.mostrar_mensaje(
                str(error),
                error=True
            )

    def actualizar_carrito(self):

        self.lista_carrito.controls.clear()

        detalles = self.venta.obtener_detalles()

        if not detalles:

            self.lista_carrito.controls.append(
                ft.Column(
                    controls=[
                        ft.Icon(
                            ft.Icons.SHOPPING_CART,
                            size=50,
                            color="#94A3B8"
                        ),
                        ft.Text(
                            "El carrito está vacío",
                            color="#64748B"
                        )
                    ],
                    horizontal_alignment=(
                        ft.CrossAxisAlignment.CENTER
                    )
                )
            )

        else:

            for detalle in detalles:

                self.lista_carrito.controls.append(
                    self.crear_detalle_carrito(detalle)
                )

        self.texto_unidades.value = (
            f"{self.venta.total_unidades()} unidades"
        )

        self.actualizar_totales()

    def crear_detalle_carrito(self, detalle):

        codigo = detalle.producto.codigo

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        detalle.producto.nombre,
                        weight=ft.FontWeight.BOLD,
                        size=16
                    ),
                    ft.Text(
                        f"${detalle.precio_unitario:,.2f} por unidad",
                        color="#64748B"
                    ),
                    ft.Row(
                        controls=[
                            ft.IconButton(
                                icon=ft.Icons.REMOVE,
                                on_click=lambda e: (
                                    self.cambiar_cantidad(
                                        codigo,
                                        -1
                                    )
                                )
                            ),
                            ft.Text(
                                str(detalle.cantidad),
                                size=18,
                                weight=ft.FontWeight.BOLD
                            ),
                            ft.IconButton(
                                icon=ft.Icons.ADD,
                                on_click=lambda e: (
                                    self.cambiar_cantidad(
                                        codigo,
                                        1
                                    )
                                )
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE_OUTLINE,
                                icon_color="#DC2626",
                                on_click=lambda e: (
                                    self.eliminar_producto(
                                        codigo
                                    )
                                )
                            )
                        ],
                        wrap=True
                    ),
                    ft.Text(
                        f"Importe: ${detalle.calcular_subtotal():,.2f}",
                        weight=ft.FontWeight.BOLD,
                        color="#059669"
                    )
                ],
                spacing=5
            ),
            bgcolor="#F1F5F9",
            padding=12,
            border_radius=10
        )

    def cambiar_cantidad(self, codigo, cambio):

        if self.procesando:
            return

        try:

            detalle = self.venta.buscar_detalle(codigo)

            if detalle is None:
                return

            nueva_cantidad = (
                detalle.cantidad + cambio
            )

            self.venta.actualizar_cantidad(
                codigo,
                nueva_cantidad
            )

            self.mensaje.value = ""

            self.actualizar_carrito()

            self.filtrar_productos()

        except Exception as error:

            self.mostrar_mensaje(
                str(error),
                error=True
            )

    def eliminar_producto(self, codigo):

        if self.procesando:
            return

        try:

            self.venta.eliminar_producto(codigo)

            self.actualizar_carrito()

            self.filtrar_productos()

        except Exception as error:

            self.mostrar_mensaje(
                str(error),
                error=True
            )

    def vaciar_carrito(self, e=None):

        if self.procesando:
            return

        self.venta.vaciar_carrito()

        self.descuento.value = "0"

        self.efectivo.value = ""

        self.mensaje.value = ""

        self.actualizar_carrito()

        self.filtrar_productos()

    def cambiar_metodo_pago(self, e=None):

        if self.procesando:
            return

        self.efectivo.visible = (
            self.metodo_pago.value == "Efectivo"
        )

        self.efectivo.value = ""

        self.actualizar_totales()

    def actualizar_totales(self, e=None):

        if self.procesando:
            return

        self.boton_registrar.disabled = True

        self.texto_subtotal.value = (
            f"${self.venta.calcular_subtotal():,.2f}"
        )

        self.texto_cambio.value = "$0.00"

        self.descuento.error_text = None

        self.efectivo.error_text = None

        try:

            if self.es_administrador:

                descuento = (
                    self.descuento.value or "0"
                )

                self.servicio.aplicar_descuento(
                    self.venta,
                    descuento
                )

            else:

                self.venta.aplicar_descuento("0")

        except Exception as error:

            self.descuento.error_text = str(error)

            self.texto_total.value = "--"

            self.page.update()
            return

        self.texto_total.value = (
            f"${self.venta.calcular_total():,.2f}"
        )

        try:

            self.venta.establecer_metodo_pago(
                self.metodo_pago.value or "Efectivo"
            )

            if self.venta.carrito_vacio():

                self.page.update()
                return

            if self.venta.metodo_pago == "Efectivo":

                efectivo = (
                    self.efectivo.value or "0"
                )

                self.venta.establecer_efectivo(
                    efectivo
                )

                cambio = self.venta.calcular_cambio()

                self.texto_cambio.value = (
                    f"${cambio:,.2f}"
                )

            self.venta.validar_venta()

            self.boton_registrar.disabled = False

        except Exception as error:

            self.efectivo.error_text = str(error)

        self.page.update()

    def registrar_venta(self, e):

        if self.procesando:
            return

        if self.boton_registrar.disabled:
            return

        self.procesando = True

        self.boton_registrar.disabled = True

        self.boton_registrar.content = "Procesando..."

        self.page.update()

        try:

            resultado = self.servicio.registrar_venta(
                self.venta
            )

        except Exception as error:

            self.procesando = False

            self.boton_registrar.content = (
                "Registrar venta"
            )

            self.mostrar_mensaje(
                f"No se pudo confirmar la venta: {error}. "
                "Verifica si quedó registrada antes de reintentar.",
                error=True
            )

            self.actualizar_totales()

            return

        self.procesando = False

        self.mostrar_ticket(resultado)

    def mostrar_ticket(self, resultado):

        self.page.clean()

        try:

            ticket = self.servicio.generar_ticket(
                resultado
            )

        except Exception:

            ticket = (
                "Venta registrada correctamente.\n"
                f"Folio: {resultado['venta_id']}"
            )

        self.page.add(
            ft.Column(
                controls=[
                    ft.Icon(
                        ft.Icons.CHECK_CIRCLE,
                        size=80,
                        color="#059669"
                    ),
                    ft.Text(
                        "Venta registrada correctamente",
                        size=28,
                        weight=ft.FontWeight.BOLD,
                        color="#059669"
                    ),
                    ft.Container(
                        content=ft.Text(
                            ticket,
                            size=16,
                            font_family="Consolas",
                            selectable=True,
                            color="#1E293B"
                        ),
                        bgcolor="#FFFFFF",
                        padding=25,
                        border_radius=15,
                        width=450
                    ),
                    ft.Row(
                        controls=[
                            ft.Button(
                                content="Nueva venta",
                                icon=ft.Icons.ADD,
                                bgcolor="#2563EB",
                                color="#FFFFFF",
                                on_click=lambda e: (
                                    self.nueva_venta()
                                )
                            ),
                            ft.Button(
                                content="Menú principal",
                                icon=ft.Icons.HOME,
                                on_click=lambda e: (
                                    self.regresar()
                                )
                            )
                        ],
                        alignment=(
                            ft.MainAxisAlignment.CENTER
                        ),
                        wrap=True
                    )
                ],
                horizontal_alignment=(
                    ft.CrossAxisAlignment.CENTER
                ),
                scroll=ft.ScrollMode.AUTO,
                spacing=20,
                expand=True
            )
        )

        self.page.update()

    def nueva_venta(self):

        self.venta = self.servicio.crear_venta()

        self.mostrar()