import "jsr:@supabase/functions-js/edge-runtime.d.ts";

import { createClient } from "npm:@supabase/supabase-js@2";


// =========================================
// RESPUESTAS JSON
// =========================================

function responder(
  datos: Record<string, unknown>,
  estado = 200
) {
  return new Response(
    JSON.stringify(datos),
    {
      status: estado,
      headers: {
        "Content-Type": "application/json"
      }
    }
  );
}


// =========================================
// FUNCION PRINCIPAL
// =========================================

Deno.serve(async (req: Request) => {

  try {

    if (req.method !== "POST") {

      return responder(
        { error: "Método no permitido" },
        405
      );
    }


    // =====================================
    // VARIABLES DEL SERVIDOR
    // =====================================

    const supabaseUrl = Deno.env.get(
      "SUPABASE_URL"
    );

    const serviceRoleKey = Deno.env.get(
      "SUPABASE_SERVICE_ROLE_KEY"
    );

    const anonKey = Deno.env.get(
      "SUPABASE_ANON_KEY"
    );

    if (!supabaseUrl || !serviceRoleKey || !anonKey) {

      return responder(
        { error: "Configuración del servidor incompleta" },
        500
      );
    }


    // =====================================
    // VERIFICAR TOKEN
    // =====================================

    const autorizacion = req.headers.get(
      "Authorization"
    );

    if (!autorizacion?.startsWith("Bearer ")) {

      return responder(
        { error: "No existe una sesión válida" },
        401
      );
    }

    const token = autorizacion.slice(7);

    const clienteSesion = createClient(
      supabaseUrl,
      anonKey,
      {
        auth: {
          persistSession: false,
          autoRefreshToken: false
        }
      }
    );

    const {
      data: { user },
      error: errorSesion
    } = await clienteSesion.auth.getUser(token);

    if (errorSesion || !user) {

      return responder(
        { error: "Sesión inválida o expirada" },
        401
      );
    }


    // =====================================
    // CLIENTE ADMINISTRATIVO
    // =====================================

    const supabaseAdmin = createClient(
      supabaseUrl,
      serviceRoleKey,
      {
        auth: {
          persistSession: false,
          autoRefreshToken: false
        }
      }
    );


    // =====================================
    // VERIFICAR ROL
    // =====================================

    const {
      data: perfil,
      error: errorPerfil
    } = await supabaseAdmin
      .from("perfiles")
      .select("rol")
      .eq("id", user.id)
      .single();

    if (
      errorPerfil ||
      perfil?.rol !== "Administrador"
    ) {

      return responder(
        {
          error: "Solo el administrador puede gestionar usuarios"
        },
        403
      );
    }

    const bloqueoActual = user.banned_until;

    if (
      bloqueoActual &&
      new Date(bloqueoActual).getTime() > Date.now()
    ) {

      return responder(
        { error: "La cuenta está desactivada" },
        403
      );
    }


    // =====================================
    // OBTENER SOLICITUD
    // =====================================

    const datos = await req.json();

    const accion = String(
      datos.accion ?? ""
    ).trim();


    // =====================================
    // REGISTRAR USUARIO
    // =====================================

    if (accion === "crear") {

      const nombre = String(
        datos.nombre ?? ""
      ).trim();

      const correo = String(
        datos.correo ?? ""
      ).trim().toLowerCase();

      const contrasena = String(
        datos.contrasena ?? ""
      );

      const rol = String(
        datos.rol ?? ""
      );

      if (!nombre || !correo || !contrasena) {

        return responder(
          { error: "Completa todos los campos obligatorios" },
          400
        );
      }

      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(correo)) {

        return responder(
          { error: "El correo electrónico no es válido" },
          400
        );
      }

      if (contrasena.length < 8) {

        return responder(
          {
            error: "La contraseña debe tener al menos 8 caracteres"
          },
          400
        );
      }

      if (!["Administrador", "Vendedor"].includes(rol)) {

        return responder(
          { error: "El rol seleccionado no es válido" },
          400
        );
      }


      // Crear cuenta en Supabase Auth

      const {
        data: nuevoUsuario,
        error: errorUsuario
      } = await supabaseAdmin.auth.admin.createUser({
        email: correo,
        password: contrasena,
        email_confirm: false
      });

      if (errorUsuario || !nuevoUsuario.user) {

        return responder(
          {
            error: errorUsuario?.message ??
              "No se pudo crear el usuario"
          },
          400
        );
      }

      const idUsuario = nuevoUsuario.user.id;


      // Crear perfil

      const {
        error: errorRegistro
      } = await supabaseAdmin
        .from("perfiles")
        .insert({
          id: idUsuario,
          nombre: nombre,
          rol: rol
        });


      // Revertir si falla el perfil

      if (errorRegistro) {

        const { error: errorReversion } =
          await supabaseAdmin.auth.admin.deleteUser(
            idUsuario
          );

        if (errorReversion) {

          console.error(
            "No se pudo revertir la creación:",
            idUsuario
          );
        }

        return responder(
          {
            error: errorReversion
              ? "No se creó el perfil y se requiere revisar la cuenta en Supabase"
              : "No se pudo registrar el perfil"
          },
          500
        );
      }

      return responder(
        {
          exito: true,
          mensaje: "Usuario registrado correctamente",
          requiere_confirmacion: true,
          usuario: {
            id: idUsuario,
            nombre: nombre,
            correo: correo,
            rol: rol
          }
        },
        201
      );
    }


    // =====================================
    // DESACTIVAR O REACTIVAR USUARIO
    // =====================================

    if (
      accion === "desactivar" ||
      accion === "reactivar"
    ) {

      const idUsuario = String(
        datos.id ?? ""
      ).trim();

      if (!idUsuario) {

        return responder(
          { error: "El identificador es obligatorio" },
          400
        );
      }

      if (
        accion === "desactivar" &&
        idUsuario === user.id
      ) {

        return responder(
          { error: "No puedes desactivar tu propia cuenta" },
          400
        );
      }

      const {
        data: perfilObjetivo,
        error: errorObjetivo
      } = await supabaseAdmin
        .from("perfiles")
        .select("id")
        .eq("id", idUsuario)
        .single();

      if (errorObjetivo || !perfilObjetivo) {

        return responder(
          { error: "El usuario no existe" },
          404
        );
      }

      const duracion = accion === "desactivar"
        ? "876000h"
        : "none";

      const {
        error: errorEstado
      } = await supabaseAdmin.auth.admin.updateUserById(
        idUsuario,
        {
          ban_duration: duracion
        }
      );

      if (errorEstado) {

        return responder(
          { error: errorEstado.message },
          400
        );
      }

      return responder({
        exito: true,
        mensaje: accion === "desactivar"
          ? "Usuario desactivado correctamente"
          : "Usuario reactivado correctamente"
      });
    }


    // =====================================
    // RECUPERAR CONTRASENA
    // =====================================

    if (accion === "recuperar_contrasena") {

      const idUsuario = String(
        datos.id ?? ""
      ).trim();

      if (!idUsuario) {

        return responder(
          { error: "El identificador es obligatorio" },
          400
        );
      }

      const {
        data: perfilObjetivo,
        error: errorPerfilObjetivo
      } = await supabaseAdmin
        .from("perfiles")
        .select("id")
        .eq("id", idUsuario)
        .single();

      if (errorPerfilObjetivo || !perfilObjetivo) {

        return responder(
          { error: "El usuario no existe" },
          404
        );
      }

      const {
        data: usuarioObjetivo,
        error: errorObjetivo
      } = await supabaseAdmin.auth.admin.getUserById(
        idUsuario
      );

      if (
        errorObjetivo ||
        !usuarioObjetivo.user?.email
      ) {

        return responder(
          { error: "No se encontró el correo del usuario" },
          404
        );
      }

      const {
        error: errorRecuperacion
      } = await clienteSesion.auth.resetPasswordForEmail(
        usuarioObjetivo.user.email
      );

      if (errorRecuperacion) {

        return responder(
          { error: errorRecuperacion.message },
          400
        );
      }

      return responder({
        exito: true,
        mensaje: "Solicitud de recuperación enviada"
      });
    }


        // =====================================
    // CAMBIAR CORREO ELECTRONICO
    // =====================================

    if (accion === "cambiar_correo") {

      const idUsuario = String(
        datos.id ?? ""
      ).trim();

      const nuevoCorreo = String(
        datos.correo ?? ""
      ).trim().toLowerCase();


      // Validar identificador

      if (!idUsuario) {

        return responder(
          { error: "El identificador es obligatorio" },
          400
        );
      }


      // Validar correo

      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(nuevoCorreo)) {

        return responder(
          { error: "El correo electrónico no es válido" },
          400
        );
      }


      // Proteger cuenta administrativa actual

      if (idUsuario === user.id) {

        return responder(
          {
            error: "No puedes cambiar tu propio correo desde este módulo"
          },
          403
        );
      }


      // Verificar que exista el perfil

      const {
        data: perfilObjetivo,
        error: errorPerfilObjetivo
      } = await supabaseAdmin
        .from("perfiles")
        .select("id")
        .eq("id", idUsuario)
        .single();

      if (errorPerfilObjetivo || !perfilObjetivo) {

        return responder(
          { error: "El usuario no existe" },
          404
        );
      }


      // Actualizar correo en Supabase Auth

      const {
        data: usuarioActualizado,
        error: errorCorreo
      } = await supabaseAdmin.auth.admin.updateUserById(
        idUsuario,
        {
          email: nuevoCorreo,
          email_confirm: false
        }
      );


      // Verificar resultado

      if (errorCorreo || !usuarioActualizado.user) {

        return responder(
          {
            error: errorCorreo?.message ??
              "No se pudo actualizar el correo"
          },
          400
        );
      }


      return responder({
        exito: true,
        mensaje: "Correo electrónico actualizado correctamente",
        usuario: {
          id: idUsuario,
          correo: usuarioActualizado.user.email
        }
      });
    }


    // =====================================
    // ACCION DESCONOCIDA
    // =====================================

    return responder(
      { error: "La acción solicitada no es válida" },
      400
    );

  } catch (error) {

    console.error(
      "Error en administrar-usuarios:",
      error instanceof Error
        ? error.name
        : "Error desconocido"
    );

    return responder(
      { error: "Error interno del servidor" },
      500
    );
  }
});