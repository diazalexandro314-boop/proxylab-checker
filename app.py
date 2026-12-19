import os, re, asyncio, ipaddress
from urllib.parse import urlparse
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import httpx

app = FastAPI(title="ProxyLab All-in-One")
app.mount("/static", StaticFiles(directory="static"), name="static")

INDEX = open("static/index.html", encoding="utf-8").read()

def normalize_proxy(line):
    s = line.strip()
    if not s:
        return None
    if "://" not in s:
        s = "http://" + s
    p = urlparse(s)
    if p.scheme.lower() not in ("http", "https", "socks4", "socks5", "socks5h"):
        raise ValueError("Tipo no admitido")
    if not p.hostname or not p.port:
        raise ValueError("Formato inválido")
    # Avoid probing local/private proxy endpoints from the hosted server.
    try:
        ip = ipaddress.ip_address(p.hostname)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            raise ValueError("Dirección privada/local bloqueada")
    except ValueError as e:
        if str(e) == "Dirección privada/local bloqueada":
            raise
    return s

async def check_one(raw):
    result = {"proxy": raw, "status": "DEAD", "latency_ms": None,
              "ip": None, "country": None, "isp": None,
              "scamalytics": "NOT_CONFIGURED", "risk": None, "error": None}
    try:
        proxy = normalize_proxy(raw)
        if not proxy:
            return None
        timeout = httpx.Timeout(12.0, connect=8.0)
        async with httpx.AsyncClient(proxy=proxy, timeout=timeout, follow_redirects=True) as client:
            import time
            start = time.perf_counter()
            r = await client.get("https://api.ipify.org?format=json")
            result["latency_ms"] = round((time.perf_counter() - start) * 1000)
            r.raise_for_status()
            ip = r.json().get("ip")
            result["ip"] = ip
            result["status"] = "LIVE"
            try:
                meta = await client.get(f"https://ipwho.is/{ip}")
                data = meta.json()
                if data.get("success"):
                    result["country"] = data.get("country")
                    conn = data.get("connection") or {}
                    result["isp"] = conn.get("isp")
            except Exception:
                pass
            # Scamalytics requires an authorized API/account integration.
            result["scamalytics"] = "API_KEY_REQUIRED"
    except Exception as e:
        result["error"] = str(e)[:180]
    return result

@app.get("/", response_class=HTMLResponse)
async def home():
    return INDEX

@app.post("/api/check")
async def check(proxies: str = Form(...)):
    lines = [x.strip() for x in proxies.splitlines() if x.strip()]
    if len(lines) > 300:
        return JSONResponse({"error": "Máximo 300 proxies por lote en esta versión."}, status_code=400)
    # Keep concurrency modest for hosted free tiers.
    sem = asyncio.Semaphore(15)
    async def limited(line):
        async with sem:
            return await check_one(line)
    results = await asyncio.gather(*(limited(x) for x in lines))
    return {"results": [r for r in results if r]}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
