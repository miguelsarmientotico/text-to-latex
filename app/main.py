from typing import Union
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

import subprocess
import tempfile
import logging
import os
from dotenv import load_dotenv

load_dotenv()

PREFIX = os.getenv("PREFIX", "/")

app = FastAPI(
    root_path=PREFIX,
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

class ConvertRequest(BaseModel):
    input_text: str


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}


@app.post("/convert")
async def convert(from_format: str, to_format: str, request: ConvertRequest):
    result = subprocess.run(
        ["pandoc", "-f", from_format, "-t", to_format],
        input=request.input_text.encode(),
        capture_output=True
    )
    return {"output": result.stdout.decode()}


@app.post("/convert/pdf")
async def generate_pdf(request: dict):
    logging.info("convert/pdf")

    # Crear archivo .tex temporal
    with tempfile.NamedTemporaryFile(suffix=".tex", delete=False, dir=tempfile.gettempdir()) as tex_file:
        tex_filename = tex_file.name
        tex_file.write(request["input_text"].encode())

    temp_dir = tempfile.gettempdir()
    # Extraer solo el nombre del archivo, sin la ruta
    tex_basename = os.path.basename(tex_filename).replace(".tex", "")

    process = subprocess.run(
        [
            "latexmk",
            "-pdf",
            f"-jobname={tex_basename}",
            f"-output-directory={temp_dir}",
            tex_filename
        ],
        capture_output=True
    )

    if process.returncode != 0:
        return {"error": "Error al generar el PDF", "details": process.stderr.decode()}

    pdf_path = os.path.join(temp_dir, f"{tex_basename}.pdf")
    logging.info(f"PDF generado en: {pdf_path}")

    return FileResponse(pdf_path, media_type="application/pdf", filename="output.pdf")

@app.post("/convert-to-file/pdf")
async def generate_pdf(file: UploadFile = File(...)):
    logging.info("convert/pdf")

    # Crear archivo .tex temporal
    with tempfile.NamedTemporaryFile(suffix=".tex", delete=False, dir=tempfile.gettempdir()) as tex_file:
        tex_filename = tex_file.name
        content_file = await file.read()
        content = content_file.decode()
        with open(tex_filename, "w", encoding="utf-8") as tex_file:  # Abrir en modo texto
            tex_file.write(content)

    temp_dir = tempfile.gettempdir()
    # Extraer solo el nombre del archivo, sin la ruta
    tex_basename = os.path.basename(tex_filename).replace(".tex", "")

    process = subprocess.run(
        [
            "latexmk",
            "-pdf",
            "-f",
            f"-jobname={tex_basename}",
            f"-output-directory={temp_dir}",
            tex_filename
        ],
        capture_output=True
    )

    if process.returncode != 0:
        return {"error": "Error al generar el PDF", "details": process.stderr.decode()}

    pdf_path = os.path.join(temp_dir, f"{tex_basename}.pdf")
    logging.info(f"PDF generado en: {pdf_path}")

    return FileResponse(pdf_path, media_type="application/pdf", filename="output.pdf")
