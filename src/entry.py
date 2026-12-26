import traceback
from workers import Response, WorkerEntrypoint

class Default(WorkerEntrypoint):
    async def fetch(self, request):
        out = []
        for name in ['config', 'page', 'proxy', 'vless']:
            try:
                __import__(name)
                out.append(name + ' ok')
            except Exception:
                out.append(name + '\n' + traceback.format_exc())
        try:
            import config as c
            cfg = c.load(self.env)
            out.append('load ok ' + cfg.uuid)
        except Exception:
            out.append('load\n' + traceback.format_exc())
        return Response('\n\n'.join(out))
