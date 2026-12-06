-- StockManager | respaldo de estructura inicial | 2026-12-05
-- Reconstruido a partir de metadatos y definiciones de Supabase.
-- Solo estructura. No incluye registros, cuentas, claves ni contrasenas.
-- Requiere un proyecto Supabase nuevo, con auth y roles gestionados existentes.
-- NO ejecutar en la base actual. Conserva permisos originales para documentacion.
-- Revisar y endurecer los permisos antes de usar en produccion.
-- La funcion de plataforma rls_auto_enable no se recrea.
-- Las columnas monetarias se reconstruyen con numeric(12,2);
-- confirmar precision y escala contra el proyecto original si se necesita
-- una copia exacta a nivel de catalogo.

BEGIN;
SET LOCAL search_path = public, pg_catalog;

-- 1. Tablas, claves, restricciones e identidades

CREATE TABLE public.clientes (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre text NOT NULL,
    telefono text,
    correo text,
    fecha_registro timestamptz DEFAULT now()
);

CREATE TABLE public.proveedores (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre text NOT NULL,
    telefono text,
    correo text,
    direccion text,
    empresa text,
    fecha_registro timestamptz DEFAULT now()
);

CREATE TABLE public.perfiles (
    id uuid PRIMARY KEY REFERENCES auth.users(id),
    nombre text NOT NULL,
    rol text NOT NULL CHECK (rol IN ('Administrador', 'Vendedor'))
);

CREATE TABLE public.productos (
    codigo text PRIMARY KEY,
    nombre text NOT NULL,
    categoria text NOT NULL,
    costo numeric(12,2) NOT NULL CHECK (costo >= 0),
    precio numeric(12,2) NOT NULL CHECK (precio > 0),
    stock integer NOT NULL DEFAULT 0 CHECK (stock >= 0),
    stock_minimo integer NOT NULL DEFAULT 5 CHECK (stock_minimo >= 0),
    tipo text NOT NULL CHECK (tipo IN ('Perecedero', 'No perecedero')),
    fecha_caducidad date,
    activo boolean NOT NULL DEFAULT true,
    fecha_registro timestamptz DEFAULT now()
);

CREATE TABLE public.ventas (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    vendedor_id uuid REFERENCES auth.users(id),
    fecha timestamptz DEFAULT now(),
    subtotal numeric(12,2) NOT NULL,
    descuento numeric(12,2) DEFAULT 0,
    total numeric(12,2) NOT NULL,
    efectivo numeric(12,2),
    cambio numeric(12,2),
    metodo_pago text NOT NULL,
    estado text DEFAULT 'Completada'
);

CREATE TABLE public.detalle_ventas (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    venta_id bigint NOT NULL REFERENCES public.ventas(id),
    producto_codigo text NOT NULL REFERENCES public.productos(codigo),
    cantidad integer NOT NULL CHECK (cantidad > 0),
    precio_unitario numeric(12,2) NOT NULL,
    costo_unitario numeric(12,2) NOT NULL,
    subtotal numeric(12,2) NOT NULL
);

CREATE TABLE public.movimientos_inventario (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    producto_codigo text NOT NULL REFERENCES public.productos(codigo),
    tipo text NOT NULL CHECK (tipo IN ('Entrada', 'Salida')),
    cantidad integer NOT NULL CHECK (cantidad > 0),
    motivo text,
    fecha timestamptz DEFAULT now(),
    usuario_id uuid REFERENCES auth.users(id)
);


-- 2. Funciones RPC y auxiliares


CREATE OR REPLACE FUNCTION public.usuario_activo()
 RETURNS boolean
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
    SELECT EXISTS (
        SELECT 1
        FROM auth.users AS u
        INNER JOIN public.perfiles AS p
            ON p.id = u.id
        WHERE u.id = auth.uid()
        AND (
            u.banned_until IS NULL
            OR u.banned_until <= now()
        )
        AND p.rol IN (
            'Administrador',
            'Vendedor'
        )
    );
$function$;

CREATE OR REPLACE FUNCTION public.es_administrador()
 RETURNS boolean
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
    SELECT
        public.usuario_activo()
        AND EXISTS (
            SELECT 1
            FROM public.perfiles
            WHERE id = auth.uid()
            AND rol = 'Administrador'
        );
$function$;

CREATE OR REPLACE FUNCTION public.actualizar_perfil_usuario(p_id uuid, p_nombre text, p_rol text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
DECLARE

    v_rol_actual text;
    v_nombre text;
    v_resultado jsonb;

BEGIN

    -- =====================================
    -- VERIFICAR SESION
    -- =====================================

    IF auth.uid() IS NULL THEN

        RAISE EXCEPTION
            'No existe una sesión activa';

    END IF;


    -- =====================================
    -- VERIFICAR ADMINISTRADOR
    -- =====================================

    SELECT rol
    INTO v_rol_actual
    FROM public.perfiles
    WHERE id = auth.uid();

    IF v_rol_actual IS DISTINCT FROM 'Administrador' THEN

        RAISE EXCEPTION
            'Solo el administrador puede editar usuarios';

    END IF;


    -- =====================================
    -- VALIDAR IDENTIFICADOR
    -- =====================================

    IF p_id IS NULL THEN

        RAISE EXCEPTION
            'El identificador del usuario es obligatorio';

    END IF;


    -- =====================================
    -- VALIDAR NOMBRE
    -- =====================================

    v_nombre := btrim(COALESCE(p_nombre, ''));

    IF v_nombre = '' THEN

        RAISE EXCEPTION
            'El nombre del usuario es obligatorio';

    END IF;


    -- =====================================
    -- VALIDAR ROL
    -- =====================================

    IF p_rol IS NULL
    OR p_rol NOT IN ('Administrador', 'Vendedor') THEN

        RAISE EXCEPTION
            'El rol seleccionado no es válido';

    END IF;


    -- =====================================
    -- PROTEGER CUENTA ADMINISTRATIVA
    -- =====================================

    IF p_id = auth.uid()
    AND p_rol <> 'Administrador' THEN

        RAISE EXCEPTION
            'No puedes quitar tu propio rol de administrador';

    END IF;


    -- =====================================
    -- ACTUALIZAR PERFIL
    -- =====================================

    UPDATE public.perfiles
    SET
        nombre = v_nombre,
        rol = p_rol
    WHERE id = p_id

    RETURNING jsonb_build_object(
        'exito', true,
        'id', id,
        'nombre', nombre,
        'rol', rol,
        'mensaje', 'Usuario actualizado correctamente'
    )

    INTO v_resultado;


    -- =====================================
    -- VERIFICAR ACTUALIZACION
    -- =====================================

    IF NOT FOUND THEN

        RAISE EXCEPTION
            'El usuario seleccionado no existe';

    END IF;


    RETURN v_resultado;

END;
$function$;

CREATE OR REPLACE FUNCTION public.obtener_productos_administrador(p_incluir_inactivos boolean DEFAULT false)
 RETURNS SETOF productos
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
BEGIN

    IF NOT public.usuario_activo() THEN
        RAISE EXCEPTION 'Usuario desactivado o no autorizado'
        USING ERRCODE = '42501';
    END IF;



    IF auth.uid() IS NULL THEN
        RAISE EXCEPTION 'Debes iniciar sesión';
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM public.perfiles
        WHERE id = auth.uid()
        AND rol = 'Administrador'
    ) THEN
        RAISE EXCEPTION
            'Operación exclusiva del administrador'
            USING ERRCODE = '42501';
    END IF;

    RETURN QUERY

    SELECT p.*
    FROM public.productos AS p

    WHERE (
        p_incluir_inactivos = true
        OR p.activo = true
    )

    ORDER BY p.nombre;

END;
$function$;

CREATE OR REPLACE FUNCTION public.obtener_reportes_financieros(p_fecha_inicio date DEFAULT NULL::date, p_fecha_fin date DEFAULT NULL::date)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
DECLARE
    v_usuario uuid;
    v_rol text;
    v_resultado jsonb;
BEGIN

    IF NOT public.usuario_activo() THEN
        RAISE EXCEPTION 'Usuario desactivado o no autorizado'
        USING ERRCODE = '42501';
    END IF;



    v_usuario := auth.uid();

    IF v_usuario IS NULL THEN
        RAISE EXCEPTION 'Debes iniciar sesión';
    END IF;

    SELECT rol
    INTO v_rol
    FROM public.perfiles
    WHERE id = v_usuario;

    IF v_rol IS DISTINCT FROM 'Administrador' THEN
        RAISE EXCEPTION
            'No tienes permiso para consultar reportes financieros';
    END IF;

    IF p_fecha_inicio IS NOT NULL
       AND p_fecha_fin IS NOT NULL
       AND p_fecha_inicio > p_fecha_fin THEN

        RAISE EXCEPTION 'Rango de fechas inválido';

    END IF;

    WITH ventas_filtradas AS (

        SELECT *
        FROM public.ventas
        WHERE estado = 'Completada'

        AND (
            p_fecha_inicio IS NULL
            OR (fecha AT TIME ZONE 'America/Mexico_City')::date
                >= p_fecha_inicio
        )

        AND (
            p_fecha_fin IS NULL
            OR (fecha AT TIME ZONE 'America/Mexico_City')::date
                <= p_fecha_fin
        )

    ),

    detalles_filtrados AS (

        SELECT d.*
        FROM public.detalle_ventas d
        INNER JOIN ventas_filtradas v
            ON v.id = d.venta_id

    ),

    resumen_ventas AS (

        SELECT
            COUNT(*) AS total_ventas,
            COALESCE(SUM(subtotal), 0) AS subtotal,
            COALESCE(SUM(descuento), 0) AS descuentos,
            COALESCE(SUM(total), 0) AS ingresos
        FROM ventas_filtradas

    ),

    resumen_costos AS (

        SELECT
            COALESCE(
                SUM(cantidad * costo_unitario), 0
            ) AS costos,

            COALESCE(
                SUM(cantidad), 0
            ) AS unidades_vendidas

        FROM detalles_filtrados

    ),

    productos_vendidos AS (

        SELECT
            d.producto_codigo AS codigo,
            p.nombre,
            SUM(d.cantidad) AS unidades,
            SUM(d.subtotal) AS importe,
            SUM(d.cantidad * d.costo_unitario) AS costo

        FROM detalles_filtrados d

        INNER JOIN public.productos p
            ON p.codigo = d.producto_codigo

        GROUP BY d.producto_codigo, p.nombre

        ORDER BY unidades DESC, d.producto_codigo

    ),

    ventas_diarias AS (

        SELECT
            (fecha AT TIME ZONE
                'America/Mexico_City')::date AS dia,

            COUNT(*) AS ventas,
            SUM(total) AS ingresos

        FROM ventas_filtradas

        GROUP BY 1

        ORDER BY 1

    ),

    metodos_pago AS (

        SELECT
            metodo_pago,
            COUNT(*) AS ventas,
            SUM(total) AS importe

        FROM ventas_filtradas

        GROUP BY metodo_pago

    )

    SELECT jsonb_build_object(

        'total_ventas', rv.total_ventas,

        'subtotal', rv.subtotal,

        'descuentos', rv.descuentos,

        'ingresos', rv.ingresos,

        'costos', rc.costos,

        'ganancia_bruta',
            rv.ingresos - rc.costos,

        'unidades_vendidas',
            rc.unidades_vendidas,

        'margen_bruto',

            CASE
                WHEN rv.ingresos > 0 THEN
                    ROUND(
                        (
                            (rv.ingresos - rc.costos)
                            / rv.ingresos
                        ) * 100,
                        2
                    )
                ELSE 0
            END,

        'ticket_promedio',

            CASE
                WHEN rv.total_ventas > 0 THEN
                    ROUND(
                        rv.ingresos / rv.total_ventas,
                        2
                    )
                ELSE 0
            END,

        'productos_mas_vendidos',

            COALESCE(
                (
                    SELECT jsonb_agg(
                        to_jsonb(pv)
                        ORDER BY pv.unidades DESC, pv.codigo
                    )
                    FROM productos_vendidos pv
                ),
                '[]'::jsonb
            ),

        'ventas_diarias',

            COALESCE(
                (
                    SELECT jsonb_agg(
                        to_jsonb(vd)
                        ORDER BY vd.dia
                    )
                    FROM ventas_diarias vd
                ),
                '[]'::jsonb
            ),

        'metodos_pago',

            COALESCE(
                (
                    SELECT jsonb_agg(to_jsonb(mp))
                    FROM metodos_pago mp
                ),
                '[]'::jsonb
            )

    )

    INTO v_resultado

    FROM resumen_ventas rv

    CROSS JOIN resumen_costos rc;

    RETURN v_resultado;

END;
$function$;

CREATE OR REPLACE FUNCTION public.obtener_usuarios()
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
DECLARE

    v_rol text;
    v_resultado jsonb;

BEGIN

    IF NOT public.usuario_activo() THEN
        RAISE EXCEPTION 'Usuario desactivado o no autorizado'
        USING ERRCODE = '42501';
    END IF;



    -- Verificar sesión activa

    IF auth.uid() IS NULL THEN

        RAISE EXCEPTION
            'No existe una sesión activa';

    END IF;


    -- Obtener rol del usuario actual

    SELECT rol
    INTO v_rol
    FROM public.perfiles
    WHERE id = auth.uid();


    -- Verificar permisos de administrador

    IF v_rol IS DISTINCT FROM 'Administrador' THEN

        RAISE EXCEPTION
            'Solo el administrador puede consultar usuarios';

    END IF;


    -- Consultar usuarios y perfiles

    SELECT COALESCE(
        jsonb_agg(
            jsonb_build_object(
                'id', u.id,
                'nombre', p.nombre,
                'correo', u.email,
                'rol', p.rol,
                'fecha_registro', u.created_at,
                'ultimo_acceso', u.last_sign_in_at,
                'activo', (
                    u.banned_until IS NULL
                    OR u.banned_until <= now()
                )
            )
            ORDER BY p.nombre
        ),
        '[]'::jsonb
    )
    INTO v_resultado

    FROM auth.users AS u

    INNER JOIN public.perfiles AS p
        ON p.id = u.id;


    RETURN v_resultado;

END;
$function$;

CREATE OR REPLACE FUNCTION public.registrar_movimiento_inventario(p_codigo text, p_tipo text, p_cantidad integer, p_motivo text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
DECLARE
    v_usuario uuid;
    v_rol text;
    v_stock_actual integer;
    v_stock_nuevo integer;
    v_activo boolean;
    v_movimiento_id bigint;
BEGIN

    IF NOT public.usuario_activo() THEN
        RAISE EXCEPTION 'Usuario desactivado o no autorizado'
        USING ERRCODE = '42501';
    END IF;



    -- 1. Identificar al usuario autenticado.

    v_usuario := auth.uid();

    IF v_usuario IS NULL THEN
        RAISE EXCEPTION 'Debes iniciar sesión';
    END IF;

    -- 2. Verificar el rol del usuario.

    SELECT rol
    INTO v_rol
    FROM public.perfiles
    WHERE id = v_usuario;

    IF v_rol IS DISTINCT FROM 'Administrador' THEN
        RAISE EXCEPTION
            'Operación exclusiva del administrador';
    END IF;

    -- 3. Validar los datos recibidos.

    IF p_codigo IS NULL OR trim(p_codigo) = '' THEN
        RAISE EXCEPTION
            'El código del producto es obligatorio';
    END IF;

    IF p_tipo IS NULL
       OR p_tipo NOT IN ('Entrada', 'Salida') THEN

        RAISE EXCEPTION
            'Tipo de movimiento inválido';
    END IF;

    IF p_cantidad IS NULL OR p_cantidad <= 0 THEN
        RAISE EXCEPTION
            'La cantidad debe ser mayor a cero';
    END IF;

    IF p_motivo IS NULL OR trim(p_motivo) = '' THEN
        RAISE EXCEPTION
            'El motivo es obligatorio';
    END IF;

    -- 4. Consultar y bloquear temporalmente el producto.

    SELECT stock, activo
    INTO v_stock_actual, v_activo
    FROM public.productos
    WHERE codigo = trim(p_codigo)
    FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION
            'Producto no encontrado';
    END IF;

    IF v_activo IS DISTINCT FROM TRUE THEN
        RAISE EXCEPTION
            'El producto está desactivado';
    END IF;

    -- 5. Calcular las nuevas existencias.

    IF p_tipo = 'Entrada' THEN

        v_stock_nuevo :=
            v_stock_actual + p_cantidad;

    ELSE

        IF p_cantidad > v_stock_actual THEN
            RAISE EXCEPTION
                'Existencias insuficientes';
        END IF;

        v_stock_nuevo :=
            v_stock_actual - p_cantidad;

    END IF;

    -- 6. Actualizar las existencias.

    UPDATE public.productos
    SET stock = v_stock_nuevo
    WHERE codigo = trim(p_codigo);

    -- 7. Registrar el movimiento.

    INSERT INTO public.movimientos_inventario (
        producto_codigo,
        tipo,
        cantidad,
        motivo,
        fecha,
        usuario_id
    )
    VALUES (
        trim(p_codigo),
        p_tipo,
        p_cantidad,
        trim(p_motivo),
        now(),
        v_usuario
    )
    RETURNING id INTO v_movimiento_id;

    -- 8. Devolver el resultado.

    RETURN jsonb_build_object(
        'exito', true,
        'movimiento_id', v_movimiento_id,
        'producto_codigo', trim(p_codigo),
        'tipo', p_tipo,
        'cantidad', p_cantidad,
        'stock_anterior', v_stock_actual,
        'stock_actual', v_stock_nuevo,
        'mensaje', 'Movimiento registrado correctamente'
    );

END;
$function$;

CREATE OR REPLACE FUNCTION public.registrar_venta(p_productos jsonb, p_metodo_pago text, p_efectivo numeric DEFAULT NULL::numeric, p_descuento numeric DEFAULT 0)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$

DECLARE

    v_usuario uuid;
    v_rol text;
    v_venta_id bigint;

    v_item jsonb;
    v_producto record;

    v_codigo text;
    v_cantidad integer;

    v_subtotal numeric := 0;
    v_total numeric := 0;
    v_cambio numeric := NULL;
    v_importe numeric;

    v_detalles jsonb := '[]'::jsonb;

BEGIN

    IF NOT public.usuario_activo() THEN
        RAISE EXCEPTION 'Usuario desactivado o no autorizado'
        USING ERRCODE = '42501';
    END IF;



    -- 1. Verificar usuario autenticado.

    v_usuario := auth.uid();

    IF v_usuario IS NULL THEN
        RAISE EXCEPTION 'Debes iniciar sesión';
    END IF;

    SELECT rol
    INTO v_rol
    FROM public.perfiles
    WHERE id = v_usuario;

    IF v_rol IS NULL
       OR v_rol NOT IN ('Administrador', 'Vendedor')
    THEN
        RAISE EXCEPTION 'Usuario no autorizado';
    END IF;


    -- 2. Validar carrito.

    IF p_productos IS NULL
       OR jsonb_typeof(p_productos) IS DISTINCT FROM 'array'
    THEN
        RAISE EXCEPTION 'Carrito inválido';
    END IF;

    IF jsonb_array_length(p_productos) = 0 THEN
        RAISE EXCEPTION 'El carrito está vacío';
    END IF;


    -- 3. Validar método de pago.

    IF p_metodo_pago IS NULL
       OR p_metodo_pago NOT IN (
           'Efectivo',
           'Tarjeta de débito',
           'Tarjeta de crédito',
           'Transferencia'
       )
    THEN
        RAISE EXCEPTION 'Método de pago inválido';
    END IF;


    -- 4. Validar descuento.

    IF p_descuento IS NULL
       OR p_descuento::text IN ('NaN', 'Infinity', '-Infinity')
       OR p_descuento < 0
       OR p_descuento <> round(p_descuento, 2)
    THEN
        RAISE EXCEPTION 'Descuento inválido';
    END IF;

    IF v_rol = 'Vendedor' AND p_descuento > 0 THEN
        RAISE EXCEPTION 'Solo el administrador puede aplicar descuentos';
    END IF;


    -- 5. Validar los productos del carrito.

    FOR v_item IN
        SELECT value
        FROM jsonb_array_elements(p_productos)
    LOOP

        v_codigo := trim(v_item->>'codigo');

        IF v_codigo IS NULL OR v_codigo = '' THEN
            RAISE EXCEPTION 'Código de producto inválido';
        END IF;

        IF (v_item->>'cantidad') IS NULL
           OR (v_item->>'cantidad') !~ '^[1-9][0-9]*$'
        THEN
            RAISE EXCEPTION 'Cantidad inválida';
        END IF;

        v_cantidad := (v_item->>'cantidad')::integer;

    END LOOP;


    -- 6. Agrupar productos repetidos y bloquear existencias.

    FOR v_codigo, v_cantidad IN

        SELECT
            trim(item->>'codigo'),
            SUM((item->>'cantidad')::integer)::integer
        FROM jsonb_array_elements(p_productos) AS t(item)
        GROUP BY trim(item->>'codigo')
        ORDER BY trim(item->>'codigo')

    LOOP

        SELECT
            codigo,
            nombre,
            precio,
            costo,
            stock,
            activo,
            tipo,
            fecha_caducidad
        INTO v_producto
        FROM public.productos
        WHERE codigo = v_codigo
        FOR UPDATE;

        IF NOT FOUND THEN
            RAISE EXCEPTION
                'Producto no encontrado: %', v_codigo;
        END IF;

        IF v_producto.activo IS DISTINCT FROM TRUE THEN
            RAISE EXCEPTION
                'Producto desactivado: %',
                v_producto.nombre;
        END IF;

        IF v_producto.stock IS NULL
           OR v_producto.stock < v_cantidad
        THEN
            RAISE EXCEPTION
                'Existencias insuficientes para %',
                v_producto.nombre;
        END IF;

        IF v_producto.tipo = 'Perecedero'
           AND (
               v_producto.fecha_caducidad IS NULL
               OR v_producto.fecha_caducidad <
                  (now() AT TIME ZONE 'America/Mexico_City')::date
           )
        THEN
            RAISE EXCEPTION
                'Producto caducado o sin fecha válida: %',
                v_producto.nombre;
        END IF;


        -- Calcular utilizando el precio de Supabase.

        v_importe := round(
            v_producto.precio * v_cantidad,
            2
        );

        v_subtotal := v_subtotal + v_importe;

        v_detalles := v_detalles || jsonb_build_array(
            jsonb_build_object(
                'codigo', v_producto.codigo,
                'nombre', v_producto.nombre,
                'cantidad', v_cantidad,
                'precio_unitario', v_producto.precio,
                'costo_unitario', v_producto.costo,
                'subtotal', v_importe
            )
        );

    END LOOP;


    -- 7. Calcular total.

    IF p_descuento > v_subtotal THEN
        RAISE EXCEPTION
            'El descuento supera el subtotal';
    END IF;

    v_total := v_subtotal - p_descuento;


    -- 8. Validar efectivo y calcular cambio.

    IF p_metodo_pago = 'Efectivo' THEN

        IF p_efectivo IS NULL
           OR p_efectivo::text IN ('NaN', 'Infinity', '-Infinity')
           OR p_efectivo < v_total
           OR p_efectivo <> round(p_efectivo, 2)
        THEN
            RAISE EXCEPTION
                'Efectivo insuficiente o inválido';
        END IF;

        v_cambio := p_efectivo - v_total;

    ELSE

        p_efectivo := NULL;
        v_cambio := NULL;

    END IF;


    -- 9. Registrar venta.

    INSERT INTO public.ventas (
        vendedor_id,
        fecha,
        subtotal,
        descuento,
        total,
        efectivo,
        cambio,
        metodo_pago,
        estado
    )
    VALUES (
        v_usuario,
        now(),
        v_subtotal,
        p_descuento,
        v_total,
        p_efectivo,
        v_cambio,
        p_metodo_pago,
        'Completada'
    )
    RETURNING id INTO v_venta_id;


    -- 10. Registrar detalles y descontar existencias.

    FOR v_item IN
        SELECT value
        FROM jsonb_array_elements(v_detalles)
    LOOP

        v_codigo := v_item->>'codigo';

        v_cantidad := (v_item->>'cantidad')::integer;

        INSERT INTO public.detalle_ventas (
            venta_id,
            producto_codigo,
            cantidad,
            precio_unitario,
            costo_unitario,
            subtotal
        )
        VALUES (
            v_venta_id,
            v_codigo,
            v_cantidad,
            (v_item->>'precio_unitario')::numeric,
            (v_item->>'costo_unitario')::numeric,
            (v_item->>'subtotal')::numeric
        );


        UPDATE public.productos
        SET stock = stock - v_cantidad
        WHERE codigo = v_codigo;


        -- 11. Registrar movimiento de inventario.

        INSERT INTO public.movimientos_inventario (
            producto_codigo,
            tipo,
            cantidad,
            motivo,
            fecha,
            usuario_id
        )
        VALUES (
            v_codigo,
            'Salida',
            v_cantidad,
            'Venta #' || v_venta_id,
            now(),
            v_usuario
        );

    END LOOP;


    -- 12. Devolver resultado sin revelar costos.

    RETURN jsonb_build_object(
        'exito', true,
        'venta_id', v_venta_id,
        'subtotal', v_subtotal,
        'descuento', p_descuento,
        'total', v_total,
        'efectivo', p_efectivo,
        'cambio', v_cambio,
        'metodo_pago', p_metodo_pago,
        'fecha', now(),
        'productos', (
            SELECT jsonb_agg(value - 'costo_unitario')
            FROM jsonb_array_elements(v_detalles)
        ),
        'mensaje', 'Venta registrada correctamente'
    );

END;

$function$;

-- 3. Activar RLS
ALTER TABLE public.clientes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.detalle_ventas ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.movimientos_inventario ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.perfiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.productos ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.proveedores ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ventas ENABLE ROW LEVEL SECURITY;

-- 4. Politicas RLS


CREATE POLICY "Administrador actualiza clientes" ON public.clientes
AS PERMISSIVE FOR UPDATE TO authenticated
USING ((EXISTS ( SELECT 1
   FROM perfiles
  WHERE ((perfiles.id = auth.uid()) AND (perfiles.rol = 'Administrador'::text)))))
WITH CHECK ((EXISTS ( SELECT 1
   FROM perfiles
  WHERE ((perfiles.id = auth.uid()) AND (perfiles.rol = 'Administrador'::text)))));

CREATE POLICY "Administrador consulta clientes" ON public.clientes
AS PERMISSIVE FOR SELECT TO authenticated
USING ((EXISTS ( SELECT 1
   FROM perfiles
  WHERE ((perfiles.id = auth.uid()) AND (perfiles.rol = 'Administrador'::text)))));

CREATE POLICY "Administrador registra clientes" ON public.clientes
AS PERMISSIVE FOR INSERT TO authenticated
WITH CHECK ((EXISTS ( SELECT 1
   FROM perfiles
  WHERE ((perfiles.id = auth.uid()) AND (perfiles.rol = 'Administrador'::text)))));

CREATE POLICY "Requerir usuario activo" ON public.clientes
AS RESTRICTIVE FOR ALL TO authenticated
USING (( SELECT usuario_activo() AS usuario_activo))
WITH CHECK (( SELECT usuario_activo() AS usuario_activo));

CREATE POLICY "Consultar detalles segun rol" ON public.detalle_ventas
AS PERMISSIVE FOR SELECT TO authenticated
USING ((EXISTS ( SELECT 1
   FROM ventas v
  WHERE ((v.id = detalle_ventas.venta_id) AND ((v.vendedor_id = auth.uid()) OR (EXISTS ( SELECT 1
           FROM perfiles
          WHERE ((perfiles.id = auth.uid()) AND (perfiles.rol = 'Administrador'::text)))))))));

CREATE POLICY "Requerir usuario activo" ON public.detalle_ventas
AS RESTRICTIVE FOR ALL TO authenticated
USING (( SELECT usuario_activo() AS usuario_activo))
WITH CHECK (( SELECT usuario_activo() AS usuario_activo));

CREATE POLICY "Administrador puede consultar movimientos" ON public.movimientos_inventario
AS PERMISSIVE FOR SELECT TO authenticated
USING ((EXISTS ( SELECT 1
   FROM perfiles
  WHERE ((perfiles.id = auth.uid()) AND (perfiles.rol = 'Administrador'::text)))));

CREATE POLICY "Requerir usuario activo" ON public.movimientos_inventario
AS RESTRICTIVE FOR ALL TO authenticated
USING (( SELECT usuario_activo() AS usuario_activo))
WITH CHECK (( SELECT usuario_activo() AS usuario_activo));

CREATE POLICY "Administrador consulta perfiles" ON public.perfiles
AS PERMISSIVE FOR SELECT TO authenticated
USING (( SELECT es_administrador() AS es_administrador));

CREATE POLICY "Consultar perfil propio" ON public.perfiles
AS PERMISSIVE FOR SELECT TO authenticated
USING ((id = auth.uid()));

CREATE POLICY "Requerir usuario activo" ON public.perfiles
AS RESTRICTIVE FOR ALL TO authenticated
USING (( SELECT usuario_activo() AS usuario_activo))
WITH CHECK (( SELECT usuario_activo() AS usuario_activo));

CREATE POLICY "Administrador actualiza productos" ON public.productos
AS PERMISSIVE FOR UPDATE TO authenticated
USING ((EXISTS ( SELECT 1
   FROM perfiles
  WHERE ((perfiles.id = auth.uid()) AND (perfiles.rol = 'Administrador'::text)))))
WITH CHECK ((EXISTS ( SELECT 1
   FROM perfiles
  WHERE ((perfiles.id = auth.uid()) AND (perfiles.rol = 'Administrador'::text)))));

CREATE POLICY "Administrador registra productos" ON public.productos
AS PERMISSIVE FOR INSERT TO authenticated
WITH CHECK ((EXISTS ( SELECT 1
   FROM perfiles
  WHERE ((perfiles.id = auth.uid()) AND (perfiles.rol = 'Administrador'::text)))));

CREATE POLICY "Consultar productos segun rol" ON public.productos
AS PERMISSIVE FOR SELECT TO authenticated
USING ((EXISTS ( SELECT 1
   FROM perfiles
  WHERE ((perfiles.id = auth.uid()) AND ((perfiles.rol = 'Administrador'::text) OR ((perfiles.rol = 'Vendedor'::text) AND (productos.activo = true)))))));

CREATE POLICY "Requerir usuario activo" ON public.productos
AS RESTRICTIVE FOR ALL TO authenticated
USING (( SELECT usuario_activo() AS usuario_activo))
WITH CHECK (( SELECT usuario_activo() AS usuario_activo));

CREATE POLICY "Administrador actualiza proveedores" ON public.proveedores
AS PERMISSIVE FOR UPDATE TO authenticated
USING ((EXISTS ( SELECT 1
   FROM perfiles
  WHERE ((perfiles.id = auth.uid()) AND (perfiles.rol = 'Administrador'::text)))))
WITH CHECK ((EXISTS ( SELECT 1
   FROM perfiles
  WHERE ((perfiles.id = auth.uid()) AND (perfiles.rol = 'Administrador'::text)))));

CREATE POLICY "Administrador consulta proveedores" ON public.proveedores
AS PERMISSIVE FOR SELECT TO authenticated
USING ((EXISTS ( SELECT 1
   FROM perfiles
  WHERE ((perfiles.id = auth.uid()) AND (perfiles.rol = 'Administrador'::text)))));

CREATE POLICY "Administrador registra proveedores" ON public.proveedores
AS PERMISSIVE FOR INSERT TO authenticated
WITH CHECK ((EXISTS ( SELECT 1
   FROM perfiles
  WHERE ((perfiles.id = auth.uid()) AND (perfiles.rol = 'Administrador'::text)))));

CREATE POLICY "Requerir usuario activo" ON public.proveedores
AS RESTRICTIVE FOR ALL TO authenticated
USING (( SELECT usuario_activo() AS usuario_activo))
WITH CHECK (( SELECT usuario_activo() AS usuario_activo));

CREATE POLICY "Consultar ventas segun rol" ON public.ventas
AS PERMISSIVE FOR SELECT TO authenticated
USING (((vendedor_id = auth.uid()) OR (EXISTS ( SELECT 1
   FROM perfiles
  WHERE ((perfiles.id = auth.uid()) AND (perfiles.rol = 'Administrador'::text))))));

CREATE POLICY "Requerir usuario activo" ON public.ventas
AS RESTRICTIVE FOR ALL TO authenticated
USING (( SELECT usuario_activo() AS usuario_activo))
WITH CHECK (( SELECT usuario_activo() AS usuario_activo));

-- 5. Permisos originales de tablas y columnas
-- ATENCION: TRUNCATE no esta protegido por RLS. Estos grants son historicos.


REVOKE ALL ON TABLE public.clientes FROM PUBLIC, anon, authenticated;
GRANT ALL ON TABLE public.clientes TO postgres, service_role;

GRANT ALL ON TABLE public.clientes TO anon, authenticated;

REVOKE ALL ON TABLE public.detalle_ventas FROM PUBLIC, anon, authenticated;
GRANT ALL ON TABLE public.detalle_ventas TO postgres, service_role;

GRANT DELETE, INSERT, REFERENCES, TRIGGER, TRUNCATE, UPDATE ON TABLE public.detalle_ventas TO anon, authenticated;

GRANT SELECT (id, venta_id, producto_codigo, cantidad, precio_unitario, subtotal) ON TABLE public.detalle_ventas TO authenticated;

REVOKE ALL ON TABLE public.movimientos_inventario FROM PUBLIC, anon, authenticated;
GRANT ALL ON TABLE public.movimientos_inventario TO postgres, service_role;

GRANT ALL ON TABLE public.movimientos_inventario TO anon, authenticated;

REVOKE ALL ON TABLE public.perfiles FROM PUBLIC, anon, authenticated;
GRANT ALL ON TABLE public.perfiles TO postgres, service_role;

GRANT REFERENCES, SELECT, TRIGGER ON TABLE public.perfiles TO anon, authenticated;

REVOKE ALL ON TABLE public.productos FROM PUBLIC, anon, authenticated;
GRANT ALL ON TABLE public.productos TO postgres, service_role;

GRANT DELETE, INSERT, REFERENCES, TRIGGER, TRUNCATE ON TABLE public.productos TO anon, authenticated;

GRANT SELECT (codigo, nombre, categoria, precio, stock, stock_minimo, tipo, fecha_caducidad, activo, fecha_registro) ON TABLE public.productos TO authenticated;

GRANT UPDATE (nombre, categoria, costo, precio, stock_minimo, tipo, fecha_caducidad, activo) ON TABLE public.productos TO authenticated;

REVOKE ALL ON TABLE public.proveedores FROM PUBLIC, anon, authenticated;
GRANT ALL ON TABLE public.proveedores TO postgres, service_role;

GRANT ALL ON TABLE public.proveedores TO anon, authenticated;

REVOKE ALL ON TABLE public.ventas FROM PUBLIC, anon, authenticated;
GRANT ALL ON TABLE public.ventas TO postgres, service_role;

GRANT ALL ON TABLE public.ventas TO anon, authenticated;

-- 6. Permisos de secuencias

GRANT ALL ON SEQUENCE public.clientes_id_seq TO postgres, anon, authenticated, service_role;

GRANT ALL ON SEQUENCE public.detalle_ventas_id_seq TO postgres, anon, authenticated, service_role;

GRANT ALL ON SEQUENCE public.movimientos_inventario_id_seq TO postgres, anon, authenticated, service_role;

GRANT ALL ON SEQUENCE public.proveedores_id_seq TO postgres, anon, authenticated, service_role;

GRANT ALL ON SEQUENCE public.ventas_id_seq TO postgres, anon, authenticated, service_role;

-- 7. Permisos de ejecucion de funciones propias

REVOKE ALL ON FUNCTION public.usuario_activo() FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.usuario_activo() TO authenticated, service_role;

REVOKE ALL ON FUNCTION public.es_administrador() FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.es_administrador() TO authenticated, service_role;

REVOKE ALL ON FUNCTION public.actualizar_perfil_usuario(uuid, text, text) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.actualizar_perfil_usuario(uuid, text, text) TO authenticated, service_role;

REVOKE ALL ON FUNCTION public.obtener_productos_administrador(boolean) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.obtener_productos_administrador(boolean) TO authenticated, service_role;

REVOKE ALL ON FUNCTION public.obtener_reportes_financieros(date, date) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.obtener_reportes_financieros(date, date) TO authenticated, service_role;

REVOKE ALL ON FUNCTION public.obtener_usuarios() FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.obtener_usuarios() TO authenticated, service_role;

REVOKE ALL ON FUNCTION public.registrar_movimiento_inventario(text, text, integer, text) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.registrar_movimiento_inventario(text, text, integer, text) TO authenticated, service_role;

REVOKE ALL ON FUNCTION public.registrar_venta(jsonb, text, numeric, numeric) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.registrar_venta(jsonb, text, numeric, numeric) TO authenticated, service_role;

COMMIT;
