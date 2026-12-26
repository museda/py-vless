"""Worker entry point: routing between the VLESS proxy, the subscription
endpoint and the dashboard page."""

import config
import page
import proxy
from workers import Response, WorkerEntrypoint


def _path(url):
    rest = url.split("://", 1)[-1]
    slash = rest.find("/")
    path = rest[slash:] if slash >= 0 else "/"
    return path.split("?", 1)[0]


def _host(url):
    rest = url.split("://", 1)[-1]
    return rest.split("/", 1)[0].split(":", 1)[0]


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        try:
            cfg = config.load(self.env)
        except config.ConfigError as error:
            return Response(str(error), status=500)

        path = _path(request.url)
        host = _host(request.url)

        if request.headers.get("Upgrade", "").lower() == "websocket":
            if path != "/" + cfg.uuid:
                return Response("Not Found", status=404)
            return await proxy.handle(request, cfg)

        if path == "/sub/" + cfg.uuid:
            return page.subscription(cfg, host)
        if path == "/id/" + cfg.uuid:
            return page.dashboard(cfg, host)
        if path == "/" + cfg.uuid:
            return Response("OK", status=200)
        return Response("Not Found", status=404)
