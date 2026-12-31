"""Command line entry point and composition root. Run it from the repository root."""

import argparse
import sys
from pathlib import Path

from piano_video_scripts.adapters import google, toml_config, video_cli
from piano_video_scripts.adapters.drive import Drive
from piano_video_scripts.adapters.state import UploadLog
from piano_video_scripts.adapters.youtube import YouTube
from piano_video_scripts.application.fetch import fetch_recording
from piano_video_scripts.application.manage import delete_video, update_video
from piano_video_scripts.application.publish import PublishVideo, ToDrive, ToYouTube
from piano_video_scripts.domain.errors import ConfigError, PublishError, ScriptsError
from piano_video_scripts.domain.managing import video_id
from piano_video_scripts.domain.publishing import PRIVACY, build_metadata

CHANNEL = Path("config/channel.toml")
PUBLISH = Path("config/publish.toml")
LOCAL = Path("config/local.toml")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="piano-scripts", allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, text: str, piece: bool = True) -> argparse.ArgumentParser:
        sub = commands.add_parser(name, help=text, description=text, allow_abbrev=False)
        if piece:
            sub.add_argument("piece", help="nombre en pieces/ o ruta de la carpeta")
        return sub

    auth = command("auth", "autoriza Drive y YouTube", piece=False)

    fetch = command("fetch", "baja la grabación de una pieza desde Drive")
    fetch.add_argument("--folder", help="carpeta de grabaciones en Drive (en lugar de config/local.toml)")
    fetch.add_argument("--name", help="nombre de la subcarpeta en Drive, si no es el de la pieza; queda en drive.toml")

    render = command("render", "genera el video con piano-video; lo que no sea --preview se le pasa tal cual")
    render.add_argument("--preview", type=float, metavar="SEG", help="solo el cuadro de ese segundo")

    upload = command("upload", "sube un video ya generado, tras confirmar")
    upload.add_argument("--to", choices=("drive", "youtube"), default="drive")
    upload.add_argument("--video", type=Path, help="en lugar de output/<pieza>/<pieza>.mp4")
    upload.add_argument("--output", type=Path, help="carpeta del registro de subidas (output/<pieza>)")
    upload.add_argument("--config", type=Path, default=PUBLISH, help="valores por defecto al subir")
    upload.add_argument("--privacy", choices=PRIVACY, help="solo YouTube; por defecto private")
    upload.add_argument("--yes", action="store_true", help="sube sin pedir confirmación")
    upload.add_argument("--dry-run", action="store_true", help="muestra lo que se subiría, sin conectarse")
    upload.add_argument("--again", action="store_true", help="sube aunque este archivo ya se haya subido")

    background = command("background", "genera un fondo 1920x1080 en la pieza")
    background.add_argument("--colors", required=True, help='arriba y abajo, como "#101a3c,#0f4c5c"')

    update = command("update", "cambia en YouTube los datos de un video ya subido, tras confirmar")
    update.add_argument("--privacy", choices=PRIVACY, help="sin esto, la privacidad no se toca")
    update.add_argument("--thumbnail", action="store_true", help="vuelve a subir la miniatura")
    update.add_argument("--video", type=Path, help="junto a él está la miniatura, si no es output/<pieza>")
    update.add_argument("--config", type=Path, default=PUBLISH, help="valores por defecto al subir")
    update.add_argument("--dry-run", action="store_true", help="lee el video y muestra los cambios, sin hacerlos")
    update.add_argument("--yes", action="store_true", help="cambia sin pedir confirmación")

    delete = command("delete", "borra un video de YouTube para siempre, tras confirmar")
    delete.add_argument("--confirm", metavar="ID", help="sin terminal: el id del video que apruebas borrar")
    delete.add_argument("--dry-run", action="store_true", help="solo muestra qué video se borraría")
    delete.add_argument("--output", type=Path, help="carpeta del registro de subidas (output/<pieza>)")

    for sub in (update, delete):
        sub.add_argument("--url", help="otro video, en lugar del youtube_url de la pieza")

    for sub in (auth, fetch, upload, update, delete):
        sub.add_argument("--secrets", type=Path, default=Path("secrets"), help="client_secret.json y el permiso")
    return parser


def _piece(value: str) -> Path:
    """A name under pieces/, or the path of a piece folder."""
    named = [Path("pieces") / value] if value == Path(value).name and value != ".." else []
    for candidate in (*named, Path(value)):
        if candidate.is_dir():
            return candidate
    raise ConfigError(f"no existe la pieza {value!r} (la pieza va antes que las opciones)")


class _DryRun(Exception):
    """Stops update or delete right before anything changes."""


def _warn(message: str) -> None:
    print(f"AVISO: {message}", file=sys.stderr)


def _confirm(video: Path, summary: list[str]) -> None:
    """Show what is about to be uploaded and ask; raise PublishError unless the answer is yes."""
    print(f"video: {video}", *summary, sep="\n")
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


def _save_link(piece_dir: Path, url: str) -> None:
    """Record the video in the piece's publish.toml; an existing link is replaced only on a yes."""
    try:
        old = toml_config.youtube_url(piece_dir)
        if old == url:
            return
        if old and not _yes(f"publish.toml ya tiene {old}. ¿Reemplazarlo por {url}? [s/N] "):
            _warn(f"se dejó el enlace anterior en publish.toml; el video nuevo es {url}")
            return
        toml_config.save_youtube_url(piece_dir, url)
        print(f"enlace guardado en {piece_dir / 'publish.toml'}")
    except (ScriptsError, OSError, ValueError) as error:
        _warn(f"el video se subió ({url}), pero no se pudo guardar el enlace: {error}")


def _yes(question: str) -> bool:
    """False without a terminal or an answer."""
    if not sys.stdin or not sys.stdin.isatty():
        return False
    try:
        answer = input(question)
    except (EOFError, KeyboardInterrupt):
        print()
        return False
    return answer.strip().casefold() in ("s", "si", "sí")


def _auth(args: argparse.Namespace) -> int:
    print(f"ok: permiso guardado en {google.authorize(args.secrets)}")
    return 0


def _fetch(args: argparse.Namespace) -> int:
    piece = _piece(args.piece)
    root = toml_config.folder_id(args.folder) if args.folder else toml_config.recordings_folder(LOCAL)
    name = args.name or toml_config.drive_name(piece) or piece.resolve().name
    fetch_recording(Drive.connect(args.secrets), root, name, piece, warn=_warn)
    if args.name:
        toml_config.save_drive_name(piece, args.name)
    print(f"ok: {piece}")
    return 0


def _render(args: argparse.Namespace, extra: list[str]) -> int:
    piece = _piece(args.piece)
    output = Path("output") / piece.resolve().name
    return video_cli.run(video_cli.arguments(piece, CHANNEL, output, args.preview, extra))


def _upload(args: argparse.Namespace) -> int:
    piece_dir = _piece(args.piece)
    name = piece_dir.resolve().name
    output = args.output or Path("output") / name
    video = args.video or Path("output") / name / f"{name}.mp4"
    if args.to == "youtube":
        overrides = {"privacy": args.privacy} if args.privacy else None
        piece = toml_config.load_piece(piece_dir, args.config, overrides, video.with_suffix(".jpg"))
        metadata = build_metadata(piece.publish, piece.title, piece.composer, toml_config.pianist(CHANNEL))
        destination = ToYouTube(
            lambda: YouTube.connect(args.secrets),
            metadata,
            piece.publish.thumbnail,
            piece.publish.playlist,
            warn=_warn,
            current_url=toml_config.youtube_url(piece_dir),
            save_url=lambda url: _save_link(piece_dir, url),
        )
    else:
        if args.privacy:
            raise ConfigError("--privacy solo se usa con --to youtube")
        folder = toml_config.drive_folder(args.config)
        destination = ToDrive(lambda: Drive.connect(args.secrets), folder, f"{name}.mp4")
    if args.dry_run:
        print(f"video: {video}" + ("" if video.is_file() else " (todavía no existe)"))
        print(*destination.summary(), sep="\n")
        print("ok: simulación, no se subió nada")
        return 0
    publish = PublishVideo(
        UploadLog(output / "uploads.json"),
        confirm=(lambda *_: None) if args.yes else _confirm,
        warn=_warn,
    )
    print(f"ok: {publish(video, destination, again=args.again)}")
    return 0


def _target(args: argparse.Namespace, piece_dir: Path) -> str:
    """The id of the video that update or delete is about."""
    url = args.url or toml_config.youtube_url(piece_dir)
    if not url:
        raise ConfigError(f"{piece_dir / 'publish.toml'} no tiene youtube_url; indica el video con --url")
    return video_id(url)


def _ask(question: str, lines: list[str], hint: str) -> None:
    """Show what would happen; raise PublishError unless the answer is yes."""
    print(*lines, sep="\n")
    if not sys.stdin or not sys.stdin.isatty():
        raise PublishError(f"no se cambió nada: no hay una terminal para confirmar; {hint}")
    if not _yes(question):
        raise PublishError("cancelado, no se cambió nada")


def _update(args: argparse.Namespace) -> int:
    piece_dir = _piece(args.piece)
    name = piece_dir.resolve().name
    identifier = _target(args, piece_dir)
    video = args.video or Path("output") / name / f"{name}.mp4"
    piece = toml_config.load_piece(piece_dir, args.config, None, video.with_suffix(".jpg"))
    metadata = build_metadata(piece.publish, piece.title, piece.composer, toml_config.pianist(CHANNEL))
    if args.thumbnail and not piece.publish.thumbnail:
        raise ConfigError(f"no hay miniatura: genera {video.with_suffix('.jpg')} o ponla en publish.toml")

    def confirm(lines: list[str]) -> None:
        if args.dry_run:
            print(*lines, sep="\n")
            raise _DryRun
        if args.yes:
            print(*lines, sep="\n")
        else:
            _ask("¿Aplicar estos cambios? [s/N] ", lines, "usa --yes si ya los aprobaste")

    try:
        changed = update_video(
            YouTube.connect(args.secrets),
            identifier,
            metadata,
            confirm,
            privacy=args.privacy,
            thumbnail=piece.publish.thumbnail if args.thumbnail else None,
        )
    except _DryRun:
        print("ok: simulación, no se cambió nada")
        return 0
    print(f"ok: https://youtu.be/{identifier}" + ("" if changed else " ya estaba así, no se cambió nada"))
    return 0


def _delete(args: argparse.Namespace) -> int:
    piece_dir = _piece(args.piece)
    identifier = _target(args, piece_dir)
    log = UploadLog((args.output or Path("output") / piece_dir.resolve().name) / "uploads.json")

    def confirm(lines: list[str]) -> None:
        shown = ["SE VA A BORRAR PARA SIEMPRE (no se puede deshacer):", *lines]
        if args.dry_run:
            print(*shown, sep="\n")
            raise _DryRun
        if args.confirm is None:
            _ask("¿Borrar este video? [s/N] ", shown, f"si ya lo aprobaste, usa --confirm {identifier}")
            return
        print(*shown, sep="\n")
        if args.confirm != identifier:
            raise PublishError(f"--confirm {args.confirm} no es el id de este video; no se borró nada")

    try:
        delete_video(YouTube.connect(args.secrets), identifier, confirm)
    except _DryRun:
        print("ok: simulación, no se borró nada")
        return 0
    print(f"ok: borrado https://youtu.be/{identifier}")
    try:
        log.forget(identifier)
        link = toml_config.youtube_url(piece_dir)
        if link and video_id(link) == identifier:
            toml_config.remove_youtube_url(piece_dir)
            print(f"enlace quitado de {piece_dir / 'publish.toml'}")
    except (ScriptsError, OSError, ValueError) as error:
        _warn(f"el video se borró, pero no se pudieron actualizar los registros: {error}")
    return 0


def _background(args: argparse.Namespace) -> int:
    from piano_video_scripts.adapters.background import gradient

    target = _piece(args.piece) / "background.png"
    gradient(args.colors, target)
    print(f"ok: {target}")
    print('Para usarlo, agrega a su piece.toml:\n\n[style]\nbackground = "background.png"')
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args, extra = parser.parse_known_args(argv)
    if extra and args.command != "render":
        parser.error(f"argumentos desconocidos: {' '.join(extra)}")
    handlers = {
        "auth": _auth,
        "fetch": _fetch,
        "upload": _upload,
        "update": _update,
        "delete": _delete,
        "background": _background,
    }
    try:
        if args.command == "render":
            return _render(args, extra)
        return handlers[args.command](args)
    except (ScriptsError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2 if isinstance(error, ConfigError) else 1
    except KeyboardInterrupt:
        print("interrumpido", file=sys.stderr)
        return 130
