---
name: preparar-entorno
description: Instala y revisa lo necesario en una computadora (uv, Docker, la CLI de video y el permiso de Google). Úsalo la primera vez, si falta un comando o si el permiso de Google caducó.
---

# Preparar el entorno

Revisa primero y arregla solo lo que falte. Pregunta antes de instalar programas en la computadora.

```bash
uv --version && docker info --format ok
piano-video --version
ls secrets/client_secret.json secrets/google-token.json config/local.toml
```

- **uv o Docker**: que Edu los instale.
- **CLI de video**: la versión fijada está en el [README](../../../README.md) (sección Preparar). Instálala con ese comando y `piano-video setup`.
- **Credenciales de Google**: sigue [docs/google.md](../../../docs/google.md). Los pasos en la consola los hace Edu.
- **Carpeta de Drive**: `config/local.toml`, copiado de `config/local.example.toml`.
- **Permiso caducado** (cada 7 días): `uv run piano-scripts auth`. Córrelo en segundo plano, pásale a Edu la dirección que imprime y espera a que autorice.

Todos los comandos se corren desde la raíz del repo.
