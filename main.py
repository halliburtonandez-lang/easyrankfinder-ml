# main.py - EasyRankFinder ML V3 API
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="EasyRankFinder ML V3")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def predict_v3(impressions: float, ctr: float, country: str, engine: str):
    if impressions >= 50 and ctr < 2:
        base = 3
    elif ctr >= 5:
        base = 1
    elif impressions <= 20 and ctr >= 2:
        base = 1
    elif impressions >= 40 and ctr < 1:
        base = 3
    else:
        base = 2
    if country in ["USA", "France", "Germany"]:
        base = min(3, base + 1)
    if engine == "Bing":
        base = max(1, base - 1)
    return base

def estimate_stats(keyword: str):
    kw = keyword.lower()
    words = len(kw.split())
    impressions = max(9, 85 - (words * 12) - len(kw) * 0.3)
    platforms = ["walmart", "etsy", "youtube", "tiktok", "amazon", "yahoo", "ebay"]
    if any(p in kw for p in platforms):
        impressions -= 8
        ctr = 3.0
    elif "free" in kw or "no signup" in kw:
        ctr = 3.2
    elif "beginner" in kw or "small blog" in kw or "for beginners" in kw:
        ctr = 3.0
    else:
        ctr = 1.5
    return round(impressions, 1), ctr

LABELS = {1: "Easy", 2: "Medium", 3: "Hard"}
COLORS = {1: "#22c55e", 2: "#f59e0b", 3: "#ef4444"}

@app.get("/")
def home():
    return {"status": "EasyRankFinder ML V3 is live"}

@app.get("/predict")
def predict(keyword: str, country: str = "USA", engine: str = "Bing"):
    impressions, ctr = estimate_stats(keyword)
    score = predict_v3(impressions, ctr, country, engine)
    difficulty = LABELS[score]
    if difficulty == "Easy":
        advice = f"Go for it on {engine} {country}. Low competition, you can get #1 like 'easy rank' on Bing."
    elif difficulty == "Medium":
        advice = f"Winnable on {engine} {country}. Make 1 page / FAQ for this keyword, use 'Free, no signup' in title."
    else:
        advice = f"Avoid for now on {engine} {country}. Too broad, you'll get 0 clicks like 'rank finder' on Google did."
    return {
        "keyword": keyword,
        "country": country,
        "engine": engine,
        "difficulty": difficulty,
        "score": score,
        "color": COLORS[score],
        "estimated_impressions": impressions,
        "estimated_ctr": ctr,
        "advice": advice
    }

@app.get("/top10")
def top10(country: str = "USA", engine: str = "Bing"):
    keywords = [
        "easy rank finder for walmart sellers",
        "best rank tracker for small blog usa",
        "yahoo keyword rank checker free",
        "free easy rank tool no signup",
        "free rank finder for etsy",
        "easy rank checker for youtube",
        "easy keywords for tiktok shop",
        "keyword finder for amazon beginners",
        "low competition keywords for youtube",
        "find easy to rank keywords free",
    ]
    results = []
    for kw in keywords:
        imp, ctr = estimate_stats(kw)
        score = predict_v3(imp, ctr, country, engine)
        results.append({"keyword": kw, "difficulty": LABELS[score], "color": COLORS[score], "impressions": imp})
    return {"country": country, "engine": engine, "results": results}
