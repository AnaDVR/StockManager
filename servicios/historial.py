from decimal import Decimal
from datetime import datetime, date, timedelta


class ServicioHistorial:

    def __init__(self, autenticacion):

        self.__autenticacion = autenticacion
        self.__base_datos = autenticacion.base_datos

    def verificar_acceso(self):

        if not self.__autenticacion.sesion_activa():

            raise PermissionError(
                "Debes iniciar sesión."
            )

        if not self.__autenticacion.verificar_permiso(
            "ver_historial"
        ):

            raise PermissionError(
                "No tienes permiso para consultar el historial."
            )

    def es_administrador(self):

        self.verificar_acceso()

        usuario = (
            self.__autenticacion.obtener_usuario_actual()
        )

        return usuario.obtener_rol() == "Administrador"

    def listar_ventas(
        self,
        folio=None,
        metodo_pago=None,
        fecha_inicio=None,
        fecha_fin=None
    ):

        self.verificar_acceso()

        consulta = (
            self.__base_datos
            .obtener_tabla("ventas")
            .select(
                "id,vendedor_id,fecha,subtotal,"
                "descuento,total,efectivo,cambio,"
                "metodo_pago,estado"
            )
        )

        if folio:

            try:

                folio = int(folio)

                if folio <= 0:
                    raise ValueError()

            except ValueError:

                raise ValueError(
                    "El folio debe ser un número positivo."
                )

            consulta = consulta.eq("id", folio)

        if metodo_pago and metodo_pago != "Todos":

            consulta = consulta.eq(
                "metodo_pago",
                metodo_pago
            )

        inicio = (
            date.fromisoformat(str(fecha_inicio))
            if fecha_inicio else None
        )

        fin = (
            date.fromisoformat(str(fecha_fin))
            if fecha_fin else None
        )

        if inicio and fin and inicio > fin:

            raise ValueError(
                "La fecha inicial no puede superar la final."
            )

        if inicio:

            consulta = consulta.gte(
                "fecha",
                f"{inicio.isoformat()}T00:00:00-06:00"
            )

        if fin:

            siguiente_dia = fin + timedelta(days=1)

            consulta = consulta.lt(
                "fecha",
                f"{siguiente_dia.isoformat()}T00:00:00-06:00"
            )

        respuesta = (
            consulta
            .order("fecha", desc=True)
            .execute()
        )

        return respuesta.data or []

    def obtener_venta(self, venta_id):

        self.verificar_acceso()

        respuesta = (
            self.__base_datos
            .obtener_tabla("ventas")
            .select(
                "id,vendedor_id,fecha,subtotal,"
                "descuento,total,efectivo,cambio,"
                "metodo_pago,estado"
            )
            .eq("id", venta_id)
            .limit(1)
            .execute()
        )

        ventas = respuesta.data or []

        if not ventas:

            raise ValueError(
                "Venta no encontrada o acceso no autorizado."
            )

        return ventas[0]

    def obtener_detalles(self, venta_id):

        self.verificar_acceso()

        self.obtener_venta(venta_id)

        respuesta = (
            self.__base_datos
            .obtener_tabla("detalle_ventas")
            .select(
                "id,venta_id,producto_codigo,"
                "cantidad,precio_unitario,subtotal"
            )
            .eq("venta_id", venta_id)
            .order("id")
            .execute()
        )

        detalles = respuesta.data or []

        for detalle in detalles:

            detalle["nombre_producto"] = (
                self.obtener_nombre_producto(
                    detalle["producto_codigo"]
                )
            )

        return detalles

    def obtener_nombre_producto(self, codigo):

        self.verificar_acceso()

        respuesta = (
            self.__base_datos
            .obtener_tabla("productos")
            .select("nombre")
            .eq("codigo", codigo)
            .limit(1)
            .execute()
        )

        productos = respuesta.data or []

        if productos:

            return productos[0]["nombre"]

        return f"Producto {codigo}"

    def obtener_nombre_vendedor(self, vendedor_id):

        self.verificar_acceso()

        if not vendedor_id:

            return "Usuario no identificado"

        respuesta = (
            self.__base_datos
            .obtener_tabla("perfiles")
            .select("nombre")
            .eq("id", vendedor_id)
            .limit(1)
            .execute()
        )

        perfiles = respuesta.data or []

        if perfiles:

            return perfiles[0]["nombre"]

        return "Nombre no disponible"

    def formatear_fecha(self, fecha):

        if not fecha:

            return "Sin fecha"

        try:

            fecha_convertida = datetime.fromisoformat(
                fecha.replace("Z", "+00:00")
            )

            fecha_local = fecha_convertida.astimezone()

            return fecha_local.strftime(
                "%d/%m/%Y %H:%M:%S"
            )

        except (ValueError, TypeError):

            return str(fecha)

    def obtener_resumen(self, ventas):

        completadas = [
            venta for venta in ventas
            if venta.get("estado") == "Completada"
        ]

        total_vendido = sum(
            (
                Decimal(str(venta["total"]))
                for venta in completadas
            ),
            Decimal("0.00")
        )

        total_descuentos = sum(
            (
                Decimal(str(venta.get("descuento") or 0))
                for venta in completadas
            ),
            Decimal("0.00")
        )

        return {
            "total_ventas": len(ventas),
            "ventas_completadas": len(completadas),
            "total_vendido": total_vendido,
            "total_descuentos": total_descuentos
        }

    def generar_ticket(self, venta_id):

        venta = self.obtener_venta(venta_id)

        detalles = self.obtener_detalles(venta_id)

        vendedor = self.obtener_nombre_vendedor(
            venta.get("vendedor_id")
        )

        lineas = [
            "=" * 34,
            "STOCKMANAGER".center(34),
            "TICKET DE VENTA".center(34),
            "=" * 34,
            f"Venta: #{venta['id']}",
            f"Fecha: {self.formatear_fecha(venta['fecha'])}",
            f"Vendedor: {vendedor}",
            "-" * 34
        ]

        for detalle in detalles:

            cantidad = detalle["cantidad"]

            precio = Decimal(
                str(detalle["precio_unitario"])
            )

            subtotal = Decimal(
                str(detalle["subtotal"])
            )

            lineas.append(
                detalle["nombre_producto"]
            )

            lineas.append(
                f"{cantidad} x ${precio:,.2f}"
                f" = ${subtotal:,.2f}"
            )

        subtotal = Decimal(
            str(venta["subtotal"])
        )

        descuento = Decimal(
            str(venta.get("descuento") or 0)
        )

        total = Decimal(
            str(venta["total"])
        )

        lineas.extend([
            "-" * 34,
            f"Subtotal:  ${subtotal:,.2f}",
            f"Descuento: ${descuento:,.2f}",
            f"TOTAL:     ${total:,.2f}",
            f"Pago: {venta['metodo_pago']}"
        ])

        if venta["metodo_pago"] == "Efectivo":

            efectivo = Decimal(
                str(venta.get("efectivo") or 0)
            )

            cambio = Decimal(
                str(venta.get("cambio") or 0)
            )

            lineas.extend([
                f"Efectivo: ${efectivo:,.2f}",
                f"Cambio:   ${cambio:,.2f}"
            ])

        lineas.extend([
            f"Estado: {venta['estado']}",
            "=" * 34,
            "Gracias por su compra".center(34),
            "=" * 34
        ])

        return "\n".join(lineas)