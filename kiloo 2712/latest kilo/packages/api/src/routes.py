import json

def resolve_redirect(slug, serial=None):
    # returns (status, location)
    if not slug or ".." in slug:
        return (400, None)
    loc = f"/manual/{slug}" + (f"/{serial}" if serial else "")
    return (308, loc)

def create_paper_request(payload):
    required = ["org","address","sku"]
    for r in required:
        if r not in payload:
            return (400, {"error":"missing "+r})
    return (201, {"status":"OPEN","sla_days":30})

def export_csv(rows):
    return "id,slug,status\n" + "\n".join(f"{r['id']},{r['slug']},{r['status']}" for r in rows)
