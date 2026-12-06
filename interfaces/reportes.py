import flet as ft

from datetime import date
from servicios.reportes import ServicioReportes


class InterfazReportes:

    def __init__(self, page, autenticacion, regresar):

        self.page = page
        self.autenticacion = autenticacion
        self.regresar = regresar

        self.servicio = ServicioReportes(autenticacion)

        self.fecha_inicio = ft.TextField(
            label="Fecha inicial",
            hint_text="AAAA-MM-DD",
            col={"xs": 12, "md": 6}
        )

        self.fecha_fin = ft.TextField(
            label="Fecha final",
            hint_text="AAAA-MM-DD",
            col={"xs": 12, "md": 6}
        )

        self.mensaje = ft.Text(
            "",
            color="#DC2626"
        )

        self.periodo = ft.Text(
            "Reporte general",
            size=16,
            color="#64748B"
        )

        self.indicadores = ft.ResponsiveRow(
            controls=[],
            spacing=15,
            run_spacing=15
        )

        self.contenido = ft.Column(
            controls=[],
            spacing=20
        )

    # =====================================
    # INTERFAZ PRINCIPAL
    # =====================================

    def mostrar(self):

        self.page.clean()

        self.page.horizontal_alignment = (
            ft.CrossAxisAlignment.STRETCH
        )

        self.page.vertical_alignment = (
            ft.MainAxisAlignment.START
        )

        encabezado = ft.Row(
            controls=[
                ft.Text(
                    "Reportes y estadísticas",
                    size=28,
                    weight=ft.FontWeight.BOLD,
                    color="#1E293B"
                ),
                ft.Button(
                    content="Regresar",
                    icon=ft.Icons.ARROW_BACK,
                    on_click=lambda e: self.regresar()
                )
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        )

        filtros_rapidos = ft.Row(
            controls=[
                ft.Button(
                    content="Hoy",
                    on_click=lambda e: (
                        self.seleccionar_periodo("hoy")
                    )
                ),
                ft.Button(
                    content="Este mes",
                    on_click=lambda e: (
                        self.seleccionar_periodo("mes")
                    )
                ),
                ft.Button(
                    content="Este año",
                    on_click=lambda e: (
                        self.seleccionar_periodo("anio")
                    )
                ),
                ft.Button(
                    content="General",
                    on_click=lambda e: (
                        self.seleccionar_periodo("general")
                    )
                )
            ],
            wrap=True
        )

        filtros_personalizados = ft.Container(
            padding=20,
            border_radius=15,
            bgcolor="#FFFFFF",
            content=ft.Column(
                controls=[
                    ft.Text(
                        "Filtrar por fechas",
                        size=18,
                        weight=ft.FontWeight.BOLD,
                        color="#1E293B"
                    ),
                    ft.ResponsiveRow(
                        controls=[
                            self.fecha_inicio,
                            self.fecha_fin
                        ]
                    ),
                    ft.Button(
                        content="Consultar reporte",
                        bgcolor="#2563EB",
                        color="#FFFFFF",
                        on_click=lambda e: (
                            self.cargar_reportes()
                        )
                    )
                ],
                spacing=12
            )
        )

        self.page.add(
            ft.Column(
                controls=[
                    encabezado,

                    ft.Text(
                        "Panel financiero de StockManager",
                        color="#64748B"
                    ),

                    ft.Divider(),

                    filtros_rapidos,

                    filtros_personalizados,

                    self.mensaje,

                    self.periodo,

                    self.indicadores,

                    self.contenido
                ],
                spacing=15,
                expand=True,
                scroll=ft.ScrollMode.AUTO
            )
        )

        self.page.update()

        self.cargar_reportes()

    # =====================================
    # FILTROS POR PERIODOS
    # =====================================

    def seleccionar_periodo(self, periodo):

        hoy = date.today()

        if periodo == "hoy":

            self.fecha_inicio.value = hoy.isoformat()
            self.fecha_fin.value = hoy.isoformat()

        elif periodo == "mes":

            self.fecha_inicio.value = (
                hoy.replace(day=1).isoformat()
            )

            self.fecha_fin.value = hoy.isoformat()

        elif periodo == "anio":

            self.fecha_inicio.value = (
                hoy.replace(
                    month=1,
                    day=1
                ).isoformat()
            )

            self.fecha_fin.value = hoy.isoformat()

        else:

            self.fecha_inicio.value = ""
            self.fecha_fin.value = ""

        self.cargar_reportes()

    # =====================================
    # CONSULTAR REPORTES
    # =====================================

    def cargar_reportes(self):

        try:

            self.mensaje.value = ""

            inicio = (
                self.fecha_inicio.value or ""
            ).strip()

            fin = (
                self.fecha_fin.value or ""
            ).strip()

            reporte = self.servicio.obtener_reportes(
                inicio or None,
                fin or None
            )

            if inicio or fin:

                self.periodo.value = (
                    f"Periodo: "
                    f"{inicio or 'Inicio'} "
                    f"al {fin or 'Actualidad'}"
                )

            else:

                self.periodo.value = "Reporte general"

            self.mostrar_indicadores(reporte)

            self.contenido.controls = [
                self.grafica_financiera(reporte),
                self.grafica_productos(reporte),
                self.grafica_ventas_diarias(reporte),
                self.grafica_metodos_pago(reporte),
                self.tabla_productos(reporte)
            ]

        except Exception as error:

            self.mensaje.value = (
                f"Error al consultar reportes: {error}"
            )

            self.indicadores.controls = []
            self.contenido.controls = []

            print(
                f"Error en Reportes: {error}"
            )

        self.page.update()

    # =====================================
    # TARJETAS DE INDICADORES
    # =====================================

    def tarjeta_indicador(
        self,
        titulo,
        valor,
        color,
        descripcion=""
    ):

        return ft.Container(
            col={
                "xs": 12,
                "sm": 6,
                "lg": 3
            },
            padding=20,
            border_radius=15,
            bgcolor="#FFFFFF",
            content=ft.Column(
                controls=[
                    ft.Text(
                        titulo,
                        size=14,
                        color="#475569"
                    ),
                    ft.Text(
                        str(valor),
                        size=28,
                        weight=ft.FontWeight.BOLD,
                        color=color
                    ),
                    ft.Text(
                        descripcion,
                        size=12,
                        color="#64748B"
                    )
                ],
                spacing=8
            )
        )

    def mostrar_indicadores(self, reporte):

        moneda = self.servicio.formatear_moneda

        porcentaje = (
            self.servicio.formatear_porcentaje
        )

        color_ganancia = (
            "#16A34A"
            if reporte["ganancia_bruta"] >= 0
            else "#DC2626"
        )

        self.indicadores.controls = [

            self.tarjeta_indicador(
                "Ingresos",
                moneda(reporte["ingresos"]),
                "#16A34A",
                "Total de ventas"
            ),

            self.tarjeta_indicador(
                "Costos",
                moneda(reporte["costos"]),
                "#EA580C",
                "Costo de mercancía vendida"
            ),

            self.tarjeta_indicador(
                "Ganancia bruta",
                moneda(reporte["ganancia_bruta"]),
                color_ganancia,
                "Ingresos menos costos"
            ),

            self.tarjeta_indicador(
                "Margen bruto",
                porcentaje(reporte["margen_bruto"]),
                "#7C3AED",
                "Rentabilidad de ventas"
            ),

            self.tarjeta_indicador(
                "Ventas realizadas",
                reporte["total_ventas"],
                "#2563EB",
                "Ventas completadas"
            ),

            self.tarjeta_indicador(
                "Unidades vendidas",
                reporte["unidades_vendidas"],
                "#0891B2",
                "Cantidad de productos"
            ),

            self.tarjeta_indicador(
                "Ticket promedio",
                moneda(reporte["ticket_promedio"]),
                "#16A34A",
                "Importe promedio por venta"
            ),

            self.tarjeta_indicador(
                "Descuentos",
                moneda(reporte["descuentos"]),
                "#EA580C",
                "Descuentos aplicados"
            )

        ]

    # =====================================
    # CONTENEDORES DE GRÁFICAS
    # =====================================

    def contenedor_seccion(
        self,
        titulo,
        controles
    ):

        return ft.Container(
            padding=20,
            border_radius=15,
            bgcolor="#FFFFFF",
            content=ft.Column(
                controls=[
                    ft.Text(
                        titulo,
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color="#1E293B"
                    ),
                    ft.Divider(),
                    *controles
                ],
                spacing=15
            )
        )

    # =====================================
    # BARRAS HORIZONTALES
    # =====================================

    def barra_horizontal(
        self,
        nombre,
        valor,
        maximo,
        color,
        etiqueta
    ):

        proporcion = (
            abs(float(valor)) / float(maximo)
            if maximo > 0
            else 0
        )

        proporcion = min(
            max(proporcion, 0),
            1
        )

        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(
                            nombre,
                            color="#334155",
                            expand=True
                        ),
                        ft.Text(
                            etiqueta,
                            color="#1E293B",
                            weight=ft.FontWeight.BOLD
                        )
                    ]
                ),

                ft.ProgressBar(
                    value=proporcion,
                    color=color,
                    bgcolor="#CBD5E1",
                    height=14
                )
            ],
            spacing=8
        )

    # =====================================
    # GRÁFICA FINANCIERA
    # =====================================

    def grafica_financiera(self, reporte):

        moneda = self.servicio.formatear_moneda

        datos = [
            (
                "Ingresos",
                reporte["ingresos"],
                "#16A34A"
            ),
            (
                "Costos",
                reporte["costos"],
                "#EA580C"
            ),
            (
                "Ganancia bruta",
                reporte["ganancia_bruta"],
                "#2563EB"
                if reporte["ganancia_bruta"] >= 0
                else "#DC2626"
            )
        ]

        maximo = max(
            [abs(valor) for _, valor, _ in datos],
            default=1
        )

        controles = [
            self.barra_horizontal(
                nombre,
                valor,
                maximo,
                color,
                moneda(valor)
            )
            for nombre, valor, color in datos
        ]

        return self.contenedor_seccion(
            "Resumen financiero",
            controles
        )

    # =====================================
    # PRODUCTOS MÁS VENDIDOS
    # =====================================

    def grafica_productos(self, reporte):

        productos = (
            reporte["productos_mas_vendidos"][:10]
        )

        if not productos:

            return self.contenedor_seccion(
                "Productos más vendidos",
                [
                    ft.Text(
                        "No hay productos vendidos.",
                        color="#64748B"
                    )
                ]
            )

        maximo = max(
            producto["unidades"]
            for producto in productos
        )

        controles = []

        for producto in productos:

            controles.append(
                self.barra_horizontal(
                    producto["nombre"],
                    producto["unidades"],
                    maximo,
                    "#2563EB",
                    f'{producto["unidades"]} unidades'
                )
            )

        return self.contenedor_seccion(
            "Productos más vendidos",
            controles
        )

    # =====================================
    # VENTAS POR DÍA
    # =====================================

    def grafica_ventas_diarias(self, reporte):

        ventas = reporte["ventas_diarias"]

        if not ventas:

            return self.contenedor_seccion(
                "Ventas por día",
                [
                    ft.Text(
                        "No hay ventas en este periodo.",
                        color="#64748B"
                    )
                ]
            )

        maximo = max(
            abs(venta["ingresos"])
            for venta in ventas
        )

        controles = []

        for venta in ventas:

            controles.append(
                self.barra_horizontal(
                    self.servicio.formatear_fecha(
                        venta["dia"]
                    ),
                    venta["ingresos"],
                    maximo,
                    "#0891B2",
                    self.servicio.formatear_moneda(
                        venta["ingresos"]
                    )
                )
            )

        return self.contenedor_seccion(
            "Ventas por día",
            controles
        )

    # =====================================
    # MÉTODOS DE PAGO
    # =====================================

    def grafica_metodos_pago(self, reporte):

        metodos = reporte["metodos_pago"]

        if not metodos:

            return self.contenedor_seccion(
                "Métodos de pago",
                [
                    ft.Text(
                        "No hay pagos registrados.",
                        color="#64748B"
                    )
                ]
            )

        total = reporte["ingresos"]

        colores = [
            "#16A34A",
            "#2563EB",
            "#7C3AED",
            "#EA580C"
        ]

        controles = []

        for indice, metodo in enumerate(metodos):

            importe = metodo["importe"]

            porcentaje = (
                importe / total * 100
                if total > 0
                else 0
            )

            controles.append(
                self.barra_horizontal(
                    metodo["metodo_pago"],
                    importe,
                    total,
                    colores[indice % len(colores)],
                    (
                        f"{self.servicio.formatear_moneda(importe)}"
                        f" ({porcentaje:.1f}%)"
                    )
                )
            )

        return self.contenedor_seccion(
            "Métodos de pago",
            controles
        )

    # =====================================
    # TABLA DE PRODUCTOS VENDIDOS
    # =====================================

    def tabla_productos(self, reporte):

        moneda = self.servicio.formatear_moneda

        productos = reporte["productos_mas_vendidos"]

        if not productos:

            return self.contenedor_seccion(
                "Detalle de productos vendidos",
                [
                    ft.Text(
                        "No hay información disponible.",
                        color="#64748B"
                    )
                ]
            )

        encabezados = [
            "Código",
            "Producto",
            "Unidades",
            "Importe bruto",
            "Costo",
            "Ganancia antes de descuentos"
        ]

        columnas = [
            ft.DataColumn(
                ft.Text(
                    encabezado,
                    color="#1E293B",
                    weight=ft.FontWeight.BOLD
                )
            )
            for encabezado in encabezados
        ]

        filas = []

        for producto in productos:

            ganancia = (
                producto["ganancia_antes_descuentos"]
            )

            color_ganancia = (
                "#16A34A"
                if ganancia >= 0
                else "#DC2626"
            )

            filas.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.Text(
                                str(producto["codigo"]),
                                color="#334155"
                            )
                        ),

                        ft.DataCell(
                            ft.Text(
                                producto["nombre"],
                                color="#334155"
                            )
                        ),

                        ft.DataCell(
                            ft.Text(
                                str(producto["unidades"]),
                                color="#334155"
                            )
                        ),

                        ft.DataCell(
                            ft.Text(
                                moneda(producto["importe"]),
                                color="#334155"
                            )
                        ),

                        ft.DataCell(
                            ft.Text(
                                moneda(producto["costo"]),
                                color="#EA580C"
                            )
                        ),

                        ft.DataCell(
                            ft.Text(
                                moneda(ganancia),
                                color=color_ganancia
                            )
                        )
                    ]
                )
            )

        tabla = ft.DataTable(
            columns=columnas,
            rows=filas
        )

        return self.contenedor_seccion(
            "Detalle de productos vendidos",
            [
                ft.Row(
                    controls=[tabla],
                    scroll=ft.ScrollMode.AUTO
                ),

                ft.Text(
                    "Las ganancias por producto no incluyen "
                    "los descuentos generales de las ventas.",
                    size=12,
                    color="#64748B"
                )
            ]
        )