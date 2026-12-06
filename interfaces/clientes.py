import flet as ft

from modelos.cliente import Cliente
from servicios.clientes import ServicioClientes


class InterfazClientes:

    def __init__(
        self,
        page,
        autenticacion,
        regresar
    ):

        self.page = page
        self.autenticacion = autenticacion
        self.regresar = regresar

        self.servicio = ServicioClientes(
            autenticacion
        )

        self.clientes = []
        self.id_edicion = None

        self.color_principal = "#4F46E5"
        self.color_texto = "#1E293B"
        self.color_secundario = "#64748B"

    # =====================================
    # MOSTRAR INTERFAZ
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
                    "Clientes",
                    size=30,
                    weight=ft.FontWeight.BOLD,
                    color=self.color_texto
                ),

                ft.Button(
                    content="Regresar",
                    icon=ft.Icons.ARROW_BACK,
                    on_click=lambda e: self.regresar()
                )
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        )

        subtitulo = ft.Text(
            "Administración y registro de clientes",
            size=14,
            color=self.color_secundario
        )

        self.mensaje = ft.Text(
            "",
            size=14,
            visible=False
        )

        self.indicadores = ft.ResponsiveRow(
            controls=[],
            spacing=15,
            run_spacing=15
        )

        self.buscador = ft.TextField(
            label="Buscar cliente",
            hint_text="Nombre, teléfono o correo",
            prefix_icon=ft.Icons.SEARCH,
            on_change=self.aplicar_filtros
        )

        self.filtro_contacto = ft.Dropdown(
            label="Datos de contacto",
            value="todos",
            options=[
                ft.DropdownOption(
                    key="todos",
                    text="Todos los clientes"
                ),

                ft.DropdownOption(
                    key="con_telefono",
                    text="Con teléfono"
                ),

                ft.DropdownOption(
                    key="con_correo",
                    text="Con correo"
                ),

                ft.DropdownOption(
                    key="sin_contacto",
                    text="Sin contacto"
                )
            ],
            on_select=self.aplicar_filtros
        )

        self.lista_clientes = ft.ResponsiveRow(
            controls=[],
            spacing=15,
            run_spacing=15
        )

        self.contador_resultados = ft.Text(
            "",
            size=13,
            color=self.color_secundario
        )

        barra_acciones = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Button(
                                content="Nuevo cliente",
                                icon=ft.Icons.ADD,
                                bgcolor=self.color_principal,
                                color="#FFFFFF",
                                height=45,
                                on_click=self.nuevo_cliente
                            ),

                            ft.Button(
                                content="Actualizar",
                                icon=ft.Icons.REFRESH,
                                on_click=self.actualizar_lista
                            )
                        ],
                        wrap=True
                    ),

                    ft.ResponsiveRow(
                        controls=[
                            ft.Container(
                                content=self.buscador,
                                col={
                                    "xs": 12,
                                    "md": 7
                                }
                            ),

                            ft.Container(
                                content=self.filtro_contacto,
                                col={
                                    "xs": 12,
                                    "md": 5
                                }
                            )
                        ],
                        spacing=15,
                        run_spacing=15
                    )
                ],
                spacing=15
            ),
            bgcolor="#FFFFFF",
            border_radius=15,
            padding=20
        )

        self.crear_formulario()

        self.page.add(
            ft.Column(
                controls=[
                    encabezado,
                    subtitulo,
                    ft.Divider(),
                    self.mensaje,
                    self.indicadores,
                    barra_acciones,
                    self.formulario,

                    ft.Text(
                        "Clientes registrados",
                        size=22,
                        weight=ft.FontWeight.BOLD,
                        color=self.color_texto
                    ),

                    self.contador_resultados,
                    self.lista_clientes
                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.page.update()

        self.cargar_clientes()

    # =====================================
    # CREAR FORMULARIO
    # =====================================

    def crear_formulario(self):

        self.titulo_formulario = ft.Text(
            "Nuevo cliente",
            size=22,
            weight=ft.FontWeight.BOLD,
            color=self.color_texto
        )

        self.campo_nombre = ft.TextField(
            label="Nombre del cliente *",
            prefix_icon=ft.Icons.PERSON
        )

        self.campo_telefono = ft.TextField(
            label="Teléfono",
            prefix_icon=ft.Icons.PHONE,
            keyboard_type=ft.KeyboardType.PHONE
        )

        self.campo_correo = ft.TextField(
            label="Correo electrónico",
            prefix_icon=ft.Icons.EMAIL,
            keyboard_type=ft.KeyboardType.EMAIL
        )

        self.mensaje_formulario = ft.Text(
            "",
            size=13,
            color="#DC2626",
            visible=False
        )

        self.boton_guardar = ft.Button(
            content="Guardar cliente",
            icon=ft.Icons.SAVE,
            bgcolor=self.color_principal,
            color="#FFFFFF",
            height=45,
            on_click=self.guardar_cliente
        )

        self.formulario = ft.Container(
            content=ft.Column(
                controls=[
                    self.titulo_formulario,

                    ft.Text(
                        "Los campos con * son obligatorios.",
                        size=12,
                        color=self.color_secundario
                    ),

                    ft.Divider(),

                    ft.ResponsiveRow(
                        controls=[
                            ft.Container(
                                content=self.campo_nombre,
                                col=12
                            ),

                            ft.Container(
                                content=self.campo_telefono,
                                col={
                                    "xs": 12,
                                    "md": 6
                                }
                            ),

                            ft.Container(
                                content=self.campo_correo,
                                col={
                                    "xs": 12,
                                    "md": 6
                                }
                            )
                        ],
                        spacing=15,
                        run_spacing=15
                    ),

                    self.mensaje_formulario,

                    ft.Row(
                        controls=[
                            self.boton_guardar,

                            ft.Button(
                                content="Cancelar",
                                icon=ft.Icons.CLOSE,
                                on_click=self.cancelar_formulario
                            )
                        ],
                        wrap=True
                    )
                ],
                spacing=15
            ),
            bgcolor="#FFFFFF",
            border_radius=15,
            padding=20,
            visible=False
        )

    # =====================================
    # CREAR INDICADORES
    # =====================================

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
                        size=32,
                        color=color
                    ),

                    ft.Text(
                        str(valor),
                        size=28,
                        weight=ft.FontWeight.BOLD,
                        color=self.color_texto
                    ),

                    ft.Text(
                        titulo,
                        size=13,
                        color=self.color_secundario
                    )
                ],
                horizontal_alignment=(
                    ft.CrossAxisAlignment.CENTER
                ),
                spacing=8
            ),
            bgcolor="#FFFFFF",
            border_radius=15,
            padding=20,
            col={
                "xs": 6,
                "md": 3
            }
        )

    # =====================================
    # ACTUALIZAR INDICADORES
    # =====================================

    def actualizar_indicadores(self):

        total = len(self.clientes)

        con_telefono = sum(
            1
            for cliente in self.clientes
            if cliente.get("telefono")
        )

        con_correo = sum(
            1
            for cliente in self.clientes
            if cliente.get("correo")
        )

        sin_contacto = sum(
            1
            for cliente in self.clientes
            if not cliente.get("telefono")
            and not cliente.get("correo")
        )

        self.indicadores.controls = [

            self.crear_indicador(
                "Clientes",
                total,
                ft.Icons.PEOPLE,
                "#4F46E5"
            ),

            self.crear_indicador(
                "Con teléfono",
                con_telefono,
                ft.Icons.PHONE,
                "#059669"
            ),

            self.crear_indicador(
                "Con correo",
                con_correo,
                ft.Icons.EMAIL,
                "#2563EB"
            ),

            self.crear_indicador(
                "Sin contacto",
                sin_contacto,
                ft.Icons.WARNING,
                "#EA580C"
            )
        ]

    # =====================================
    # CARGAR CLIENTES
    # =====================================

    def cargar_clientes(self):

        try:

            self.clientes = (
                self.servicio.listar_clientes()
            )

            self.actualizar_indicadores()

            self.aplicar_filtros()

            return True

        except Exception as error:

            self.mostrar_mensaje(
                f"Error al cargar clientes: {error}",
                "#DC2626"
            )

            return False

    # =====================================
    # APLICAR FILTROS
    # =====================================

    def aplicar_filtros(self, e=None):

        texto = str(
            self.buscador.value or ""
        ).strip().casefold()

        filtro = (
            self.filtro_contacto.value
            or "todos"
        )

        resultados = []

        for cliente in self.clientes:

            campos = [
                cliente.get("id"),
                cliente.get("nombre"),
                cliente.get("telefono"),
                cliente.get("correo")
            ]

            coincide_texto = (
                not texto
                or any(
                    texto in str(
                        campo or ""
                    ).casefold()
                    for campo in campos
                )
            )

            coincide_contacto = True

            if filtro == "con_telefono":

                coincide_contacto = bool(
                    cliente.get("telefono")
                )

            elif filtro == "con_correo":

                coincide_contacto = bool(
                    cliente.get("correo")
                )

            elif filtro == "sin_contacto":

                coincide_contacto = (
                    not cliente.get("telefono")
                    and not cliente.get("correo")
                )

            if coincide_texto and coincide_contacto:

                resultados.append(cliente)

        self.mostrar_clientes(resultados)

    # =====================================
    # MOSTRAR CLIENTES
    # =====================================

    def mostrar_clientes(self, clientes):

        self.lista_clientes.controls.clear()

        self.contador_resultados.value = (
            f"Mostrando {len(clientes)} de "
            f"{len(self.clientes)} clientes"
        )

        if not clientes:

            self.lista_clientes.controls.append(

                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.PEOPLE,
                                size=55,
                                color="#94A3B8"
                            ),

                            ft.Text(
                                "No se encontraron clientes",
                                size=18,
                                weight=ft.FontWeight.BOLD
                            ),

                            ft.Text(
                                "Registra un cliente o modifica "
                                "los filtros de búsqueda.",
                                color=self.color_secundario,
                                text_align=ft.TextAlign.CENTER
                            )
                        ],
                        horizontal_alignment=(
                            ft.CrossAxisAlignment.CENTER
                        )
                    ),
                    bgcolor="#FFFFFF",
                    border_radius=15,
                    padding=30,
                    col=12
                )
            )

        else:

            for cliente in clientes:

                self.lista_clientes.controls.append(
                    self.crear_tarjeta(cliente)
                )

        self.page.update()

    # =====================================
    # CREAR TARJETA
    # =====================================

    def crear_tarjeta(self, cliente):

        id_cliente = cliente.get("id")

        nombre = (
            cliente.get("nombre")
            or "Sin nombre"
        )

        telefono = (
            cliente.get("telefono")
            or "Sin teléfono"
        )

        correo = (
            cliente.get("correo")
            or "Sin correo"
        )

        fecha = self.servicio.formatear_fecha(
            cliente.get("fecha_registro")
        )

        tiene_contacto = bool(
            cliente.get("telefono")
            or cliente.get("correo")
        )

        estado = (
            "Con datos de contacto"
            if tiene_contacto
            else "Sin datos de contacto"
        )

        color_estado = (
            "#059669"
            if tiene_contacto
            else "#EA580C"
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(
                                    ft.Icons.PERSON,
                                    size=32,
                                    color=self.color_principal
                                ),
                                bgcolor="#E0E7FF",
                                padding=12,
                                border_radius=12
                            ),

                            ft.Column(
                                controls=[
                                    ft.Text(
                                        nombre,
                                        size=18,
                                        weight=ft.FontWeight.BOLD,
                                        color=self.color_texto
                                    ),

                                    ft.Text(
                                        estado,
                                        size=12,
                                        color=color_estado
                                    )
                                ],
                                spacing=3,
                                expand=True
                            )
                        ]
                    ),

                    ft.Divider(),

                    self.crear_dato(
                        ft.Icons.BADGE,
                        "ID",
                        str(id_cliente)
                    ),

                    self.crear_dato(
                        ft.Icons.PHONE,
                        "Teléfono",
                        telefono
                    ),

                    self.crear_dato(
                        ft.Icons.EMAIL,
                        "Correo",
                        correo
                    ),

                    self.crear_dato(
                        ft.Icons.CALENDAR_MONTH,
                        "Fecha de registro",
                        fecha
                    ),

                    ft.Divider(),

                    ft.Button(
                        content="Editar cliente",
                        icon=ft.Icons.EDIT,
                        bgcolor="#2563EB",
                        color="#FFFFFF",
                        on_click=lambda e, id_c=id_cliente:
                            self.editar_cliente(id_c)
                    )
                ],
                spacing=12
            ),
            bgcolor="#FFFFFF",
            border_radius=15,
            padding=20,
            col={
                "xs": 12,
                "md": 6,
                "xl": 4
            }
        )

    # =====================================
    # CREAR FILA DE INFORMACION
    # =====================================

    def crear_dato(
        self,
        icono,
        titulo,
        valor
    ):

        return ft.Row(
            controls=[
                ft.Icon(
                    icono,
                    size=20,
                    color=self.color_secundario
                ),

                ft.Column(
                    controls=[
                        ft.Text(
                            titulo,
                            size=11,
                            color=self.color_secundario
                        ),

                        ft.Text(
                            valor,
                            size=14,
                            color=self.color_texto
                        )
                    ],
                    spacing=2,
                    expand=True
                )
            ],
            vertical_alignment=(
                ft.CrossAxisAlignment.START
            )
        )

    # =====================================
    # NUEVO CLIENTE
    # =====================================

    def nuevo_cliente(self, e):

        self.id_edicion = None

        self.limpiar_formulario()

        self.titulo_formulario.value = (
            "Nuevo cliente"
        )

        self.boton_guardar.content = (
            "Guardar cliente"
        )

        self.mensaje.visible = False

        self.formulario.visible = True

        self.page.update()

    # =====================================
    # EDITAR CLIENTE
    # =====================================

    def editar_cliente(self, id_cliente):

        try:

            cliente = self.servicio.obtener_cliente(
                id_cliente
            )

            if cliente is None:

                raise ValueError(
                    "El cliente no existe."
                )

            self.id_edicion = id_cliente

            self.campo_nombre.value = (
                cliente.nombre
            )

            self.campo_telefono.value = (
                cliente.telefono
            )

            self.campo_correo.value = (
                cliente.correo
            )

            self.titulo_formulario.value = (
                f"Editar cliente #{id_cliente}"
            )

            self.boton_guardar.content = (
                "Guardar cambios"
            )

            self.mensaje.visible = False

            self.mensaje_formulario.visible = False

            self.formulario.visible = True

            self.page.update()

        except Exception as error:

            self.mostrar_mensaje(
                f"Error: {error}",
                "#DC2626"
            )

    # =====================================
    # GUARDAR CLIENTE
    # =====================================

    def guardar_cliente(self, e):

        self.mensaje_formulario.visible = False

        self.boton_guardar.disabled = True

        self.page.update()

        try:

            cliente = Cliente(
                nombre=self.campo_nombre.value,
                telefono=self.campo_telefono.value,
                correo=self.campo_correo.value
            )

            if self.id_edicion is None:

                self.servicio.registrar_cliente(
                    cliente
                )

                mensaje = (
                    "Cliente registrado correctamente."
                )

            else:

                self.servicio.actualizar_cliente(
                    self.id_edicion,
                    cliente
                )

                mensaje = (
                    "Cliente actualizado correctamente."
                )

            self.formulario.visible = False

            self.id_edicion = None

            self.limpiar_formulario()

            self.buscador.value = ""

            self.filtro_contacto.value = "todos"

            if self.cargar_clientes():

                self.mostrar_mensaje(
                    mensaje,
                    "#059669"
                )

        except Exception as error:

            self.mensaje_formulario.value = str(
                error
            )

            self.mensaje_formulario.visible = True

        finally:

            self.boton_guardar.disabled = False

            self.page.update()

    # =====================================
    # LIMPIAR FORMULARIO
    # =====================================

    def limpiar_formulario(self):

        self.campo_nombre.value = ""
        self.campo_telefono.value = ""
        self.campo_correo.value = ""

        self.mensaje_formulario.value = ""
        self.mensaje_formulario.visible = False

    # =====================================
    # CANCELAR FORMULARIO
    # =====================================

    def cancelar_formulario(self, e):

        self.id_edicion = None

        self.limpiar_formulario()

        self.formulario.visible = False

        self.page.update()

    # =====================================
    # ACTUALIZAR LISTA
    # =====================================

    def actualizar_lista(self, e):

        if self.cargar_clientes():

            self.mostrar_mensaje(
                "Lista de clientes actualizada.",
                "#059669"
            )

    # =====================================
    # MOSTRAR MENSAJES
    # =====================================

    def mostrar_mensaje(
        self,
        mensaje,
        color
    ):

        self.mensaje.value = mensaje
        self.mensaje.color = color
        self.mensaje.visible = True

        self.page.update()