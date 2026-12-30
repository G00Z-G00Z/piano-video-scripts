class ConfigError(Exception):
    """A setting is wrong; the message is shown to the user."""


class PublishError(Exception):
    """The video could not be uploaded; the message is shown to the user."""
