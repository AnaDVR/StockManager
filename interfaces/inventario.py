import flet as ft

from datetime import date, timedelta
from servicios.inventario import ServicioInventario


class InterfazInventario:

    def __init__(self, page, autenticacion, regresar):

        self.page = page
        self.autenticacion = autenticacion
        self.regresar = regresar

        self.servicio = ServicioInventario(autenticacion)

        self.es_administrador = (
            self.servicio.es_administrador()
        )

        self.productos = []

    def mostrar(self):

        self.page.clean()

        self.page.horizontal_alignment = (
            ft.CrossAxisAlignment.STRETCH
        )

        self.page.vertical_alignment = (
            ft.MainAxisAlignment.START
        )

        self.mensaje = ft.Text("", size=14)

        self.indicadores = ft.ResponsiveRow(
            controls=[],
            spacing=15,
            run_spacing=15
        )

        self.buscador = ft.TextField(
            label="Buscar producto",
            prefix_icon=ft.Icons.SEARCH,
            on_change=self.filtrar_productos
        )

        self.filtro = ft.Dropdown(
            label="Estado del inventario",
            value="Todos",
            options=[
                ft.DropdownOption(key="Todos"),
                ft.DropdownOption(key="Disponible"),
                ft.DropdownOption(key="Stock bajo"),
                ft.DropdownOption(key="Agotado"),
                ft.DropdownOption(key="Caducado"),
                ft.DropdownOption(key="Próximo a caducar")
            ],
            on_select=self.filtrar_productos
        )

        self.lista = ft.ResponsiveRow(
            controls=[],
            spacing=15,
            run_spacing=15
        )

        botones = [
            ft.Button(
                content="Regresar",
                icon=ft.Icons.ARROW_BACK,
                on_click=lambda e: self.regresar()
            ),
            ft.Button(
                content="Actualizar",
                icon=ft.Icons.REFRESH,
                on_click=lambda e: self.cargar_inventario()
            )
        ]

        if self.es_administrador:

            botones.extend([
                ft.Button(
                    content="Entrada",
                    icon=ft.Icons.ADD,
                    bgcolor="#059669",
                    color="#FFFFFF",
                    on_click=lambda e: (
                        self.mostrar_movimiento("Entrada")
                    )
                ),
                ft.Button(
                    content="Salida",
                    icon=ft.Icons.REMOVE,
                    bgcolor="#DC2626",
                    color="#FFFFFF",
                    on_click=lambda e: (
                        self.mostrar_movimiento("Salida")
                    )
                ),
                ft.Button(
                    content="Historial",
                    icon=ft.Icons.HISTORY,
                    bgcolor="#2563EB",
                    color="#FFFFFF",
                    on_click=lambda e: self.mostrar_historial()
                )
            ])

        self.page.add(
            ft.Column(
                controls=[
                    ft.Text(
                        "Inventario",
                        size=32,
                        weight=ft.FontWeight.BOLD,
                        color="#1E293B"
                    ),
                    ft.Text(
                        "Control de existencias y movimientos",
                        color="#64748B"
                    ),
                    ft.Row(
                        controls=botones,
                        wrap=True
                    ),
                    ft.Divider(),
                    self.indicadores,
                    self.buscador,
                    self.filtro,
                    self.mensaje,
                    self.lista
                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.cargar_inventario()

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
                        size=30,
                        color=color
                    ),
                    ft.Text(
                        titulo,
                        color="#64748B"
                    ),
                    ft.Text(
                        str(valor),
                        size=25,
                        weight=ft.FontWeight.BOLD,
                        color=color
                    )
                ],
                horizontal_alignment=(
                    ft.CrossAxisAlignment.CENTER
                )
            ),
            bgcolor="#FFFFFF",
            padding=20,
            border_radius=15,
            col={
                "xs": 12,
                "sm": 6,
                "md": 4,
                "lg": 3
            }
        )

    def cargar_inventario(self):

        try:

            self.productos = (
                self.servicio.listar_productos()
            )

            resumen = self.servicio.obtener_resumen()

            self.indicadores.controls.clear()

            datos = [
                (
                    "Productos",
                    resumen["productos"],
                    ft.Icons.INVENTORY_2,
                    "#2563EB"
                ),
                (
                    "Unidades",
                    resumen["unidades"],
                    ft.Icons.INVENTORY,
                    "#7C3AED"
                ),
                (
                    "Stock bajo",
                    resumen["stock_bajo"],
                    ft.Icons.WARNING,
                    "#EA580C"
                ),
                (
                    "Agotados",
                    resumen["agotados"],
                    ft.Icons.ERROR,
                    "#DC2626"
                ),
                (
                    "Caducados",
                    resumen["caducados"],
                    ft.Icons.EVENT_BUSY,
                    "#DC2626"
                ),
                (
                    "Próximos a caducar",
                    resumen["proximos_a_caducar"],
                    ft.Icons.SCHEDULE,
                    "#D97706"
                )
            ]

            if self.es_administrador:

                datos.extend([
                    (
                        "Valor del inventario",
                        f"${resumen['valor_inventario']:,.2f}",
                        ft.Icons.ATTACH_MONEY,
                        "#059669"
                    ),
                    (
                        "Ganancia potencial",
                        f"${resumen['ganancia_potencial']:,.2f}",
                        ft.Icons.TRENDING_UP,
                        "#059669"
                    )
                ])

            for titulo, valor, icono, color in datos:

                self.indicadores.controls.append(
                    self.crear_indicador(
                        titulo,
                        valor,
                        icono,
                        color
                    )
                )

            self.mensaje.value = ""

            self.filtrar_productos()

        except Exception as error:

            self.mensaje.value = (
                f"Error al cargar inventario: {error}"
            )

            self.mensaje.color = "#DC2626"

        self.page.update()

    def obtener_estados(self, producto):

        estados = []

        stock = producto["stock"]
        minimo = producto["stock_minimo"]

        if stock == 0:

            estados.append("Agotado")

        elif stock <= minimo:

            estados.append("Stock bajo")

        if producto["tipo"] == "Perecedero":

            fecha = producto.get("fecha_caducidad")

            if fecha:

                caducidad = date.fromisoformat(fecha)
                hoy = date.today()

                if caducidad < hoy:

                    estados.append("Caducado")

                elif caducidad <= hoy + timedelta(days=30):

                    estados.append("Próximo a caducar")

        if not estados:

            estados.append("Disponible")

        return estados

    def filtrar_productos(self, e=None):

        texto = (
            self.buscador.value or ""
        ).strip().lower()

        estado = self.filtro.value or "Todos"

        productos = []

        for producto in self.productos:

            coincide = (
                texto in str(producto["codigo"]).lower()
                or texto in str(producto["nombre"]).lower()
                or texto in str(producto["categoria"]).lower()
            )

            if not coincide:
                continue

            if estado != "Todos":

                if estado not in self.obtener_estados(producto):
                    continue

            productos.append(producto)

        self.lista.controls.clear()

        if not productos:

            self.lista.controls.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.INVENTORY_2,
                                size=60,
                                color="#94A3B8"
                            ),
                            ft.Text(
                                "No se encontraron productos"
                            )
                        ],
                        horizontal_alignment=(
                            ft.CrossAxisAlignment.CENTER
                        )
                    ),
                    bgcolor="#FFFFFF",
                    padding=30,
                    border_radius=15,
                    col={"xs": 12}
                )
            )

        else:

            for producto in productos:

                self.lista.controls.append(
                    self.crear_tarjeta(producto)
                )

        self.page.update()

    def crear_tarjeta(self, producto):

        colores = {
            "Disponible": "#059669",
            "Stock bajo": "#EA580C",
            "Agotado": "#DC2626",
            "Caducado": "#DC2626",
            "Próximo a caducar": "#D97706"
        }

        controles = [
            ft.Icon(
                ft.Icons.INVENTORY_2,
                size=35,
                color="#2563EB"
            ),
            ft.Text(
                producto["nombre"],
                size=21,
                weight=ft.FontWeight.BOLD
            ),
            ft.Text(
                f"Código: {producto['codigo']}"
            ),
            ft.Text(
                f"Categoría: {producto['categoria']}"
            ),
            ft.Divider(),
            ft.Text(
                "Existencias actuales",
                color="#64748B"
            ),
            ft.Text(
                str(producto["stock"]),
                size=35,
                weight=ft.FontWeight.BOLD,
                color="#2563EB"
            ),
            ft.Text(
                f"Stock mínimo: {producto['stock_minimo']}"
            )
        ]

        for estado in self.obtener_estados(producto):

            controles.append(
                ft.Text(
                    estado,
                    color=colores[estado],
                    weight=ft.FontWeight.BOLD
                )
            )

        if producto["tipo"] == "Perecedero":

            controles.append(
                ft.Text(
                    f"Caducidad: {producto['fecha_caducidad']}"
                )
            )

        if self.es_administrador:

            controles.extend([
                ft.Divider(),
                ft.Row(
                    controls=[
                        ft.Button(
                            content="Entrada",
                            icon=ft.Icons.ADD,
                            color="#059669",
                            on_click=lambda e: (
                                self.mostrar_movimiento(
                                    "Entrada",
                                    producto["codigo"]
                                )
                            )
                        ),
                        ft.Button(
                            content="Salida",
                            icon=ft.Icons.REMOVE,
                            color="#DC2626",
                            on_click=lambda e: (
                                self.mostrar_movimiento(
                                    "Salida",
                                    producto["codigo"]
                                )
                            )
                        )
                    ],
                    wrap=True
                )
            ])

        return ft.Container(
            content=ft.Column(
                controls=controles,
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

    def mostrar_movimiento(
        self,
        tipo,
        codigo=None
    ):

        if not self.es_administrador:
            return

        try:

            self.productos = (
                self.servicio.listar_productos()
            )

        except Exception as error:

            self.mensaje.value = str(error)
            self.mensaje.color = "#DC2626"
            self.page.update()
            return

        self.page.clean()

        self.tipo_movimiento = tipo

        color = (
            "#059669"
            if tipo == "Entrada"
            else "#DC2626"
        )

        self.producto_seleccionado = ft.Dropdown(
            label="Seleccionar producto",
            value=codigo,
            options=[
                ft.DropdownOption(
                    key=p["codigo"],
                    text=f"{p['codigo']} - {p['nombre']}"
                )
                for p in self.productos
            ],
            on_select=self.actualizar_prevision
        )

        self.cantidad = ft.TextField(
            label="Cantidad",
            value="1",
            on_change=self.actualizar_prevision
        )

        self.motivo = ft.TextField(
            label="Motivo del movimiento",
            multiline=True,
            min_lines=2,
            max_lines=4
        )

        self.stock_actual = ft.Text(
            "Existencias actuales: --",
            size=18
        )

        self.stock_resultante = ft.Text(
            "Existencias resultantes: --",
            size=20,
            weight=ft.FontWeight.BOLD
        )

        self.error_movimiento = ft.Text(
            "",
            color="#DC2626"
        )

        self.boton_guardar = ft.Button(
            content=f"Registrar {tipo.lower()}",
            icon=ft.Icons.SAVE,
            bgcolor=color,
            color="#FFFFFF",
            on_click=self.guardar_movimiento
        )

        formulario = ft.Column(
            controls=[
                self.producto_seleccionado,
                self.stock_actual,
                self.cantidad,
                self.motivo,
                ft.Divider(),
                self.stock_resultante,
                self.error_movimiento,
                ft.Row(
                    controls=[
                        ft.Button(
                            content="Cancelar",
                            on_click=lambda e: self.mostrar()
                        ),
                        self.boton_guardar
                    ],
                    wrap=True
                )
            ],
            spacing=15
        )

        self.page.add(
            ft.Column(
                controls=[
                    ft.Text(
                        f"Registrar {tipo.lower()}",
                        size=30,
                        weight=ft.FontWeight.BOLD,
                        color=color
                    ),
                    ft.Container(
                        content=formulario,
                        bgcolor="#FFFFFF",
                        padding=25,
                        border_radius=15,
                        width=650
                    )
                ],
                horizontal_alignment=(
                    ft.CrossAxisAlignment.CENTER
                ),
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.actualizar_prevision()

    def actualizar_prevision(self, e=None):

        codigo = self.producto_seleccionado.value

        producto = next(
            (
                p for p in self.productos
                if p["codigo"] == codigo
            ),
            None
        )

        self.boton_guardar.disabled = True

        if producto is None:

            self.stock_actual.value = (
                "Existencias actuales: --"
            )

            self.stock_resultante.value = (
                "Selecciona un producto"
            )

            self.stock_resultante.color = "#64748B"

            self.page.update()
            return

        stock = producto["stock"]

        self.stock_actual.value = (
            f"Existencias actuales: {stock}"
        )

        try:

            cantidad = int(
                (self.cantidad.value or "").strip()
            )

            if cantidad <= 0:
                raise ValueError()

        except ValueError:

            self.stock_resultante.value = (
                "Introduce una cantidad entera positiva"
            )

            self.stock_resultante.color = "#DC2626"

            self.page.update()
            return

        if self.tipo_movimiento == "Entrada":

            resultado = stock + cantidad

        else:

            resultado = stock - cantidad

        if resultado < 0:

            self.stock_resultante.value = (
                "Existencias insuficientes"
            )

            self.stock_resultante.color = "#DC2626"

        else:

            self.stock_resultante.value = (
                f"Existencias resultantes: {resultado}"
            )

            self.stock_resultante.color = "#059669"

            self.boton_guardar.disabled = False

        self.page.update()

    def guardar_movimiento(self, e):

        if not self.es_administrador:
            return

        if self.boton_guardar.disabled:
            return

        self.boton_guardar.disabled = True

        self.error_movimiento.value = ""

        self.page.update()

        try:

            resultado = self.servicio.registrar_movimiento(
                self.producto_seleccionado.value,
                self.tipo_movimiento,
                self.cantidad.value,
                self.motivo.value
            )

        except Exception as error:

            self.error_movimiento.value = str(error)

            self.boton_guardar.disabled = False

            self.page.update()
            return

        self.mostrar()

        if not self.mensaje.value:

            self.mensaje.value = (
                "Movimiento registrado correctamente. "
                f"Stock anterior: {resultado['stock_anterior']}. "
                f"Stock actual: {resultado['stock_actual']}."
            )

            self.mensaje.color = "#059669"

        self.page.update()

    def mostrar_historial(self):

        if not self.es_administrador:
            return

        self.page.clean()

        self.filtro_historial = ft.Dropdown(
            label="Tipo de movimiento",
            value="Todos",
            options=[
                ft.DropdownOption(key="Todos"),
                ft.DropdownOption(key="Entrada"),
                ft.DropdownOption(key="Salida")
            ],
            on_select=self.cargar_historial
        )

        self.buscar_historial = ft.TextField(
            label="Buscar por código de producto",
            prefix_icon=ft.Icons.SEARCH,
            on_submit=self.cargar_historial
        )

        self.mensaje_historial = ft.Text(
            "",
            color="#64748B"
        )

        self.lista_historial = ft.Column(
            controls=[],
            spacing=10
        )

        self.page.add(
            ft.Column(
                controls=[
                    ft.Text(
                        "Historial de inventario",
                        size=30,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Row(
                        controls=[
                            ft.Button(
                                content="Regresar",
                                icon=ft.Icons.ARROW_BACK,
                                on_click=lambda e: self.mostrar()
                            ),
                            ft.Button(
                                content="Actualizar",
                                icon=ft.Icons.REFRESH,
                                on_click=self.cargar_historial
                            )
                        ],
                        wrap=True
                    ),
                    ft.Divider(),
                    self.filtro_historial,
                    self.buscar_historial,
                    ft.Button(
                        content="Buscar",
                        icon=ft.Icons.SEARCH,
                        on_click=self.cargar_historial
                    ),
                    self.mensaje_historial,
                    self.lista_historial
                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.cargar_historial()

    def cargar_historial(self, e=None):

        self.lista_historial.controls.clear()

        try:

            tipo = self.filtro_historial.value

            if tipo == "Todos":
                tipo = None

            codigo = (
                self.buscar_historial.value or ""
            ).strip()

            movimientos = self.servicio.obtener_historial(
                codigo=codigo or None,
                tipo=tipo
            )

            self.mensaje_historial.value = (
                f"Movimientos encontrados: {len(movimientos)}"
            )

            self.mensaje_historial.color = "#64748B"

            if not movimientos:

                self.lista_historial.controls.append(
                    ft.Text(
                        "No hay movimientos registrados"
                    )
                )

            for movimiento in movimientos:

                self.lista_historial.controls.append(
                    self.crear_tarjeta_movimiento(movimiento)
                )

        except Exception as error:

            self.mensaje_historial.value = str(error)

            self.mensaje_historial.color = "#DC2626"

        self.page.update()

    def crear_tarjeta_movimiento(self, movimiento):

        entrada = movimiento["tipo"] == "Entrada"

        color = (
            "#059669"
            if entrada
            else "#DC2626"
        )

        signo = "+" if entrada else "-"

        fecha = str(
            movimiento.get("fecha") or ""
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.ADD_CIRCLE
                                if entrada
                                else ft.Icons.REMOVE_CIRCLE,
                                color=color,
                                size=30
                            ),
                            ft.Text(
                                movimiento["tipo"],
                                size=20,
                                weight=ft.FontWeight.BOLD,
                                color=color
                            ),
                            ft.Text(
                                f"{signo}{movimiento['cantidad']}",
                                size=25,
                                weight=ft.FontWeight.BOLD,
                                color=color
                            )
                        ],
                        wrap=True
                    ),
                    ft.Text(
                        f"Movimiento: {movimiento['id']}"
                    ),
                    ft.Text(
                        f"Producto: {movimiento['producto_codigo']}"
                    ),
                    ft.Text(
                        f"Motivo: {movimiento.get('motivo') or ''}"
                    ),
                    ft.Text(
                        f"Fecha: {fecha}"
                    ),
                    ft.Text(
                        f"Usuario: {movimiento.get('usuario_id') or ''}",
                        size=12,
                        color="#64748B"
                    )
                ],
                spacing=8
            ),
            bgcolor="#FFFFFF",
            padding=20,
            border_radius=15
        )