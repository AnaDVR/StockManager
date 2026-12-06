import flet as ft

from servicios.usuarios import ServicioUsuarios


class InterfazUsuarios:

    def __init__(self, page, autenticacion, regresar):

        self.page = page
        self.autenticacion = autenticacion
        self.regresar = regresar

        self.servicio = ServicioUsuarios(autenticacion)

        self.usuarios = []
        self.id_edicion = None

        self.color_principal = "#475569"
        self.color_texto = "#1E293B"
        self.color_secundario = "#64748B"

        self.usuario_actual = str(
            autenticacion.obtener_usuario_actual().id_usuario
        )

    # =====================================
    # MOSTRAR INTERFAZ
    # =====================================

    def mostrar(self):

        self.servicio.verificar_acceso()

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
                    "Usuarios",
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

        self.mensaje = ft.Text(
            "",
            visible=False,
            size=14
        )

        self.indicadores = ft.ResponsiveRow(
            controls=[],
            spacing=15,
            run_spacing=15
        )

        self.buscador = ft.TextField(
            label="Buscar usuario",
            hint_text="Nombre o correo electrónico",
            prefix_icon=ft.Icons.SEARCH,
            on_change=self.aplicar_filtros
        )

        self.filtro_rol = ft.Dropdown(
            label="Rol",
            value="Todos",
            options=[
                ft.DropdownOption(key="Todos"),
                ft.DropdownOption(key="Administrador"),
                ft.DropdownOption(key="Vendedor")
            ],
            on_select=self.aplicar_filtros
        )

        self.filtro_estado = ft.Dropdown(
            label="Estado",
            value="Todos",
            options=[
                ft.DropdownOption(key="Todos"),
                ft.DropdownOption(key="Activos"),
                ft.DropdownOption(key="Desactivados")
            ],
            on_select=self.aplicar_filtros
        )

        self.lista_usuarios = ft.ResponsiveRow(
            controls=[],
            spacing=15,
            run_spacing=15
        )

        self.contador = ft.Text(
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
                                content="Nuevo usuario",
                                icon=ft.Icons.PERSON_ADD,
                                bgcolor=self.color_principal,
                                color="#FFFFFF",
                                height=45,
                                on_click=self.nuevo_usuario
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
                                col={"xs": 12, "md": 6}
                            ),

                            ft.Container(
                                content=self.filtro_rol,
                                col={"xs": 12, "md": 3}
                            ),

                            ft.Container(
                                content=self.filtro_estado,
                                col={"xs": 12, "md": 3}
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

        self.confirmacion = ft.Container(
            visible=False
        )

        self.page.add(
            ft.Column(
                controls=[
                    encabezado,

                    ft.Text(
                        "Administración de cuentas y permisos",
                        size=14,
                        color=self.color_secundario
                    ),

                    ft.Divider(),

                    self.mensaje,
                    self.indicadores,
                    barra_acciones,
                    self.formulario,
                    self.confirmacion,

                    ft.Text(
                        "Usuarios registrados",
                        size=22,
                        weight=ft.FontWeight.BOLD,
                        color=self.color_texto
                    ),

                    self.contador,
                    self.lista_usuarios
                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.page.update()

        self.cargar_usuarios()

    # =====================================
    # CREAR FORMULARIO
    # =====================================

    def crear_formulario(self):

        self.titulo_formulario = ft.Text(
            "Nuevo usuario",
            size=22,
            weight=ft.FontWeight.BOLD
        )

        self.campo_nombre = ft.TextField(
            label="Nombre completo *",
            prefix_icon=ft.Icons.PERSON
        )

        self.campo_correo = ft.TextField(
            label="Correo electrónico *",
            prefix_icon=ft.Icons.EMAIL,
            keyboard_type=ft.KeyboardType.EMAIL
        )

        self.campo_contrasena = ft.TextField(
            label="Contraseña *",
            prefix_icon=ft.Icons.LOCK,
            password=True,
            can_reveal_password=True
        )

        self.campo_confirmar = ft.TextField(
            label="Confirmar contraseña *",
            prefix_icon=ft.Icons.LOCK,
            password=True,
            can_reveal_password=True
        )

        self.campo_rol = ft.Dropdown(
            label="Rol del usuario",
            value="Vendedor",
            options=[
                ft.DropdownOption(key="Administrador"),
                ft.DropdownOption(key="Vendedor")
            ]
        )

        self.ayuda_formulario = ft.Text(
            "La contraseña debe tener al menos 8 caracteres.",
            size=12,
            color=self.color_secundario
        )

        self.error_formulario = ft.Text(
            "",
            color="#DC2626",
            visible=False
        )

        self.boton_guardar = ft.Button(
            content="Registrar usuario",
            icon=ft.Icons.SAVE,
            bgcolor=self.color_principal,
            color="#FFFFFF",
            height=45,
            on_click=self.guardar_usuario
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
                                col={"xs": 12, "md": 6}
                            ),

                            ft.Container(
                                content=self.campo_correo,
                                col={"xs": 12, "md": 6}
                            ),

                            ft.Container(
                                content=self.campo_contrasena,
                                col={"xs": 12, "md": 6}
                            ),

                            ft.Container(
                                content=self.campo_confirmar,
                                col={"xs": 12, "md": 6}
                            ),

                            ft.Container(
                                content=self.campo_rol,
                                col={"xs": 12, "md": 6}
                            )
                        ],
                        spacing=15,
                        run_spacing=15
                    ),

                    self.ayuda_formulario,
                    self.error_formulario,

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
    # CREAR INDICADOR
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
                        color=self.color_secundario,
                        text_align=ft.TextAlign.CENTER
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
                "md": 4,
                "lg": 2.4
            }
        )

    # =====================================
    # ACTUALIZAR INDICADORES
    # =====================================

    def actualizar_indicadores(self):

        total = len(self.usuarios)

        administradores = sum(
            1 for usuario in self.usuarios
            if usuario.get("rol") == "Administrador"
        )

        vendedores = sum(
            1 for usuario in self.usuarios
            if usuario.get("rol") == "Vendedor"
        )

        activos = sum(
            1 for usuario in self.usuarios
            if usuario.get("activo")
        )

        desactivados = total - activos

        self.indicadores.controls = [

            self.crear_indicador(
                "Usuarios",
                total,
                ft.Icons.PEOPLE,
                "#475569"
            ),

            self.crear_indicador(
                "Administradores",
                administradores,
                ft.Icons.ADMIN_PANEL_SETTINGS,
                "#7C3AED"
            ),

            self.crear_indicador(
                "Vendedores",
                vendedores,
                ft.Icons.SHOPPING_CART,
                "#2563EB"
            ),

            self.crear_indicador(
                "Activos",
                activos,
                ft.Icons.CHECK_CIRCLE,
                "#059669"
            ),

            self.crear_indicador(
                "Desactivados",
                desactivados,
                ft.Icons.BLOCK,
                "#DC2626"
            )
        ]

    # =====================================
    # CARGAR USUARIOS
    # =====================================

    def cargar_usuarios(self):

        try:

            self.usuarios = (
                self.servicio.listar_usuarios()
            )

            self.actualizar_indicadores()

            self.aplicar_filtros()

            return True

        except Exception as error:

            self.mostrar_mensaje(
                f"Error al cargar usuarios: {error}",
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

        rol = self.filtro_rol.value or "Todos"

        estado = (
            self.filtro_estado.value or "Todos"
        )

        resultados = []

        for usuario in self.usuarios:

            campos = [
                usuario.get("id"),
                usuario.get("nombre"),
                usuario.get("correo"),
                usuario.get("rol")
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

            coincide_rol = (
                rol == "Todos"
                or usuario.get("rol") == rol
            )

            coincide_estado = True

            if estado == "Activos":

                coincide_estado = bool(
                    usuario.get("activo")
                )

            elif estado == "Desactivados":

                coincide_estado = not usuario.get(
                    "activo"
                )

            if (
                coincide_texto
                and coincide_rol
                and coincide_estado
            ):

                resultados.append(usuario)

        self.mostrar_usuarios(resultados)

    # =====================================
    # MOSTRAR USUARIOS
    # =====================================

    def mostrar_usuarios(self, usuarios):

        self.lista_usuarios.controls.clear()

        self.contador.value = (
            f"Mostrando {len(usuarios)} de "
            f"{len(self.usuarios)} usuarios"
        )

        if not usuarios:

            self.lista_usuarios.controls.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.PEOPLE,
                                size=55,
                                color="#94A3B8"
                            ),

                            ft.Text(
                                "No se encontraron usuarios",
                                size=18,
                                weight=ft.FontWeight.BOLD
                            ),

                            ft.Text(
                                "Modifica los filtros de búsqueda.",
                                color=self.color_secundario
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

            for usuario in usuarios:

                self.lista_usuarios.controls.append(
                    self.crear_tarjeta(usuario)
                )

        self.page.update()

    # =====================================
    # CREAR TARJETA DE USUARIO
    # =====================================

    def crear_tarjeta(self, usuario):

        id_usuario = str(usuario.get("id"))

        nombre = usuario.get("nombre") or "Sin nombre"

        correo = usuario.get("correo") or "Sin correo"

        rol = usuario.get("rol") or "Sin rol"

        activo = bool(usuario.get("activo"))

        es_propio = (
            id_usuario == self.usuario_actual
        )

        color_rol = (
            "#7C3AED"
            if rol == "Administrador"
            else "#2563EB"
        )

        icono_rol = (
            ft.Icons.ADMIN_PANEL_SETTINGS
            if rol == "Administrador"
            else ft.Icons.PERSON
        )

        color_estado = (
            "#059669" if activo else "#DC2626"
        )

        estado = (
            "Sin bloqueo" if activo else "Desactivado"
        )

        botones = [

            ft.Button(
                content="Editar",
                icon=ft.Icons.EDIT,
                bgcolor="#2563EB",
                color="#FFFFFF",
                on_click=lambda e, uid=id_usuario:
                    self.editar_usuario(uid)
            ),

            ft.Button(
                content="Recuperar contraseña",
                icon=ft.Icons.LOCK_RESET,
                on_click=lambda e, u=usuario:
                    self.confirmar_accion(
                        "recuperar_contrasena",
                        u
                    )
            )
        ]

        if not es_propio:

            botones.append(
                ft.Button(
                    content=(
                        "Desactivar"
                        if activo
                        else "Reactivar"
                    ),
                    icon=(
                        ft.Icons.BLOCK
                        if activo
                        else ft.Icons.CHECK_CIRCLE
                    ),
                    bgcolor=(
                        "#DC2626"
                        if activo
                        else "#059669"
                    ),
                    color="#FFFFFF",
                    on_click=lambda e, u=usuario:
                        self.confirmar_accion(
                            "desactivar"
                            if u.get("activo")
                            else "reactivar",
                            u
                        )
                )
            )

        controles = [

            ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Icon(
                            icono_rol,
                            size=35,
                            color=color_rol
                        ),
                        bgcolor="#F1F5F9",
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
                                rol,
                                size=13,
                                color=color_rol
                            )
                        ],
                        spacing=3,
                        expand=True
                    )
                ]
            ),

            ft.Container(
                content=ft.Text(
                    estado,
                    size=12,
                    color=color_estado,
                    weight=ft.FontWeight.BOLD
                ),
                bgcolor=(
                    "#DCFCE7"
                    if activo
                    else "#FEE2E2"
                ),
                padding=8,
                border_radius=8
            )
        ]

        if es_propio:

            controles.append(
                ft.Text(
                    "Tu cuenta actual",
                    color="#7C3AED",
                    size=12,
                    weight=ft.FontWeight.BOLD
                )
            )

        controles.extend([

            ft.Divider(),

            self.crear_dato(
                ft.Icons.EMAIL,
                "Correo electrónico",
                correo
            ),

            self.crear_dato(
                ft.Icons.CALENDAR_MONTH,
                "Fecha de registro",
                self.servicio.formatear_fecha(
                    usuario.get("fecha_registro")
                )
            ),

            self.crear_dato(
                ft.Icons.ACCESS_TIME,
                "Último acceso",
                self.servicio.formatear_fecha(
                    usuario.get("ultimo_acceso")
                )
            ),

            ft.Divider(),

            ft.Row(
                controls=botones,
                wrap=True
            )
        ])

        return ft.Container(
            content=ft.Column(
                controls=controles,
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
    # FILA DE INFORMACION
    # =====================================

    def crear_dato(self, icono, titulo, valor):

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
                            str(valor),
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
    # NUEVO USUARIO
    # =====================================

    def nuevo_usuario(self, e):

        self.id_edicion = None

        self.limpiar_formulario()

        self.titulo_formulario.value = "Nuevo usuario"

        self.boton_guardar.content = "Registrar usuario"

        self.campo_correo.disabled = False

        self.campo_contrasena.visible = True

        self.campo_confirmar.visible = True

        self.campo_rol.disabled = False

        self.ayuda_formulario.value = (
            "La contraseña debe tener al menos "
            "8 caracteres."
        )

        self.mensaje.visible = False

        self.confirmacion.visible = False

        self.formulario.visible = True

        self.page.update()

    # =====================================
    # EDITAR USUARIO
    # =====================================

    def editar_usuario(self, id_usuario):

        try:

            usuario = self.servicio.obtener_usuario(
                id_usuario
            )

            if usuario is None:

                raise ValueError(
                    "El usuario no existe."
                )

            self.id_edicion = str(id_usuario)

            self.limpiar_formulario()

            self.titulo_formulario.value = (
                "Editar usuario"
            )

            self.boton_guardar.content = (
                "Guardar cambios"
            )

            self.campo_nombre.value = (
                usuario.get("nombre") or ""
            )

            self.campo_correo.value = (
                usuario.get("correo") or ""
            )

            self.campo_rol.value = (
                usuario.get("rol")
            )

            self.campo_correo.disabled = (
                str(id_usuario) == self.usuario_actual
            )

            self.campo_contrasena.visible = False

            self.campo_confirmar.visible = False

            self.campo_rol.disabled = (
                str(id_usuario) == self.usuario_actual
            )

            self.ayuda_formulario.value = (
                "Puedes modificar el nombre, correo y rol. "
                "Los cambios pueden requerir "
                "un nuevo inicio de sesión."
            )

            self.mensaje.visible = False

            self.confirmacion.visible = False

            self.formulario.visible = True

            self.page.update()

        except Exception as error:

            self.mostrar_mensaje(
                str(error),
                "#DC2626"
            )

    # =====================================
    # GUARDAR USUARIO
    # =====================================

    def guardar_usuario(self, e):

        self.error_formulario.visible = False

        self.boton_guardar.disabled = True

        self.page.update()

        cambios_guardados = []

        try:

            nombre = self.campo_nombre.value

            correo = self.campo_correo.value

            rol = self.campo_rol.value

            # =====================================
            # REGISTRAR NUEVO USUARIO
            # =====================================

            if self.id_edicion is None:

                contrasena = (
                    self.campo_contrasena.value or ""
                )

                confirmar = (
                    self.campo_confirmar.value or ""
                )

                if contrasena != confirmar:

                    raise ValueError(
                        "Las contraseñas no coinciden."
                    )

                resultado = (
                    self.servicio.registrar_usuario(
                        nombre,
                        correo,
                        contrasena,
                        rol
                    )
                )

                mensaje = (
                    resultado.get("mensaje")
                    or "Usuario registrado correctamente."
                )

                if resultado.get(
                    "requiere_confirmacion"
                ):

                    mensaje += (
                        " La cuenta requiere confirmar "
                        "su correo electrónico."
                    )

            # =====================================
            # EDITAR USUARIO EXISTENTE
            # =====================================

            else:

                usuario = self.servicio.obtener_usuario(
                    self.id_edicion
                )

                if usuario is None:

                    raise ValueError(
                        "El usuario no existe."
                    )

                nombre = self.servicio.validar_nombre(
                    nombre
                )

                rol = self.servicio.validar_rol(rol)

                nuevo_correo = (
                    self.servicio.validar_correo(correo)
                )

                correo_anterior = str(
                    usuario.get("correo") or ""
                ).strip().lower()

                # CAMBIAR CORREO ELECTRONICO

                if nuevo_correo != correo_anterior:

                    if self.id_edicion == self.usuario_actual:

                        raise PermissionError(
                            "No puedes cambiar tu propio correo."
                        )

                    self.servicio.cambiar_correo(
                        self.id_edicion,
                        nuevo_correo
                    )

                    cambios_guardados.append("correo")

                # ACTUALIZAR NOMBRE Y ROL

                if (
                    nombre != usuario.get("nombre")
                    or rol != usuario.get("rol")
                ):

                    self.servicio.actualizar_usuario(
                        self.id_edicion,
                        nombre,
                        rol
                    )

                    cambios_guardados.append(
                        "nombre y rol"
                    )

                if cambios_guardados:

                    mensaje = (
                        "Usuario actualizado correctamente."
                    )

                    if "correo" in cambios_guardados:

                        mensaje += (
                            " Verifica la confirmación "
                            "del nuevo correo."
                        )

                else:

                    mensaje = (
                        "No se realizaron cambios."
                    )

            # =====================================
            # LIMPIAR Y ACTUALIZAR INTERFAZ
            # =====================================

            self.id_edicion = None

            self.limpiar_formulario()

            self.formulario.visible = False

            self.buscador.value = ""

            self.filtro_rol.value = "Todos"

            self.filtro_estado.value = "Todos"

            if self.cargar_usuarios():

                self.mostrar_mensaje(
                    mensaje,
                    "#059669"
                )

        except Exception as error:

            mensaje_error = str(error)

            if cambios_guardados:

                mensaje_error += (
                    " Cambios ya guardados: "
                    + ", ".join(cambios_guardados)
                    + "."
                )

                self.cargar_usuarios()

            self.error_formulario.value = mensaje_error

            self.error_formulario.visible = True

        finally:

            self.boton_guardar.disabled = False

            self.page.update()

    # =====================================
    # CONFIRMAR OPERACIONES
    # =====================================

    def confirmar_accion(self, accion, usuario):

        nombre = usuario.get("nombre") or "Usuario"

        mensajes = {

            "desactivar": (
                f"¿Deseas desactivar la cuenta de {nombre}?"
            ),

            "reactivar": (
                f"¿Deseas reactivar la cuenta de {nombre}?"
            ),

            "recuperar_contrasena": (
                f"¿Deseas solicitar un correo de "
                f"recuperación para {nombre}?"
            )
        }

        self.formulario.visible = False

        self.limpiar_formulario()

        self.id_edicion = None

        self.mensaje.visible = False

        self.boton_confirmar = ft.Button(
            content="Confirmar",
            icon=ft.Icons.CHECK,
            bgcolor=(
                "#DC2626"
                if accion == "desactivar"
                else "#059669"
            ),
            color="#FFFFFF",
            on_click=lambda e:
                self.ejecutar_accion(
                    accion,
                    usuario.get("id")
                )
        )

        self.confirmacion.content = ft.Column(
            controls=[
                ft.Text(
                    "Confirmar operación",
                    size=20,
                    weight=ft.FontWeight.BOLD
                ),

                ft.Text(
                    mensajes.get(
                        accion,
                        "¿Deseas continuar?"
                    )
                ),

                ft.Row(
                    controls=[
                        self.boton_confirmar,

                        ft.Button(
                            content="Cancelar",
                            icon=ft.Icons.CLOSE,
                            on_click=self.cancelar_accion
                        )
                    ],
                    wrap=True
                )
            ],
            spacing=15
        )

        self.confirmacion.bgcolor = "#FFFFFF"

        self.confirmacion.padding = 20

        self.confirmacion.border_radius = 15

        self.confirmacion.visible = True

        self.page.update()

    # =====================================
    # EJECUTAR OPERACIONES
    # =====================================

    def ejecutar_accion(self, accion, id_usuario):

        self.boton_confirmar.disabled = True

        self.page.update()

        try:

            if accion == "desactivar":

                resultado = (
                    self.servicio.desactivar_usuario(
                        id_usuario
                    )
                )

            elif accion == "reactivar":

                resultado = (
                    self.servicio.reactivar_usuario(
                        id_usuario
                    )
                )

            elif accion == "recuperar_contrasena":

                resultado = (
                    self.servicio.recuperar_contrasena(
                        id_usuario
                    )
                )

            else:

                raise ValueError(
                    "La operación no es válida."
                )

            self.confirmacion.visible = False

            mensaje = (
                resultado.get("mensaje")
                or "Operación realizada correctamente."
            )

            if self.cargar_usuarios():

                self.mostrar_mensaje(
                    mensaje,
                    "#059669"
                )

        except Exception as error:

            self.mostrar_mensaje(
                str(error),
                "#DC2626"
            )

        finally:

            self.boton_confirmar.disabled = False

            self.page.update()

    # =====================================
    # CANCELAR OPERACION
    # =====================================

    def cancelar_accion(self, e):

        self.confirmacion.visible = False

        self.page.update()

    # =====================================
    # LIMPIAR FORMULARIO
    # =====================================

    def limpiar_formulario(self):

        self.campo_nombre.value = ""

        self.campo_correo.value = ""

        self.campo_contrasena.value = ""

        self.campo_confirmar.value = ""

        self.campo_rol.value = "Vendedor"

        self.error_formulario.value = ""

        self.error_formulario.visible = False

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

        if self.cargar_usuarios():

            self.mostrar_mensaje(
                "Lista de usuarios actualizada.",
                "#059669"
            )

    # =====================================
    # MOSTRAR MENSAJES
    # =====================================

    def mostrar_mensaje(self, mensaje, color):

        self.mensaje.value = mensaje

        self.mensaje.color = color

        self.mensaje.visible = True

        self.page.update()