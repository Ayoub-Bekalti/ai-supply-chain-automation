import os,tempfile,unittest,json
from pathlib import Path
from datetime import date,timedelta
from fastapi.testclient import TestClient
from app.main import app
from app.analytics import forecast
from app.seed import seed
class SystemTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.pg=bool(os.getenv("PGHOST"))
        os.environ["SQLITE_PATH"]=self.temp.name+"/test.db"
        os.environ["INTERNAL_API_TOKEN"]="local-test-key-at-least-24-characters"
        os.environ["SMTP_HOST"]=""
        os.environ["OLLAMA_URL"]=""
        self.client=TestClient(app).__enter__()
        seed()
        self.headers={"X-API-Key":os.environ["INTERNAL_API_TOKEN"]}
    def tearDown(self):
        self.client.__exit__(None,None,None);self.temp.cleanup()
    def test_auth_health(self):
        self.assertEqual(self.client.get("/health").status_code,200)
        self.assertEqual(self.client.get("/v1/metrics").status_code,401)
        self.assertEqual(self.client.get("/v1/metrics",headers=self.headers).status_code,200)
    def test_forecast(self):
        result=forecast([],7,0,0,date.today())
        self.assertEqual(result["status"],"insufficient_history")
        d=date.today()
        result=forecast([{"day":str(d-timedelta(days=i)),"qty":10} for i in range(1,29)],7,50,0,d)
        self.assertEqual(result["reorder_point"],70)
        self.assertEqual(result["recommended_qty"],90)
    def test_scan_report_and_outbox(self):
        for _ in range(2): self.assertEqual(self.client.post("/v1/scans",headers=self.headers).status_code,200)
        result=self.client.get("/v1/metrics",headers=self.headers).json()
        self.assertGreaterEqual(result["kpis"]["low_stock"],1)
        self.assertEqual(len(result["alerts"]),len({a["id"] for a in result["alerts"]}))
        self.assertEqual(self.client.post("/v1/reports",headers=self.headers).json()["mode"],"deterministic")
        self.assertEqual(self.client.post("/v1/notifications",headers=self.headers).json()["mode"],"outbox")
        self.assertIn("Supply chain control tower",self.client.get("/").text)
    def test_order_and_receipt_idempotency(self):
        import uuid
        p={"id":"TEST-"+uuid.uuid4().hex,"sku":"BEAR-01","qty":10,"due":str(date.today())}
        initial=next(i for i in self.client.get("/v1/metrics",headers=self.headers).json()["inventory"] if i["sku"]==p["sku"])["on_hand"]
        for _ in range(2): self.assertEqual(self.client.post("/v1/orders",json=p,headers=self.headers).status_code,201)
        self.assertEqual(self.client.post("/v1/orders",json=p|{"qty":11},headers=self.headers).status_code,409)
        for _ in range(2): self.assertEqual(self.client.post("/v1/receipts",json={"id":p["id"],"received":str(date.today())},headers=self.headers).status_code,200)
        after=next(i for i in self.client.get("/v1/metrics",headers=self.headers).json()["inventory"] if i["sku"]==p["sku"])["on_hand"]
        self.assertEqual(after-initial,10)
    def test_master_data_snapshots(self):
        for _ in range(2):
            self.assertEqual(self.client.post("/v1/suppliers",json={"id":"TEST-S","name":"Synthetic supplier","lead_days":3},headers=self.headers).status_code,200)
            self.assertEqual(self.client.post("/v1/inventory",json={"sku":"TEST-SKU","name":"Synthetic item","supplier_id":"TEST-S","on_hand":8},headers=self.headers).status_code,200)
        result=self.client.get("/v1/metrics",headers=self.headers).json()
        item=next(i for i in result["inventory"] if i["sku"]=="TEST-SKU")
        self.assertEqual(item["on_hand"],8)
        self.assertEqual(item["status"],"insufficient_history")
    def test_validations(self):
        self.assertEqual(self.client.post("/v1/orders",json={"id":"X","sku":"NO-SKU","qty":1,"due":str(date.today())},headers=self.headers).status_code,404)
        self.assertEqual(self.client.post("/v1/sales",json={"sku":"BEAR-01","day":str(date.today()+timedelta(days=1)),"qty":7},headers=self.headers).status_code,422)
    def test_workflows(self):
        for path in Path("workflows").glob("*.json"):
            flow=json.loads(path.read_text())
            names={n["name"] for n in flow["nodes"]}
            self.assertFalse(flow["active"])
            for source,connections in flow["connections"].items():
                self.assertIn(source,names)
                for target in connections["main"][0]: self.assertIn(target["node"],names)
