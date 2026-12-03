import asyncio
import pytest
from fastapi.testclient import TestClient
from index import app
from request_guard import SyntheticRequestGuard, MAX_BODY

c=TestClient(app)
GOOD={"synthetic":True,"scenario":"coverage","insurance":"SIS"}

@pytest.mark.parametrize("path",["/api/demo","/navigate"])
def test_reject_oversize_and_wrong_media(path):
    for kwargs,status in [
        ({"content":b"x"*(MAX_BODY+1),"headers":{"content-type":"application/json"}},413),
        ({"content":"PRIVATE_MARKER","headers":{"content-type":"text/plain"}},415),
        ({"json":GOOD,"headers":{"content-encoding":"gzip"}},415),
    ]:
        r=c.post(path,**kwargs)
        assert r.status_code==status and "PRIVATE_MARKER" not in r.text
        assert r.headers["cache-control"]=="no-store"

def test_valid_and_invalid_json():
    assert c.post("/api/demo",json=GOOD).status_code==200
    r=c.post("/api/demo",content='{"synthetic":PRIVATE_MARKER}',headers={"content-type":"application/json"})
    assert r.status_code==422 and "PRIVATE_MARKER" not in r.text

def test_guard_counts_streamed_body_without_length():
    async def run():
        called=False
        messages=iter([{"type":"http.request","body":b"a"*1500,"more_body":True},{"type":"http.request","body":b"b"*600,"more_body":False}])
        sent=[]
        async def downstream(*args):
            nonlocal called
            called=True
        async def receive():return next(messages)
        async def send(msg):sent.append(msg)
        scope={"type":"http","method":"POST","path":"/api/demo","headers":[(b"content-type",b"application/json")]}
        await SyntheticRequestGuard(downstream)(scope,receive,send)
        assert not called and sent[0]["status"]==413
    asyncio.run(run())

def test_security_response_headers():
    for path in ("/","/api/sources","/health"):
        r=c.get(path)
        assert r.headers["x-frame-options"]=="DENY"
        assert r.headers["permissions-policy"]=="camera=(), microphone=(), geolocation=()"
