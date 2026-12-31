import unittest
from pathlib import Path
import yaml
from openapi_spec_validator import validate
from orders_api import create_app,make_token

class OrdersTests(unittest.TestCase):
    def setUp(self):
        self.secret='test-key-'*8
        self.client=create_app(self.secret).test_client()
        self.headers={'Authorization':'Bearer '+make_token(self.secret)}

    def test_auth_and_validation(self):
        self.assertEqual(self.client.get('/api/v1/orders').status_code,401)
        for token in (make_token('wrong'*10),make_token(self.secret,expires=-1),'garbage'):
            self.assertEqual(self.client.get('/api/v1/orders',headers={'Authorization':'Bearer '+token}).status_code,401)
        for payload in ({'item':'x','quantity':0},{'item':'x','quantity':True},None):
            self.assertEqual(self.client.post('/api/v1/orders',json=payload,headers=self.headers).status_code,400)

    def test_hypermedia_lifecycle_and_conflict(self):
        result=self.client.post('/api/v1/orders',json={'item':'Book','quantity':2},headers=self.headers)
        self.assertEqual(result.status_code,201)
        url=result.headers['Location']; links=result.json['_links']
        for _ in range(2):
            updated=self.client.put(url,json={'item':'Book','quantity':3},headers=self.headers)
            self.assertEqual(updated.json['quantity'],3)
        paid=self.client.post(links['pay']['href'],headers=self.headers)
        self.assertEqual(paid.json['state'],'PAID')
        self.assertNotIn('pay',paid.json['_links'])
        self.assertEqual(self.client.delete(url,headers=self.headers).status_code,409)
        shipped=self.client.post(paid.json['_links']['ship']['href'],headers=self.headers)
        self.assertEqual(shipped.json['state'],'SHIPPED')
        self.assertEqual(self.client.post(url+'/pay',headers=self.headers).status_code,409)

    def test_delete_and_not_found(self):
        r=self.client.post('/api/v1/orders',json={'item':'x','quantity':1},headers=self.headers)
        url=r.headers['Location']
        self.assertEqual(self.client.delete(url,headers=self.headers).status_code,204)
        self.assertEqual(self.client.delete(url,headers=self.headers).status_code,404)
        self.assertEqual(self.client.get(url,headers=self.headers).status_code,404)

    def test_openapi_contract(self):
        spec=yaml.safe_load(Path(__file__).with_name('openapi.yaml').read_text())
        validate(spec)
        self.assertEqual(spec['openapi'],'3.0.3')
        with self.client.get('/openapi.yaml') as response:
            self.assertEqual(response.status_code,200)

if __name__=='__main__': unittest.main(verbosity=2)
