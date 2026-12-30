"""Command line entry point and composition root."""

import argparse
import dataclasses
import json
import os
import sys
from pathlib import Path

from piano_video_scripts.adapters import youtube
from piano_video_scripts.adapters.container import mounted_paths
from piano_video_scripts.adapters.state import UploadLog
from piano_video_scripts.adapters.toml_config import load_piece
from piano_video_scripts.application.publish import PublishVideo
from piano_video_scripts.domain.errors import ConfigError, PublishError
from piano_video_scripts.domain.output import is_persisted
from piano_video_scripts.domain.publishing import PRIVACY, VideoMetadata, build_metadata


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="piano-scripts")
    parser.add_argument("--config", type=Path, default=Path("config/etl.toml"), help="valores por defecto del canal")
    commands = parser.add_subparsers(dest="command", required=True)
    auth = commands.add_parser("auth", help="autoriza la subida a tu canal de YouTube")
    publish = commands.add_parser("publish", help="sube a YouTube un video ya generado")
    publish.add_argument("piece", type=Path)
    publish.add_argument("--video", type=Path, required=True, help="archivo a subir")
    publish.add_argument("--output", type=Path, help="carpeta del registro de subidas (output/<pieza>)")
    publish.add_argument("--privacy", choices=PRIVACY, help="en lugar de la clave privacy")
    publish.add_argument("--yes", action="store_true", help="sube sin pedir confirmación")
    publish.add_argument("--dry-run", action="store_true", help="muestra lo que se subiría, sin conectarse")
    publish.add_argument("--again", action="store_true", help="sube aunque este archivo ya se haya subido")
    for command in (auth, publish):
        command.add_argument(
            "--secrets", type=Path, default=Path("secrets"), help="carpeta de client_secret.json y el token"
        )
    return parser


def _fail(*messages: str) -> int:
    for message in messages:
        print(f"error: {message}", file=sys.stderr)
    return 1


def _warn(*messages: str) -> None:
    for message in messages:
        print(f"AVISO: {message}", file=sys.stderr)


def _confirm(video: Path, metadata: VideoMetadata) -> None:
    """Show what is about to be uploaded and ask; raise PublishError unless the answer is yes."""
    print(f"video: {video}")
    print(f"título: {metadata.title}")
    print(f"descripción:\n{metadata.description}")
    print(f"etiquetas: {', '.join(metadata.tags)}")
    print(f"privacidad: {metadata.privacy}")
    no_terminal = "no se subió nada: no hay una terminal para confirmar; usa --yes para subir sin preguntar"
    if not sys.stdin or not sys.stdin.isatty():
        raise PublishError(no_terminal)
    try:
        answer = input("¿Subir este video? [s/N] ")
    except (EOFError, KeyboardInterrupt):
        print()
        raise PublishError(no_terminal) from None
    if answer.strip().casefold() not in ("s", "si", "sí"):
        raise PublishError("subida cancelada, no se subió nada")


def _discarded(target: Path) -> str | None:
    """In the Docker image, only mounted folders outlive the run."""
    if not os.environ.get("PIANO_SCRIPTS_CONTAINER") or is_persisted(target.resolve(), mounted_paths()):
        return None
    return (
        f"la carpeta de salida {target} está dentro del contenedor y el archivo se perdería al terminar. "
        f'Usa una carpeta dentro de output/ o monta la tuya: docker compose run -v "$PWD/videos:/videos" ... '
        "--output /videos"
    )


def _unwritable(path: Path | str) -> str:
    return (
        f"sin permiso para escribir en {path}. Antes de `docker compose run` ejecuta "
        "`export HOST_UID=$(id -u) HOST_GID=$(id -g)` y revisa que output/ sea tuya "
        "(si la creó root: `sudo chown -R $(id -u):$(id -g) output`)"
    )


def _auth(secrets: Path) -> int:
    in_container = bool(os.environ.get("PIANO_SCRIPTS_CONTAINER"))
    if in_container and not is_persisted(secrets.resolve(), mounted_paths()):
        return _fail(
            "la carpeta de secretos no está montada y el permiso se perdería. "
            "Usa: docker compose run --rm --service-ports scripts auth"
        )
    # the address to open must show up right away, even without a terminal
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)
    try:
        token = youtube.authorize(secrets, bind_all=in_container)
    except PermissionError as error:
        return _fail(
            f"sin permiso para escribir en {error.filename or secrets}. Revisa que secrets/ sea tuya "
            "y que HOST_UID y HOST_GID en .env sean los tuyos"
        )
    except PublishError as error:
        return _fail(str(error))
    print(f"ok: permiso guardado en {token}")
    return 0


def _publish(args: argparse.Namespace) -> int:
    name = args.piece.resolve().name
    target = args.output or Path("output") / name
    try:
        piece = load_piece(args.piece, args.config, {"privacy": args.privacy} if args.privacy else None)
        metadata = build_metadata(piece.publish, piece.title, piece.composer, piece.pianist)
        if args.dry_run:
            print(json.dumps(dataclasses.asdict(metadata), indent=2, ensure_ascii=False))
            print(f"video: {args.video}" + ("" if args.video.is_file() else " (todavía no existe)"))
            if piece.publish.thumbnail:
                print(f"miniatura: {piece.publish.thumbnail}")
            print("ok: simulación, no se subió nada")
            return 0
        # without the record the same video could be uploaded twice
        if message := _discarded(target):
            return _fail(message)
        existing = next(path for path in (target.resolve(), *target.resolve().parents) if path.exists())
        if not os.access(existing, os.W_OK):
            return _fail(_unwritable(target))
        publish = PublishVideo(
            lambda: youtube.YouTube.connect(args.secrets),
            UploadLog(target / "youtube.json"),
            confirm=(lambda *_: None) if args.yes else _confirm,
            warn=_warn,
        )
        url = publish(args.video, metadata, piece.publish.thumbnail, again=args.again)
    except (ConfigError, PublishError, OSError) as error:
        return _fail(str(error))
    print(f"ok: {url}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "auth":
        return _auth(args.secrets)
    return _publish(args)
