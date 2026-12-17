import csv, os
from pathlib import Path
from fastapi import FastAPI, HTTPException, Header, Query

DATA_DIR=Path(os.getenv("RETAIL_DATA_DIR","data/generated"))
app=FastAPI(title="GlobalRetail Enterprise Mock APIs",version="1.0.0",
            description="Synthetic PIM, SAP, Magento, Salesforce and WMS-style APIs.")

def read_rows(filename):
    path=DATA_DIR/filename
    if not path.exists():
        raise HTTPException(503,detail=f"Dataset missing: {path}. Run generate.py first.")
    with path.open(newline="",encoding="utf-8") as f:
        return list(csv.DictReader(f))

def find_one(filename,key,value):
    for row in read_rows(filename):
        if row.get(key)==value: return row
    return None

def guard(tenant):
    # Demo-only header check; production must validate signed identity tokens.
    if tenant not in (None,"TENANT-001"):
        raise HTTPException(403,"Tenant access denied")

@app.get("/health")
def health():
    return {"status":"ok","service":"globalretail-mock-apis","synthetic_data":True}

@app.get("/pim/products")
def pim_products(limit:int=Query(50,ge=1,le=500),offset:int=Query(0,ge=0),x_tenant_id:str|None=Header(default=None)):
    guard(x_tenant_id); data=read_rows("products.csv")
    return {"source":"PIM","items":data[offset:offset+limit],"total":len(data)}

@app.get("/pim/products/{sku}")
def pim_product(sku:str,x_tenant_id:str|None=Header(default=None)):
    guard(x_tenant_id); row=find_one("products.csv","sku",sku)
    if not row: raise HTTPException(404,"Product not found")
    return {"source":"PIM","product":row}

@app.get("/magento/products/{sku}")
def magento_product(sku:str,x_tenant_id:str|None=Header(default=None)):
    guard(x_tenant_id); row=find_one("products.csv","sku",sku)
    if not row: raise HTTPException(404,"Product not found")
    return {"source":"Magento","product":row}

@app.get("/sap/inventory/{sku}")
def sap_inventory(sku:str,x_tenant_id:str|None=Header(default=None)):
    guard(x_tenant_id); data=[r for r in read_rows("inventory.csv") if r["sku"]==sku]
    if not data: raise HTTPException(404,"Inventory not found")
    return {"source":"SAP","material_id":sku,"items":data,
            "total_available":sum(int(x["available_qty"]) for x in data)}

@app.get("/magento/orders/{order_id}")
def magento_order(order_id:str,x_tenant_id:str|None=Header(default=None)):
    guard(x_tenant_id); order=find_one("orders.csv","order_id",order_id)
    if not order: raise HTTPException(404,"Order not found")
    items=[r for r in read_rows("order_items.csv") if r["order_id"]==order_id]
    return {"source":"Magento","order":order,"items":items}

@app.get("/salesforce/cases")
def salesforce_cases(status:str|None=None,limit:int=Query(50,ge=1,le=500),x_tenant_id:str|None=Header(default=None)):
    guard(x_tenant_id); data=read_rows("crm_cases.csv")
    if status: data=[r for r in data if r["status"]==status]
    return {"source":"Salesforce","items":data[:limit],"total":len(data)}

@app.get("/salesforce/cases/{case_id}")
def salesforce_case(case_id:str,x_tenant_id:str|None=Header(default=None)):
    guard(x_tenant_id); row=find_one("crm_cases.csv","case_id",case_id)
    if not row: raise HTTPException(404,"Case not found")
    return {"source":"Salesforce","case":row}

@app.get("/wms/warehouses")
def warehouses(x_tenant_id:str|None=Header(default=None)):
    guard(x_tenant_id); return {"source":"WMS","items":read_rows("warehouses.csv")}

@app.get("/sap/purchase-orders/{po_id}")
def purchase_order(po_id:str,x_tenant_id:str|None=Header(default=None)):
    guard(x_tenant_id); row=find_one("purchase_orders.csv","purchase_order_id",po_id)
    if not row: raise HTTPException(404,"Purchase order not found")
    return {"source":"SAP","purchase_order":row}
