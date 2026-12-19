"""Load synthetic fixtures. Idempotent inserts never overwrite operational data."""
from .store import initialize,transaction, execute
from datetime import datetime,timezone,timedelta
from pathlib import Path
import json
def seed():
    fixture=json.loads((Path(__file__).parent.parent/"examples"/"seed.json").read_text())
    initialize()
    day=datetime.now(timezone.utc).date()
    with transaction() as db:
        for s in fixture["suppliers"]:
            execute(db,"INSERT INTO suppliers(id,name,lead_days) VALUES(?,?,?) ON CONFLICT(id) DO NOTHING",(s["id"],s["name"],s["lead_days"]))
        for i in fixture["inventory"]:
            execute(db,"INSERT INTO inventory(sku,name,supplier_id,on_hand) VALUES(?,?,?,?) ON CONFLICT(sku) DO NOTHING",(i["sku"],i["name"],i["supplier_id"],i["on_hand"]))
        for sku,vals in fixture["daily_demand"].items():
            for n in range(28):
                execute(db,"INSERT INTO sales(sku,day,qty) VALUES(?,?,?) ON CONFLICT(sku,day) DO NOTHING",(sku,str(day-timedelta(days=28-n)),vals[n%len(vals)]))
        for p in fixture["orders"]:
            received=str(day+timedelta(days=p["received_offset"])) if p["received_offset"] is not None else None
            execute(db,"INSERT INTO po(id,sku,qty,due,received,status) VALUES(?,?,?,?,?,?) ON CONFLICT(id) DO NOTHING",(p["id"],p["sku"],p["qty"],str(day+timedelta(days=p["due_offset"])),received,p["status"]))
if __name__=="__main__": seed()
