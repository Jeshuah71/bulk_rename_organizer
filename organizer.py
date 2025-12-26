from __future__ import annotations

import re
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# =========================
# CONFIG
# =========================
DRY_RUN = True  # Ponlo en False cuando ya confíes en el resultado
TARGET_FOLDER = Path.home() / "Downloads"  # Cambia esto si quieres

# Si RENAME_FILES = True, renombra a: <prefijo>_<YYYYMMDD>_<contador>.<ext>
RENAME_FILES = True
RENAME_PREFIX = "file"

# Ignora carpetas típicas (para no mover cosas raras)
IGNORE_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules"}

# Mapeo de extensiones a carpetas destino
EXT_TO_FOLDER = {
    # Imágenes
    ".jpg": "Images", ".jpeg": "Images", ".png": "Images", ".gif": "Images", ".webp": "Images", ".bmp": "Images",
    ".tiff": "Images", ".svg": "Images",

    # Documentos
    ".pdf": "Documents", ".doc": "Documents", ".docx": "Documents", ".txt": "Documents", ".rtf": "Documents",
    ".odt": "Documents", ".xls": "Documents", ".xlsx": "Documents", ".ppt": "Documents", ".pptx": "Documents",
    ".csv": "Documents",

    # Videos
    ".mp4": "Videos", ".mov": "Videos", ".mkv": "Videos", ".avi": "Videos", ".webm": "Videos",

    # Audio
    ".mp3": "Audio", ".wav": "Audio", ".flac": "Audio", ".m4a": "Audio", ".aac": "Audio", ".ogg": "Audio",

    # Comprimidos
    ".zip": "Archives", ".rar": "Archives", ".7z": "Archives", ".tar": "Archives", ".gz": "Archives",

    # Código
    ".py": "Code", ".js": "Code", ".ts": "Code", ".html": "Code", ".css": "Code", ".json": "Code",
    ".java": "Code", ".c": "Code", ".cpp": "Code", ".cs": "Code", ".go": "Code", ".rb": "Code", ".php": "Code",
    ".ipynb": "Code",
}


@dataclass
class PlanItem:
    src: Path
    dst: Path


def safe_filename(name: str) -> str:
    """
    Limpia nombre: quita espacios dobles, caracteres raros, etc.
    """
    name = name.strip()
    name = re.sub(r"\s+", " ", name)
    # Reemplaza caracteres que suelen dar problemas en Windows/macOS
    name = re.sub(r'[<>:"/\\|?*\x00-\x1F]', "_", name)
    return name


def avoid_overwrite(dst: Path) -> Path:
    """
    Si dst existe, genera dst con sufijo _1, _2, ...
    """
    if not dst.exists():
        return dst

    stem = dst.stem
    suffix = dst.suffix
    parent = dst.parent

    i = 1
    while True:
        candidate = parent / f"{stem}_{i}{suffix}"
        if not candidate.exists():
            return candidate
        i += 1


def choose_folder(p: Path) -> str:
    ext = p.suffix.lower()
    return EXT_TO_FOLDER.get(ext, "Others")


def build_new_name(p: Path, counter: int) -> str:
    """
    Genera nombre nuevo y conservador.
    """
    date = datetime.now().strftime("%Y%m%d")
    ext = p.suffix.lower()
    return f"{RENAME_PREFIX}_{date}_{counter:04d}{ext}"


def plan_moves(folder: Path) -> list[PlanItem]:
    if not folder.exists() or not folder.is_dir():
        raise ValueError(f"No existe o no es carpeta: {folder}")

    items: list[PlanItem] = []
    counter = 1

    for p in sorted(folder.rglob("*")):
        if p.is_dir():
            if p.name in IGNORE_DIRS:
                # No bajamos dentro de estas carpetas
                continue
            continue

        # Evita mover archivos dentro de subcarpetas "destino" si ya existen
        if p.parent.name in set(EXT_TO_FOLDER.values()) | {"Others"}:
            continue

        target_sub = choose_folder(p)
        dest_dir = folder / target_sub
        dest_dir.mkdir(exist_ok=True)

        src_name = safe_filename(p.name)

        if RENAME_FILES:
            new_name = build_new_name(p, counter)
            counter += 1
        else:
            new_name = src_name

        dst = dest_dir / safe_filename(new_name)
        dst = avoid_overwrite(dst)

        items.append(PlanItem(src=p, dst=dst))

    return items


def apply_plan(plan: list[PlanItem]) -> None:
    for it in plan:
        print(f"{'[DRY]' if DRY_RUN else '[DO] '} {it.src}  ->  {it.dst}")
        if DRY_RUN:
            continue

        it.dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(it.src), str(it.dst))


def main():
    folder = TARGET_FOLDER
    plan = plan_moves(folder)
    print(f"\nArchivos a mover: {len(plan)}")
    if len(plan) == 0:
        print("Nada que hacer.")
        return

    apply_plan(plan)
    if DRY_RUN:
        print("\nDRY_RUN=True: no se movió nada. Cambia a False para aplicar de verdad.")


if __name__ == "__main__":
    main()
