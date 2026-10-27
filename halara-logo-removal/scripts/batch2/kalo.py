"""Kalodata shop API replay. Credentials are read from cookie.txt, never inlined."""
import json, os, time
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
SHOP = "7495304734897637668"
START, END = "2025-10-25", "2026-10-24"
COOKIE = open(os.path.join(HERE, "cookie.txt"), encoding="utf-8").read().strip()

H = {
    "accept": "application/json, text/plain, */*",
    "content-type": "application/json",
    "cookie": COOKIE,
    "country": "US", "currency": "USD", "language": "en-US",
    "origin": "https://www.kalodata.com",
    "referer": f"https://www.kalodata.com/shop/detail?id={SHOP}&language=en-US&currency=USD&region=US&tab=video",
    "user-agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/155.0.0.0 Safari/537.36"),
}
B = "https://www.kalodata.com"

def post(path, payload, tries=4):
    for t in range(tries):
        r = requests.post(B + path, headers=H, data=json.dumps(payload), timeout=60)
        if r.status_code == 200:
            try: return r.json()
            except Exception: pass
        time.sleep(1.5 * (t + 1))
    return {"success": False, "status": r.status_code, "text": r.text[:200]}

def videos(page=1, size=50, sort_field="revenue"):
    return post("/shop/detail/searchVideos", {
        "id": SHOP, "startDate": START, "endDate": END,
        "cateIds": [], "authority": True, "videoType": "", "creatorNickName": "",
        "pageNo": page, "pageSize": size,
        "sort": [{"field": sort_field, "type": "DESC"}]})

def video_count():
    return post("/shop/detail/searchVideos/count", {
        "id": SHOP, "startDate": START, "endDate": END,
        "cateIds": [], "authority": True, "videoType": "", "creatorNickName": "",
        "pageNo": 1, "pageSize": 10, "sort": [{"field": "revenue", "type": "DESC"}]})

def products(page=1, size=50):
    return post("/shop/detail/product/queryList", {
        "id": SHOP, "startDate": START, "endDate": END,
        "cateIds": [], "authority": True, "pageNo": page, "pageSize": size,
        "sort": [{"field": "revenue", "type": "DESC"}], "productType": ""})
