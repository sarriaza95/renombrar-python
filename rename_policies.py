# rename_policies_gui.py
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from zipfile import ZipFile
import re
import pdfplumber

# Regex para PÓLIZA y ASEGURADO
POLIZA_REGEX = re.compile(
    r"(?:P[ÓO]LIZA)\s*[:\-]?\s*([A-Z0-9\-\/]+)",
    flags=re.IGNORECASE | re.UNICODE,
)
ASEGURADO_REGEX = re.compile(
    r"ASEGURADO\s*[:\-]?\s*(?:[^\n\r]*\n)?\s*([A-ZÁÉÍÓÚÑ ]+)",
    flags=re.IGNORECASE | re.UNICODE,
)
ILLEGAL_CHARS = r'<>:"/\\|?*'

def sanitize_filename(name: str) -> str:
    """Elimina caracteres no válidos y acorta el nombre."""
    for ch in ILLEGAL_CHARS:
        name = name.replace(ch, " ")
    name = re.sub(r"\s+", " ", name, flags=re.UNICODE).strip()
    return name[:180]

def extract_zip(zip_path: Path, out_dir: Path) -> Path:
    """Extrae el ZIP a una subcarpeta con el mismo nombre."""
    with ZipFile(zip_path, "r") as zf:
        target = out_dir / zip_path.stem
        target.mkdir(parents=True, exist_ok=True)
        zf.extractall(target)
    return target

def read_pdf_text(pdf_path: Path) -> str:
    text_parts = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            t = page.extract_text(x_tolerance=1, y_tolerance=1) or ""
            text_parts.append(t)
    raw = "\n".join(text_parts)
    raw = raw.replace("\t", " ")
    raw = re.sub(r"[ \u00A0]+", " ", raw)
    return raw

def parse_fields(text: str):
    """Devuelve (poliza, asegurado), tomando la segunda coincidencia de póliza."""
    poliza = None
    asegurado = None

    # Buscar todas las coincidencias y tomar la segunda si existe
    mp_all = POLIZA_REGEX.findall(text)
    if len(mp_all) >= 2:
        poliza = mp_all[1].strip()  # segunda coincidencia
    elif mp_all:
        poliza = mp_all[0].strip()

    # Buscar asegurado
    ma = ASEGURADO_REGEX.search(text)
    if ma:
        asegurado = ma.group(1).strip()

    if not asegurado:
        asegurado = "PENDIENTE"
    if not poliza:
        poliza = "SIN_POLIZA"

    return poliza, asegurado

def build_new_filename(poliza, asegurado):
    return sanitize_filename(f"{poliza} - {asegurado}.pdf")

def find_pdfs(root: Path):
    return [p for p in root.rglob("*.pdf") if p.is_file()]

def rename_file(pdf_path: Path, new_name: str) -> Path:
    target = pdf_path.with_name(new_name)
    if target.exists():
        base = target.stem
        suffix = 2
        while True:
            candidate = pdf_path.with_name(f"{base} ({suffix}){target.suffix}")
            if not candidate.exists():
                target = candidate
                break
            suffix += 1
    pdf_path.rename(target)
    return target

def process(zip_path: Path, out_dir: Path):
    extracted_root = extract_zip(zip_path, out_dir)
    pdfs = find_pdfs(extracted_root)
    if not pdfs:
        messagebox.showwarning("Advertencia", f"No se encontraron PDFs en: {extracted_root}")
        return 1

    ok, fail = 0, 0
    for pdf in pdfs:
        try:
            text = read_pdf_text(pdf)
            poliza, asegurado = parse_fields(text)
            new_name = build_new_filename(poliza, asegurado)
            rename_file(pdf, new_name)
            ok += 1
        except Exception:
            fail += 1
    return ok, fail, extracted_root

def main_gui():
    root = tk.Tk()
    root.withdraw()  # Oculta la ventana principal

    zip_path_str = filedialog.askopenfilename(
        title="Seleccione el archivo ZIP de pólizas",
        filetypes=[("Archivos ZIP", "*.zip")],
    )

    if not zip_path_str:
        messagebox.showwarning("Cancelado", "No se seleccionó ningún archivo ZIP.")
        return

    zip_path = Path(zip_path_str)
    out_dir = zip_path.parent

    ok, fail, extracted_root = process(zip_path, out_dir)
    messagebox.showinfo(
        "Proceso finalizado",
        f"Archivos renombrados: {ok}\nErrores/omitidos: {fail}\nCarpeta de salida: {extracted_root}"
    )

if __name__ == "__main__":
    main_gui()
