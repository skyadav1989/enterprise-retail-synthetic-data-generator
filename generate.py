import argparse, csv, json, random, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from faker import Faker

UTC = timezone.utc
CATEGORIES = {
    "Furniture Hardware": ["Hinges", "Drawer Slides", "Handles", "Connectors"],
    "Kitchen": ["Faucets", "Sinks", "Cabinet Accessories"],
    "Lighting": ["LED Panels", "Bulbs", "Drivers"],
    "Electrical": ["Switches", "Sockets", "Cables"],
    "Tools": ["Drills", "Screwdrivers", "Fasteners"],
}
BRANDS = ["Hettich", "Havells", "Bosch", "Philips", "NordicHome", "GenericPro"]

def stamp(dt=None):
    dt = dt or datetime.now(UTC)
    return dt.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")

def csv_write(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for row in rows:
            w.writerow(row); count += 1
    return count

def jsonl_write(path, rows):
    count = 0
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n"); count += 1
    return count

def main():
    ap = argparse.ArgumentParser(description="Generate linked synthetic enterprise retail datasets.")
    ap.add_argument("--profile", choices=["demo", "enterprise"], default="demo")
    ap.add_argument("--output", default="data/generated")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--products", type=int)
    ap.add_argument("--customers", type=int)
    ap.add_argument("--orders", type=int)
    ap.add_argument("--warehouses", type=int)
    ap.add_argument("--suppliers", type=int)
    ap.add_argument("--cases", type=int)
    ap.add_argument("--purchase-orders", type=int)
    ap.add_argument("--max-items-per-order", type=int, default=5)
    ap.add_argument("--parquet", action="store_true")
    a = ap.parse_args()
    defaults = (dict(products=500, customers=300, orders=1200, warehouses=5, suppliers=30, cases=500, purchase_orders=300)
                if a.profile == "demo" else
                dict(products=60000, customers=50000, orders=200000, warehouses=50, suppliers=2000, cases=100000, purchase_orders=30000))
    n = {k: getattr(a, k) if getattr(a, k) is not None else v for k, v in defaults.items()}
    rng, fake = random.Random(a.seed), Faker()
    Faker.seed(a.seed); fake.seed_instance(a.seed)
    out = Path(a.output); out.mkdir(parents=True, exist_ok=True)
    manifest = {"dataset":"GlobalRetail Synthetic Enterprise Sandbox","synthetic":True,
                "seed":a.seed,"profile":a.profile,"generated_at":stamp(),"counts":n,"files":{}}

    products = []
    for i in range(1, n["products"] + 1):
        cat = rng.choice(list(CATEGORIES)); sub = rng.choice(CATEGORIES[cat]); brand = rng.choice(BRANDS)
        sku = f"MAT-{i:06d}"; name = f"{brand} {sub.rstrip('s')} {rng.choice(['Pro','Premium','Standard'])} {i:05d}"
        products.append({"sku":sku,"product_id":f"PROD-{i:07d}","name":name,"brand":brand,
            "category":cat,"subcategory":sub,"description":f"{name}. {fake.sentence()}",
            "unit_price":round(rng.uniform(5,1500),2),"currency":"USD","unit":rng.choice(["EA","BOX","M","KG"]),
            "material":rng.choice(["Steel","Aluminium","Brass","Plastic","Wood"]),
            "finish":rng.choice(["Nickel","Chrome","Matte Black","White"]),
            "country_of_origin":rng.choice(["IN","DE","US","CN","IT"]),
            "active":str(rng.random() > .05).lower(),"pim_status":rng.choice(["approved","approved","draft","review"]),
            "updated_at":stamp(datetime.now(UTC)-timedelta(days=rng.randint(0,365)))})
    customers = []
    for i in range(1, n["customers"] + 1):
        customers.append({"customer_id":f"CUST-{i:07d}","first_name":fake.first_name(),"last_name":fake.last_name(),
            "email":f"customer{i:07d}@example.test","phone":fake.phone_number()[:30],
            "company":fake.company() if rng.random()<.25 else "","city":fake.city(),"state":fake.state_abbr(),
            "country":rng.choice(["IN","US","GB","DE","AU"]),
            "customer_segment":rng.choice(["consumer","small_business","enterprise"]),
            "created_at":stamp(datetime.now(UTC)-timedelta(days=rng.randint(1,1800)))})
    warehouses = []
    for i in range(1, n["warehouses"] + 1):
        warehouses.append({"warehouse_id":f"WH-{i:03d}","plant_id":f"PLANT-{i:03d}",
            "warehouse_name":f"{fake.city()} Distribution Center {i}",
            "region":["North","South","East","West","Central"][(i-1)%5],
            "city":fake.city(),"country":rng.choice(["IN","US","DE"]),
            "storage_location":f"SL-{i:03d}","active":"true"})
    suppliers = [{"supplier_id":f"SUP-{i:05d}","supplier_name":fake.company(),
        "email":f"supplier{i:05d}@example.test","country":fake.current_country_code(),
        "payment_terms":rng.choice(["NET30","NET45","NET60"]),
        "status":"on_hold" if i%13==0 else "active"} for i in range(1,n["suppliers"]+1)]

    for name, rows in [("products.csv",products),("customers.csv",customers),
                       ("warehouses.csv",warehouses),("suppliers.csv",suppliers)]:
        manifest["files"][name] = csv_write(out/name, list(rows[0]), rows)

    def inventory_rows():
        for p in products:
            for wh in warehouses:
                onhand=rng.randint(0,500); reserved=rng.randint(0,min(onhand,100))
                yield {"material_id":p["sku"],"sku":p["sku"],"plant_id":wh["plant_id"],
                    "warehouse_id":wh["warehouse_id"],"storage_location":wh["storage_location"],
                    "on_hand_qty":onhand,"reserved_qty":reserved,"available_qty":onhand-reserved,
                    "unit":p["unit"],"last_updated":stamp()}
    inv_fields=["material_id","sku","plant_id","warehouse_id","storage_location","on_hand_qty","reserved_qty","available_qty","unit","last_updated"]
    manifest["files"]["inventory.csv"]=csv_write(out/"inventory.csv",inv_fields,inventory_rows())

    orders=[]
    for i in range(1,n["orders"]+1):
        c=rng.choice(customers); status=rng.choices(["pending","processing","shipped","delivered","cancelled"],[8,12,15,60,5])[0]
        orders.append({"order_id":f"ORD-{i:08d}","customer_id":c["customer_id"],
            "order_date":stamp(datetime.now(UTC)-timedelta(days=rng.randint(0,730))),
            "status":status,"sales_channel":rng.choice(["web","mobile","marketplace","store"]),
            "currency":"USD","shipping_city":c["city"],"shipping_country":c["country"],
            "payment_status":"refunded" if status=="cancelled" else rng.choice(["paid","paid","pending"])})
    manifest["files"]["orders.csv"]=csv_write(out/"orders.csv",list(orders[0]),orders)

    def item_rows():
        line=0
        for oi in range(1,n["orders"]+1):
            oid=f"ORD-{oi:08d}"
            for _ in range(rng.randint(1,a.max_items_per_order)):
                p=rng.choice(products); qty=rng.randint(1,5); line+=1
                yield {"order_item_id":f"ITEM-{line:09d}","order_id":oid,"sku":p["sku"],
                    "quantity":qty,"unit_price":p["unit_price"],"line_total":round(qty*p["unit_price"],2)}
    manifest["files"]["order_items.csv"]=csv_write(out/"order_items.csv",
        ["order_item_id","order_id","sku","quantity","unit_price","line_total"],item_rows())

    def case_rows():
        for i in range(1,n["cases"]+1):
            c=rng.choice(customers)
            yield {"case_id":f"CASE-{i:08d}","customer_id":c["customer_id"],
                "case_type":rng.choice(["Product question","Order status","Return request","Delivery issue","Warranty claim"]),
                "subject":fake.sentence(nb_words=8),"description":fake.paragraph(nb_sentences=3),
                "priority":rng.choice(["low","medium","high","urgent"]),
                "status":rng.choice(["new","open","pending","resolved","closed"]),
                "created_at":stamp(datetime.now(UTC)-timedelta(days=rng.randint(0,365))),
                "source":rng.choice(["email","web","phone","chat"])}
    manifest["files"]["crm_cases.csv"]=csv_write(out/"crm_cases.csv",
        ["case_id","customer_id","case_type","subject","description","priority","status","created_at","source"],case_rows())

    def po_rows():
        for i in range(1,n["purchase_orders"]+1):
            s,p,w=rng.choice(suppliers),rng.choice(products),rng.choice(warehouses); qty=rng.randint(10,1000)
            yield {"purchase_order_id":f"PO-{i:08d}","supplier_id":s["supplier_id"],"sku":p["sku"],
                "plant_id":w["plant_id"],"warehouse_id":w["warehouse_id"],"quantity":qty,
                "unit_cost":round(p["unit_price"]*rng.uniform(.35,.75),2),
                "status":rng.choice(["created","approved","sent","received","cancelled"]),
                "created_at":stamp(datetime.now(UTC)-timedelta(days=rng.randint(0,365)))}
    manifest["files"]["purchase_orders.csv"]=csv_write(out/"purchase_orders.csv",
        ["purchase_order_id","supplier_id","sku","plant_id","warehouse_id","quantity","unit_cost","status","created_at"],po_rows())

    docs_dir=out/"documents"; docs_dir.mkdir(exist_ok=True)
    def docs():
        for p in products:
            content=(f"# {p['name']}\\n\\nSKU: {p['sku']}\\nBrand: {p['brand']}\\n"
                f"Category: {p['category']} / {p['subcategory']}\\nDescription: {p['description']}\\n"
                f"Material: {p['material']}\\nFinish: {p['finish']}\\n"
                f"Price: {p['currency']} {p['unit_price']}\\nWarranty: 12 months against manufacturing defects.")
            yield {"document_id":f"DOC-{p['sku']}","document_type":"product_specification",
                   "sku":p["sku"],"title":f"{p['name']} - Product Specification","content":content}
    def event_rows():
        event_types=["product.updated","inventory.adjusted","order.created","order.status_changed"]
        for i in range(1,max(len(products),len(orders))+1):
            kind=rng.choice(event_types)
            if kind.startswith(("product","inventory")):
                payload={"sku":products[(i-1)%len(products)]["sku"],"source":"PIM" if kind.startswith("product") else "SAP"}
            else:
                payload={"order_id":orders[(i-1)%len(orders)]["order_id"],"source":"Magento"}
            yield {"event_id":str(uuid.UUID(int=i)),"event_type":kind,"occurred_at":stamp(),
                   "tenant_id":"TENANT-001","payload":payload}
    doc_count=0
    for d in docs():
        (docs_dir/f"{d['document_id']}.md").write_text(d["content"],encoding="utf-8"); doc_count+=1
    manifest["files"]["documents"]=doc_count
    manifest["files"]["product_documents.jsonl"]=jsonl_write(out/"product_documents.jsonl",docs())
    manifest["files"]["events.jsonl"]=jsonl_write(out/"events.jsonl",event_rows())

    if a.parquet:
        try:
            import pandas as pd, pyarrow
            for p in out.glob("*.csv"):
                pd.read_csv(p).to_parquet(p.with_suffix(".parquet"),index=False)
        except ImportError:
            print("Parquet skipped: install pandas and pyarrow.")
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print(json.dumps(manifest,indent=2))

if __name__=="__main__":
    main()
