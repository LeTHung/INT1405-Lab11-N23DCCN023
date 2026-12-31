"""Start real HTTP server, then follow HATEOAS links over localhost."""
import json
import threading
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from werkzeug.serving import make_server
from orders_api import create_app,make_token

def main():
    secret='local-demo-'*8; app=create_app(secret)
    server=make_server('127.0.0.1',0,app)
    thread=threading.Thread(target=server.serve_forever); thread.start()
    base=f'http://127.0.0.1:{server.server_port}'
    token=make_token(secret)
    def call(method,path,body=None,auth=True):
        headers={'Content-Type':'application/json'}
        if auth: headers['Authorization']='Bearer '+token
        request=Request(base+path,data=None if body is None else json.dumps(body).encode(),headers=headers,method=method)
        try:
            with urlopen(request,timeout=5) as r: result=(r.status,json.loads(r.read() or b'{}'))
        except HTTPError as exc: result=(exc.code,json.loads(exc.read()))
        print(method,path,result,flush=True)
        return result
    try:
        assert call('GET','/api/v1/orders',auth=False)[0]==401
        status,order=call('POST','/api/v1/orders',{'item':'Book','quantity':2}); assert status==201
        url=order['_links']['self']['href']
        assert call('GET',url)[0]==200
        assert call('PUT',url,{'item':'Book','quantity':3})[1]['quantity']==3
        status,paid=call('POST',order['_links']['pay']['href']); assert paid['state']=='PAID'
        assert call('DELETE',paid['_links']['self']['href'])[0]==409
        assert call('POST',paid['_links']['ship']['href'])[1]['state']=='SHIPPED'
        _,other=call('POST','/api/v1/orders',{'item':'Pen','quantity':1})
        assert call('POST',other['_links']['cancel']['href'])[1]['state']=='CANCELLED'
        _,unused=call('POST','/api/v1/orders',{'item':'Pen','quantity':2})
        target=unused['_links']['delete']['href']
        assert call('DELETE',target)[0]==204
        assert call('GET',target)[0]==404
    finally:
        server.shutdown(); thread.join(); server.server_close()

if __name__=='__main__': main()
