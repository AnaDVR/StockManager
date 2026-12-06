-- StockManager | endurecimiento posterior al respaldo
-- Aplicar primero en un proyecto de pruebas y comprobar ambos roles.
-- No elimina registros ni cambia el esquema de tablas.
BEGIN;


REVOKE ALL ON TABLE public.clientes, public.detalle_ventas, public.movimientos_inventario, public.perfiles, public.productos, public.proveedores, public.ventas FROM PUBLIC, anon;

REVOKE DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE public.clientes, public.detalle_ventas, public.movimientos_inventario, public.perfiles, public.productos, public.proveedores, public.ventas FROM authenticated;

REVOKE INSERT, UPDATE ON TABLE public.detalle_ventas, public.movimientos_inventario, public.ventas FROM authenticated;

REVOKE ALL ON SEQUENCE public.clientes_id_seq, public.detalle_ventas_id_seq, public.movimientos_inventario_id_seq, public.proveedores_id_seq, public.ventas_id_seq FROM PUBLIC, anon;

REVOKE SELECT, UPDATE ON SEQUENCE public.clientes_id_seq, public.detalle_ventas_id_seq, public.movimientos_inventario_id_seq, public.proveedores_id_seq, public.ventas_id_seq FROM authenticated;

REVOKE USAGE ON SEQUENCE public.detalle_ventas_id_seq, public.movimientos_inventario_id_seq, public.ventas_id_seq FROM authenticated;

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

    IF NOT public.usuario_activo() THEN
        RAISE EXCEPTION 'Usuario no autorizado o inactivo';
    END IF;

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

REVOKE ALL ON FUNCTION public.actualizar_perfil_usuario(uuid, text, text) FROM PUBLIC, anon;
GRANT EXECUTE ON FUNCTION public.actualizar_perfil_usuario(uuid, text, text) TO authenticated, service_role;

COMMIT;
