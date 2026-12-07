from fastapi import FastAPI

from resultarapp import __version__

DISCLAIMER = (
    "ResultarAPP es informativa y no oficial. No vende boletas ni intermedia apuestas. "
    "Vale siempre el extracto oficial de cada lotería."
)

app = FastAPI(
    title="ResultarAPP",
    version=__version__,
    description=DISCLAIMER,
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__, "disclaimer": DISCLAIMER}
