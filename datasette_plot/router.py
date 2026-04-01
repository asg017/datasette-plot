from functools import wraps
from datasette_plugin_router import Router

router = Router()

PLOT_ACCESS_ACTION = "datasette-plot-access"


def check_permission():
    """Decorator: requires PLOT_ACCESS_ACTION permission."""

    def decorator(func):
        @wraps(func)
        async def wrapper(datasette, request, **kwargs):
            from datasette.utils import Forbidden

            result = await datasette.allowed(
                action=PLOT_ACCESS_ACTION, actor=request.actor
            )
            if not result:
                raise Forbidden("Permission denied")
            return await func(datasette=datasette, request=request, **kwargs)

        return wrapper

    return decorator
