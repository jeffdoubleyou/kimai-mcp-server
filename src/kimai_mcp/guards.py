from .config import get_settings


def require_write() -> None:
    if get_settings().read_only:
        raise PermissionError("Server is in READ_ONLY mode; set READ_ONLY=false to enable write tools")


def require_confirm(confirm: bool) -> None:
    if not confirm:
        raise ValueError("This action is destructive; call again with confirm=true")
