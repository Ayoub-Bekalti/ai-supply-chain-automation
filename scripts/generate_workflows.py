"""Generate native n8n export JSON from small reusable components."""
import json, uuid
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def node(name,typ,version,params,x,y=0,**extra):
    return {"id":str(uuid.uuid5(uuid.NAMESPACE_URL,name+typ)),"name":name,"type":"n8n-nodes-base."+typ,"typeVersion":version,"position":[x,y],"parameters":params,**extra}
def api(name,path,x,body=None,y=0):
    params={"method":"POST","url":"http://api:8000/v1/"+path,"sendHeaders":True,"headerParameters":{"parameters":[{"name":"X-API-Key","value":"={{ $env.INTERNAL_API_TOKEN }}"}]},"options":{"timeout":110000}}
    if body is not None: params.update({"sendBody":True,"specifyBody":"json","jsonBody":body})
    return node(name,"httpRequest",4.2,params,x,y,retryOnFail=True,maxTries=3,waitBetweenTries=2000)
def manual(x=0,y=0): return node("Run manually","manualTrigger",1,{},x,y)
def schedule(name,hours,y=160): return node(name,"scheduleTrigger",1.2,{"rule":{"interval":[{"field":"hours","hoursInterval":hours}]}},0,y)
def write(filename,name,nodes,edges):
    connections={}
    for source,target in edges:
        connections.setdefault(source,{"main":[[]]})["main"][0].append({"node":target,"type":"main","index":0})
    content={"name":name,"nodes":nodes,"connections":connections,"active":False,"settings":{"executionOrder":"v1"},"pinData":{},"tags":[],"versionId":str(uuid.uuid5(uuid.NAMESPACE_URL,name))}
    (root/"workflows"/filename).write_text(json.dumps(content,indent=2)+"\n")
write("01-inventory-scan.json","Supply • Inventory Scan & Exceptions",[manual(),schedule("Hourly",1),api("Forecast & generate exceptions","scans",300),api("Dispatch or queue notifications","notifications",570)],[("Run manually","Forecast & generate exceptions"),("Hourly","Forecast & generate exceptions"),("Forecast & generate exceptions","Dispatch or queue notifications")])
write("02-management-report.json","Supply • Management Report",[manual(),schedule("Every 24 hours",24),api("Refresh forecast","scans",300),api("Generate management report","reports",570)],[("Run manually","Refresh forecast"),("Every 24 hours","Refresh forecast"),("Refresh forecast","Generate management report")])
for i,path,title in [(3,"orders","Purchase Order"),(4,"receipts","Goods Receipt"),(5,"sales","Daily Demand"),(6,"suppliers","Supplier Master"),(7,"inventory","Stock Snapshot")]:
    webhook=node("Authenticated webhook","webhook",2,{"httpMethod":"POST","path":"supply-"+path,"authentication":"headerAuth","responseMode":"lastNode","options":{}},0,webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL,path)),credentials={"httpHeaderAuth":{"id":"SupplyInboundHeader","name":"Supply Inbound Header"}})
    dest=api("Validate and persist",path,300,"={{ JSON.stringify($json.body) }}")
    write(f"{i:02d}-{path}.json","Supply • "+title,[webhook,dest],[("Authenticated webhook","Validate and persist")])
