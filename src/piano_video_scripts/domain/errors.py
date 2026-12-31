class ScriptsError(Exception):
    """Something the user can fix; the message is shown to them."""


class ConfigError(ScriptsError):
    """A setting or a file is wrong."""


class PublishError(ScriptsError):
    """The video could not be uploaded."""


class DriveError(ScriptsError):
    """Google Drive could not give what was asked."""
