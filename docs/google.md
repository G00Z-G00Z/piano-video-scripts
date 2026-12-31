# Configurar Google (una sola vez)

[← README](../README.md)

Necesitas un proyecto de Google Cloud (gratis) con tu propio cliente OAuth. Los nombres de los botones están en inglés, como en la consola; Google los cambia de vez en cuando y **no se pudieron comprobar contra su documentación oficial al escribir esta guía**.

## 1. Proyecto y APIs

1. Entra a <https://console.cloud.google.com/> con tu cuenta.
2. Arriba, en el selector de proyectos, elige **New project**. Nombre: `piano-scripts`. **Create**, y comprueba que quede seleccionado.
3. Abre <https://console.cloud.google.com/apis/library/youtube.googleapis.com> y pulsa **Enable** (*YouTube Data API v3*).
4. Abre <https://console.cloud.google.com/apis/library/drive.googleapis.com> y pulsa **Enable** (*Google Drive API*).

## 2. Pantalla de consentimiento

1. Menú ☰ → **Google Auth Platform** (<https://console.cloud.google.com/auth/overview>) → **Get started**.
2. **App information**: nombre `piano-scripts` y tu correo de soporte. **Next**.
3. **Audience**: **External**. **Next**.
4. **Contact information**: tu correo. **Next**.
5. Acepta la política de datos de usuario, **Continue** y **Create**.
6. **Obligatorio: agrégate como usuario de prueba.** En la sección **Audience** (*Público*), deja el estado en **Testing** (*Prueba*) y en **Test users** (*Usuarios de prueba*) pulsa **Add users** y agrega la cuenta de Google que vas a autorizar.

> [!IMPORTANT]
> Sin este paso, al autorizar sale **Error 403: access_denied** y no puedes continuar, aunque la app sea tuya.

En *Testing* el permiso caduca a los 7 días: cuando pase, repite el paso 4.

No hace falta enviar la app a verificación ni subir un logo (con logo, Google pide verificar). En **Data Access** no es necesario agregar nada: el programa pide los permisos al autorizar.

### Publicar la app (opcional, después)

Con la app en **In production** el permiso no caduca cada semana. **Sin confirmar** en la documentación oficial (según reportes de usuarios): **Publish app** sigue desactivado hasta completar en **Branding** (*Información de la marca*):

- página principal: <https://github.com/G00Z-G00Z/piano-video-scripts>
- política de privacidad: <https://github.com/G00Z-G00Z/piano-video-scripts/blob/main/docs/privacidad.md>
- dominio autorizado: `github.com`

Puede que Google no acepte un dominio que no es tuyo, y hay personas que siguen bloqueadas aun con todo lleno. Si pasa, quédate en *Testing*.

## 3. Cliente OAuth

1. Sección **Clients** → **Create client**.
2. **Application type**: **Desktop app**. Nombre: `piano-scripts`. **Create**.
3. En la ventana que aparece, pulsa **Download JSON**. Hazlo en ese momento: el secreto puede no volver a mostrarse (si lo pierdes, crea otro cliente).
4. En la carpeta del repo, guarda el archivo como `secrets/client_secret.json`:

   ```bash
   mv ~/Downloads/client_secret_*.json secrets/client_secret.json
   ```

`secrets/` no va en git. No compartas su contenido.

## 4. Autorizar

```bash
uv run piano-scripts auth
```

1. Se abre el navegador (si no, abre la dirección que imprime).
2. Elige la cuenta **y el canal** donde quieres subir.
3. Si sale *Google hasn't verified this app*, pulsa **Advanced** → **Go to piano-scripts (unsafe)**, o **Continue**. Es tu propia app.
4. Marca **todos** los permisos y pulsa **Continue**.

El permiso queda en `secrets/google-token.json`. Pide tres alcances:

| Alcance | Para qué |
| --- | --- |
| `drive.readonly` | Leer tus grabaciones (permite leer todo tu Drive) |
| `drive.file` | Crear la carpeta de videos y subir ahí; no toca archivos ajenos |
| `youtube` | Subir videos y agregarlos a tus listas. También permite editar y borrar: `update` y `delete` lo hacen, tras confirmar |

## 5. Carpeta de grabaciones

En Drive, una carpeta con una subcarpeta por pieza (por ejemplo `Arabesque`), cada una con un MIDI y, si quieres, un audio. Copia el identificador de la carpeta principal (lo que va después de `/folders/` en su dirección):

```bash
cp config/local.example.toml config/local.toml   # y pega ahí el identificador
```

`config/local.toml` no va en git.

## Problemas

| Mensaje | Qué hacer |
| --- | --- |
| `Error 403: access_denied` en el navegador | La cuenta no está en **Test users** (paso 2.6). Agrégala y repite el paso 4 |
| `falta secrets/google-token.json`, `el permiso caducó` o `faltan alcances` | Repite el paso 4. En *Testing* esto pasa cada 7 días |
| `accessNotConfigured` | Falta activar una de las dos APIs (paso 1) |
| `youtubeSignupRequired` | Autorizaste una cuenta sin canal; repite el paso 4 |
