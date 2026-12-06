import flet as ft

from decimal import Decimal
from modelos.venta import Venta
from servicios.historial import ServicioHistorial


class InterfazHistorial:

    def __init__(self, page, autenticacion, regresar):

        self.page = page
        self.autenticacion = autenticacion
        self.regresar = regresar

        self.servicio = ServicioHistorial(
            autenticacion
        )

        self.ventas = []

    def mostrar(self):

        self.page.clean()

        self.page.horizontal_alignment = (
            ft.CrossAxisAlignment.STRETCH
        )

        self.page.vertical_alignment = (
            ft.MainAxisAlignment.START
        )

        self.mensaje = ft.Text(
            "",
            color="#DC2626",
            size=14
        )

        self.buscador = ft.TextField(
            label="Buscar por folio",
            prefix_icon=ft.Icons.SEARCH,
            width=250,
            on_submit=self.cargar_ventas
        )

        self.metodo_pago = ft.Dropdown(
            label="Método de pago",
            value="Todos",
            width=250,
            options=[
                ft.DropdownOption(key="Todos")
            ] + [
                ft.DropdownOption(key=metodo)
                for metodo in Venta.METODOS_PAGO
            ],
            on_select=self.cargar_ventas
        )

        self.fecha_inicio = ft.TextField(
            label="Fecha inicial",
            hint_text="AAAA-MM-DD",
            width=200
        )

        self.fecha_fin = ft.TextField(
            label="Fecha final",
            hint_text="AAAA-MM-DD",
            width=200
        )

        self.texto_ventas = ft.Text(
            "0",
            size=32,
            weight=ft.FontWeight.BOLD,
            color="#2563EB"
        )

        self.texto_total = ft.Text(
            "$0.00",
            size=32,
            weight=ft.FontWeight.BOLD,
            color="#059669"
        )

        self.texto_descuentos = ft.Text(
            "$0.00",
            size=32,
            weight=ft.FontWeight.BOLD,
            color="#EA580C"
        )

        self.lista_ventas = ft.ResponsiveRow(
            controls=[],
            spacing=15,
            run_spacing=15
        )

        self.resultados = ft.Text(
            "Ventas encontradas: 0",
            color="#64748B"
        )

        encabezado = ft.Column(
            controls=[
                ft.Text(
                    "Historial de ventas",
                    size=32,
                    weight=ft.FontWeight.BOLD,
                    color="#1E293B"
                ),
                ft.Text(
                    "StockManager | Consulta de operaciones",
                    color="#64748B"
                ),
                ft.Row(
                    controls=[
                        ft.Button(
                            content="Regresar",
                            icon=ft.Icons.ARROW_BACK,
                            on_click=lambda e: self.regresar()
                        ),
                        ft.Button(
                            content="Actualizar",
                            icon=ft.Icons.REFRESH,
                            on_click=self.cargar_ventas
                        )
                    ],
                    wrap=True
                )
            ]
        )

        indicadores = ft.ResponsiveRow(
            controls=[
                self.crear_indicador(
                    "Ventas completadas",
                    self.texto_ventas,
                    ft.Icons.RECEIPT_LONG,
                    "#2563EB"
                ),
                self.crear_indicador(
                    "Total vendido",
                    self.texto_total,
                    ft.Icons.PAYMENTS,
                    "#059669"
                ),
                self.crear_indicador(
                    "Descuentos aplicados",
                    self.texto_descuentos,
                    ft.Icons.LOCAL_OFFER,
                    "#EA580C"
                )
            ],
            spacing=15,
            run_spacing=15
        )

        filtros = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "Filtros de búsqueda",
                        size=20,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Row(
                        controls=[
                            self.buscador,
                            self.metodo_pago,
                            self.fecha_inicio,
                            self.fecha_fin
                        ],
                        wrap=True,
                        spacing=15
                    ),
                    ft.Row(
                        controls=[
                            ft.Button(
                                content="Buscar",
                                icon=ft.Icons.SEARCH,
                                bgcolor="#2563EB",
                                color="#FFFFFF",
                                on_click=self.cargar_ventas
                            ),
                            ft.Button(
                                content="Limpiar filtros",
                                icon=ft.Icons.CLEAR,
                                on_click=self.limpiar_filtros
                            )
                        ],
                        wrap=True
                    )
                ],
                spacing=15
            ),
            bgcolor="#FFFFFF",
            padding=20,
            border_radius=15
        )

        self.page.add(
            ft.Column(
                controls=[
                    encabezado,
                    ft.Divider(),
                    self.mensaje,
                    indicadores,
                    filtros,
                    self.resultados,
                    self.lista_ventas
                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.cargar_ventas()

    def crear_indicador(
        self,
        titulo,
        valor,
        icono,
        color
    ):

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(
                        icono,
                        size=35,
                        color=color
                    ),
                    ft.Text(
                        titulo,
                        color="#64748B",
                        size=14
                    ),
                    valor
                ],
                spacing=10
            ),
            bgcolor="#FFFFFF",
            border_radius=15,
            padding=20,
            col={
                "xs": 12,
                "sm": 6,
                "lg": 4
            }
        )

    def cargar_ventas(self, e=None):

        self.mensaje.value = ""

        try:

            self.ventas = self.servicio.listar_ventas(
                folio=(
                    self.buscador.value or ""
                ).strip(),

                metodo_pago=self.metodo_pago.value,

                fecha_inicio=(
                    self.fecha_inicio.value or ""
                ).strip(),

                fecha_fin=(
                    self.fecha_fin.value or ""
                ).strip()
            )

            self.actualizar_indicadores()

            self.mostrar_ventas()

        except Exception as error:

            self.ventas = []

            self.actualizar_indicadores()

            self.lista_ventas.controls.clear()

            self.resultados.value = (
                "No se pudo completar la consulta."
            )

            self.mensaje.value = str(error)

        self.page.update()

    def actualizar_indicadores(self):

        resumen = self.servicio.obtener_resumen(
            self.ventas
        )

        self.texto_ventas.value = str(
            resumen["ventas_completadas"]
        )

        self.texto_total.value = (
            f"${resumen['total_vendido']:,.2f}"
        )

        self.texto_descuentos.value = (
            f"${resumen['total_descuentos']:,.2f}"
        )

    def mostrar_ventas(self):

        self.lista_ventas.controls.clear()

        self.resultados.value = (
            f"Ventas encontradas: {len(self.ventas)}"
        )

        if not self.ventas:

            self.lista_ventas.controls.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.RECEIPT_LONG,
                                size=60,
                                color="#94A3B8"
                            ),
                            ft.Text(
                                "No se encontraron ventas.",
                                size=18,
                                color="#64748B"
                            )
                        ],
                        horizontal_alignment=(
                            ft.CrossAxisAlignment.CENTER
                        )
                    ),
                    padding=30,
                    col={"xs": 12}
                )
            )

            return

        for venta in self.ventas:

            self.lista_ventas.controls.append(
                self.crear_tarjeta_venta(venta)
            )

    def crear_tarjeta_venta(self, venta):

        venta_id = venta["id"]

        estado = venta.get("estado") or "Sin estado"

        color_estado = (
            "#059669"
            if estado == "Completada"
            else "#DC2626"
        )

        total = Decimal(
            str(venta["total"])
        )

        subtotal = Decimal(
            str(venta["subtotal"])
        )

        descuento = Decimal(
            str(venta.get("descuento") or 0)
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.RECEIPT_LONG,
                                size=35,
                                color="#2563EB"
                            ),
                            ft.Text(
                                f"Venta #{venta_id}",
                                size=23,
                                weight=ft.FontWeight.BOLD
                            )
                        ]
                    ),
                    ft.Text(
                        estado,
                        color=color_estado,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Text(
                        self.servicio.formatear_fecha(
                            venta.get("fecha")
                        ),
                        color="#64748B"
                    ),
                    ft.Divider(),
                    ft.Text(
                        f"Método de pago: "
                        f"{venta['metodo_pago']}"
                    ),
                    ft.Text(
                        f"Subtotal: ${subtotal:,.2f}"
                    ),
                    ft.Text(
                        f"Descuento: ${descuento:,.2f}"
                    ),
                    ft.Text(
                        "Total de venta",
                        color="#64748B"
                    ),
                    ft.Text(
                        f"${total:,.2f}",
                        size=30,
                        color="#059669",
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Divider(),
                    ft.Row(
                        controls=[
                            ft.Button(
                                content="Ver detalles",
                                icon=ft.Icons.VISIBILITY,
                                bgcolor="#2563EB",
                                color="#FFFFFF",
                                on_click=lambda e: (
                                    self.ver_detalles(venta_id)
                                )
                            ),
                            ft.Button(
                                content="Ver ticket",
                                icon=ft.Icons.RECEIPT_LONG,
                                on_click=lambda e: (
                                    self.ver_ticket(venta_id)
                                )
                            )
                        ],
                        wrap=True
                    )
                ],
                spacing=10
            ),
            bgcolor="#FFFFFF",
            padding=20,
            border_radius=15,
            col={
                "xs": 12,
                "sm": 6,
                "lg": 4
            }
        )

    def limpiar_filtros(self, e=None):

        self.buscador.value = ""

        self.metodo_pago.value = "Todos"

        self.fecha_inicio.value = ""

        self.fecha_fin.value = ""

        self.cargar_ventas()

    def ver_detalles(self, venta_id):

        try:

            venta = self.servicio.obtener_venta(
                venta_id
            )

            detalles = self.servicio.obtener_detalles(
                venta_id
            )

            vendedor = (
                self.servicio.obtener_nombre_vendedor(
                    venta.get("vendedor_id")
                )
            )

        except Exception as error:

            self.mensaje.value = str(error)

            self.page.update()

            return

        self.page.clean()

        tarjetas = []

        for detalle in detalles:

            precio = Decimal(
                str(detalle["precio_unitario"])
            )

            subtotal = Decimal(
                str(detalle["subtotal"])
            )

            tarjetas.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                detalle["nombre_producto"],
                                size=20,
                                weight=ft.FontWeight.BOLD
                            ),
                            ft.Text(
                                f"Código: "
                                f"{detalle['producto_codigo']}"
                            ),
                            ft.Text(
                                f"Cantidad: "
                                f"{detalle['cantidad']}"
                            ),
                            ft.Text(
                                f"Precio unitario: "
                                f"${precio:,.2f}"
                            ),
                            ft.Text(
                                f"Importe: ${subtotal:,.2f}",
                                size=20,
                                color="#059669",
                                weight=ft.FontWeight.BOLD
                            )
                        ],
                        spacing=8
                    ),
                    bgcolor="#FFFFFF",
                    padding=20,
                    border_radius=15,
                    col={
                        "xs": 12,
                        "sm": 6,
                        "lg": 4
                    }
                )
            )

        total = Decimal(
            str(venta["total"])
        )

        subtotal = Decimal(
            str(venta["subtotal"])
        )

        descuento = Decimal(
            str(venta.get("descuento") or 0)
        )

        unidades = sum(
            detalle["cantidad"]
            for detalle in detalles
        )

        self.page.add(
            ft.Column(
                controls=[
                    ft.Text(
                        f"Detalles de venta #{venta_id}",
                        size=30,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Row(
                        controls=[
                            ft.Button(
                                content="Regresar al historial",
                                icon=ft.Icons.ARROW_BACK,
                                on_click=lambda e: self.mostrar()
                            ),
                            ft.Button(
                                content="Ver ticket",
                                icon=ft.Icons.RECEIPT_LONG,
                                on_click=lambda e: (
                                    self.ver_ticket(venta_id)
                                )
                            )
                        ],
                        wrap=True
                    ),
                    ft.Divider(),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text(
                                    f"Vendedor: {vendedor}",
                                    size=18
                                ),
                                ft.Text(
                                    "Fecha: " +
                                    self.servicio.formatear_fecha(
                                        venta.get("fecha")
                                    )
                                ),
                                ft.Text(
                                    f"Método de pago: "
                                    f"{venta['metodo_pago']}"
                                ),
                                ft.Text(
                                    f"Estado: {venta['estado']}"
                                ),
                                ft.Text(
                                    f"Unidades vendidas: "
                                    f"{unidades}"
                                )
                            ],
                            spacing=10
                        ),
                        bgcolor="#FFFFFF",
                        padding=20,
                        border_radius=15
                    ),
                    ft.Text(
                        "Productos vendidos",
                        size=23,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.ResponsiveRow(
                        controls=tarjetas,
                        spacing=15,
                        run_spacing=15
                    ),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text(
                                    f"Subtotal: "
                                    f"${subtotal:,.2f}",
                                    size=18
                                ),
                                ft.Text(
                                    f"Descuento: "
                                    f"${descuento:,.2f}",
                                    size=18
                                ),
                                ft.Divider(),
                                ft.Text(
                                    f"TOTAL: ${total:,.2f}",
                                    size=30,
                                    color="#059669",
                                    weight=ft.FontWeight.BOLD
                                )
                            ]
                        ),
                        bgcolor="#FFFFFF",
                        padding=20,
                        border_radius=15
                    )
                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.page.update()

    def ver_ticket(self, venta_id):

        try:

            ticket = self.servicio.generar_ticket(
                venta_id
            )

        except Exception as error:

            self.mostrar()

            self.mensaje.value = str(error)

            self.page.update()

            return

        self.page.clean()

        self.page.add(
            ft.Column(
                controls=[
                    ft.Icon(
                        ft.Icons.RECEIPT_LONG,
                        size=60,
                        color="#2563EB"
                    ),
                    ft.Text(
                        f"Ticket de venta #{venta_id}",
                        size=28,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Container(
                        content=ft.Text(
                            ticket,
                            font_family="Consolas",
                            size=16,
                            selectable=True,
                            color="#1E293B"
                        ),
                        bgcolor="#FFFFFF",
                        padding=25,
                        border_radius=15,
                        width=500
                    ),
                    ft.Row(
                        controls=[
                            ft.Button(
                                content="Regresar al historial",
                                icon=ft.Icons.ARROW_BACK,
                                on_click=lambda e: self.mostrar()
                            ),
                            ft.Button(
                                content="Ver detalles",
                                icon=ft.Icons.VISIBILITY,
                                on_click=lambda e: (
                                    self.ver_detalles(venta_id)
                                )
                            ),
                            ft.Button(
                                content="Menú principal",
                                icon=ft.Icons.HOME,
                                on_click=lambda e: self.regresar()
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