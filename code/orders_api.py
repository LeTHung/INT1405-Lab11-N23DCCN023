"""REST orders API. Flask, JWT bearer filter, HATEOAS and OpenAPI 3.0."""
import argparse
from functools import wraps
import os
from pathlib import Path
import secrets
import threading
import time
import jwt
from flask import Flask, jsonify, request, send_file

def make_token(secret, subject='student', expires=3600):
    now=int(time.time())
    return jwt.encode({'sub':subject,'iat':now,'exp':now+expires,'iss':'orders-lab','aud':'orders-api'},secret,algorithm='HS256')

def create_app(secret=None):
    app=Flask(__name__)
    app.config['JWT_SECRET']=secret or os.environ.get('ORDERS_JWT_SECRET') or secrets.token_hex(32)
    orders={}; lock=threading.RLock()

    def auth(function):
        @wraps(function)
        def wrapped(*args,**kwargs):
            header=request.headers.get('Authorization','')
            try:
                if not header.startswith('Bearer '): raise ValueError('Bearer token required')
                jwt.decode(header[7:],app.config['JWT_SECRET'],algorithms=['HS256'],
                           issuer='orders-lab',audience='orders-api',options={'require':['exp','sub','iat']})
            except (ValueError,jwt.PyJWTError):
                return jsonify(error='Invalid or missing Bearer token'),401,{'WWW-Authenticate':'Bearer'}
            return function(*args,**kwargs)
        return wrapped

    def render(order):
        base=f'/api/v1/orders/{order["id"]}'
        links={'self':{'href':base,'method':'GET'},'collection':{'href':'/api/v1/orders','method':'GET'}}
        if order['state']=='NEW':
            links.update(pay={'href':base+'/pay','method':'POST'},cancel={'href':base+'/cancel','method':'POST'},
                         update={'href':base,'method':'PUT'},delete={'href':base,'method':'DELETE'})
        elif order['state']=='PAID': links['ship']={'href':base+'/ship','method':'POST'}
        return {**order,'_links':links}

    def parse():
        body=request.get_json(silent=True)
        if not isinstance(body,dict) or set(body)!={'item','quantity'}: raise ValueError('Require item and quantity only')
        if not isinstance(body['item'],str) or not body['item'].strip(): raise ValueError('item must be nonempty')
        if type(body['quantity']) is not int or body['quantity']<1: raise ValueError('quantity must be positive integer')
        return {'item':body['item'].strip(),'quantity':body['quantity']}

    @app.get('/openapi.yaml')
    def spec(): return send_file(Path(__file__).with_name('openapi.yaml'),mimetype='application/yaml')

    @app.route('/api/v1/orders',methods=['GET','POST'])
    @auth
    def collection():
        with lock:
            if request.method=='GET': return jsonify(items=[render(o) for o in orders.values()])
            try: body=parse()
            except ValueError as exc: return jsonify(error=str(exc)),400
            number=max(orders,default=100)+1
            order={'id':number,**body,'state':'NEW'}
            orders[number]=order
            return jsonify(render(order)),201,{'Location':f'/api/v1/orders/{number}'}

    @app.route('/api/v1/orders/<int:number>',methods=['GET','PUT','DELETE'])
    @auth
    def resource(number):
        with lock:
            order=orders.get(number)
            if order is None: return jsonify(error='Order not found'),404
            if request.method=='GET': return jsonify(render(order))
            if order['state']!='NEW': return jsonify(error='Only NEW orders can be changed or deleted'),409
            if request.method=='DELETE':
                del orders[number]
                return '',204
            try: body=parse()
            except ValueError as exc: return jsonify(error=str(exc)),400
            order.update(body)
            return jsonify(render(order))

    @app.post('/api/v1/orders/<int:number>/<action>')
    @auth
    def transition(number,action):
        rules={'pay':('NEW','PAID'),'cancel':('NEW','CANCELLED'),'ship':('PAID','SHIPPED')}
        with lock:
            if action not in rules or number not in orders: return jsonify(error='Not found'),404
            before,after=rules[action]; order=orders[number]
            if order['state']!=before: return jsonify(error='Invalid order state'),409
            order['state']=after
            return jsonify(render(order))

    @app.after_request
    def trace(response):
        print(f'[HTTP] {request.method} {request.path} -> {response.status_code}',flush=True)
        return response
    return app

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8011)
    args=parser.parse_args()
    app=create_app()
    print('Demo Bearer token:',make_token(app.config['JWT_SECRET']),flush=True)
    app.run(host='127.0.0.1',port=args.port,debug=False)
