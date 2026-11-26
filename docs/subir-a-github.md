# Subir el proyecto a GitHub (una sola vez)

1. Crea una cuenta en github.com si no la tienes, y en la web pulsa **New repository**. Nombre: `atiendeia`. Márcalo como **Private** (docs/referencia contiene el enunciado del profesor; si lo queréis público, borrad antes esa carpeta) y **no** añadas README ni .gitignore (ya los tenemos). Pulsa **Create repository** y copia la URL que te da (acaba en `.git`).
2. Instala Git si no lo tienes: https://git-scm.com/download/win
3. En PowerShell, dentro de la carpeta `proyecto-deep`:
```powershell
git init
git add .
git status          # comprueba que NO aparecen .env, secretos/, logs/, .venv/ ni data/indice/
git commit -m "AtiendeIA: primera versión"
git branch -M main
git remote add origin PEGA_AQUÍ_LA_URL
git push -u origin main
```
4. Invita a tus compañeras (Settings → Collaborators) y al profesor si os lo pide.
5. Pon la URL del repositorio en el README y en la memoria.

Cada vez que cambiéis algo: `git add .` → `git commit -m "qué habéis cambiado"` → `git push`.

**Antes de cada push:** si `git status` muestra `.env`, `secretos/credentials.json` o `token.json`, PARA: revisa el `.gitignore`. Esos archivos dan acceso a vuestra cuenta de Google.
