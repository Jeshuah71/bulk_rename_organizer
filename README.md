# BulkRename + Organizer (Python)

Organiza una carpeta (por defecto `Downloads`) moviendo archivos a subcarpetas por tipo:
Images, Documents, Videos, Audio, Archives, Code, Others.

## Cómo usar
1. Edita `organizer.py` y ajusta:
   - `TARGET_FOLDER`
   - `DRY_RUN` (empieza en True)
   - `RENAME_FILES` y `RENAME_PREFIX`

2. Ejecuta:
```bash
python organizer.py
