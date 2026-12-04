import os
from typing import List
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"

app = FastAPI(title="Research AI Backend", version="1.0.0")

# Restrict browser calls to the published GitHub Pages site.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://bdmovies1213-rgb.github.io",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

class Evidence(BaseModel):
    title: str = Field(default="Untitled source", max_length=300)
    url: str = Field(default="", max_length=1000)
    text: str = Field(default="", max_length=3500)

class AnalyzeRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=180)
    evidence: List[Evidence] = Field(default_factory=list, max_length=20)

@app.get("/")
def root():
    return {"service": "Research AI backend", "status": "ok"}

@app.get("/health")
def health():
    return {"status": "healthy", "model": GEMINI_MODEL}

@app.post("/api/analyze")
async def analyze(payload: AnalyzeRequest):
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=503, detail="Backend is missing the GEMINI_API_KEY environment variable.")

    if not payload.evidence:
        raise HTTPException(status_code=400, detail="No source evidence was supplied. Run a topic search first.")

    source_blocks = []
    for i, item in enumerate(payload.evidence, start=1):
        source_blocks.append(
            f"[S{i}] TITLE: {item.title}\nURL: {item.url}\nEXCERPT:\n{item.text[:3500]}"
        )

    prompt = f"""
You are the evidence-analysis engine for a student research assistant.
Research topic: {payload.topic}

Use ONLY the source excerpts supplied below for factual claims.
Do not invent statistics, study results, pros/cons, consensus, or citations.
If evidence is insufficient or sources disagree, state that clearly.
Cite every substantive claim with source labels such as [S1] or [S2].
Distinguish reported findings from your interpretation.
Do not treat keyword frequency or citation counts as proof of quality.

Return a clear Markdown report with these headings:
1. Executive summary
2. Key findings (with source citations)
3. What the sources agree on
4. Differences or uncertainty
5. Potential benefits (only when supported)
6. Risks and limitations (only when supported)
7. Conclusion
8. Sources used (source label, title, URL)

SOURCE EXCERPTS:
{chr(10).join(source_blocks)}
"""
    body = {"model": GEMINI_MODEL, "input": prompt}
    headers = {"x-goog-api-key": GEMINI_API_KEY, "Content-Type": "application/json"}

    try:
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(GEMINI_URL, headers=headers, json=body)
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Gemini request timed out. Please try again.")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Could not reach the Gemini API.")

    if response.status_code >= 400:
        # Do not return request headers or secrets to the browser.
        try:
            message = response.json().get("error", {}).get("message", "Gemini API request failed.")
        except Exception:
            message = "Gemini API request failed."
        raise HTTPException(status_code=502, detail=message[:500])

    data = response.json()
    text = data.get("output_text")
    if not text:
        # Defensive fallback for response variants.
        chunks = []
        for item in data.get("outputs", []):
            for part in item.get("content", []):
                if isinstance(part, dict) and part.get("text"):
                    chunks.append(part["text"])
        text = "\n".join(chunks)

    if not text:
        raise HTTPException(status_code=502, detail="Gemini returned no text output.")

    return {"analysis": text, "model": GEMINI_MODEL}
