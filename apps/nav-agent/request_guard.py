"""Bound synthetic POST bodies before parsing. No persistent state or input logging."""
from starlette.responses import JSONResponse

MAX_BODY = 2048
GUARDED_PATHS = frozenset({"/api/demo", "/navigate", "/api/impact", "/api/ask"})
class SyntheticRequestGuard:
    def __init__(self, app):
        self.app=app

    async def __call__(self, scope, receive, send):
        if scope["type"]!="http" or scope["method"]!="POST" or scope["path"] not in GUARDED_PATHS:
            return await self.app(scope,receive,send)
        headers=scope.get("headers",[])
        async def reject(status):
            await JSONResponse({"detail":"Invalid synthetic demo request."},status_code=status)(scope,receive,send)
        types=[v for k,v in headers if k.lower()==b"content-type"]
        if len(types)!=1 or types[0].split(b";",1)[0].strip().lower()!=b"application/json":
            return await reject(415)
        encodings=[v for k,v in headers if k.lower()==b"content-encoding"]
        if encodings and encodings!=[b"identity"]:
            return await reject(415)
        sizes=[v for k,v in headers if k.lower()==b"content-length"]
        if sizes:
            if len(sizes)!=1 or not sizes[0].isdigit() or len(sizes[0])>10:
                return await reject(400)
            if int(sizes[0])>MAX_BODY:
                return await reject(413)
        body=bytearray()
        while True:
            event=await receive()
            if event["type"]=="http.disconnect":
                return
            chunk=event.get("body",b"")
            if len(body)+len(chunk)>MAX_BODY:
                return await reject(413)
            body.extend(chunk)
            if not event.get("more_body",False):
                break
        delivered=False
        async def replay():
            nonlocal delivered
            if delivered:
                return await receive()
            delivered=True
            return {"type":"http.request","body":bytes(body),"more_body":False}
        await self.app(scope,replay,send)
