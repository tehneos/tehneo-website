"""Slaže mapu dist/ za Cloudflare Pages: sve što bi Vercel objavio (.vercelignore), plus _redirects i _headers."""
import fnmatch, os, shutil, sys

root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
out = os.path.join(root, "dist")
ignore = [l.strip() for l in open(os.path.join(root, ".vercelignore"), encoding="utf-8") if l.strip() and not l.startswith("#") and l.strip() not in ("_redirects", "_headers")]
ignore += [".git", ".github", "dist", "node_modules", "vercel.json", ".vercelignore", ".gitignore", "README.md", "*.py", "wrangler.jsonc"]

def skip(rel):
    parts = rel.split("/")
    return any(fnmatch.fnmatch(rel, p) or fnmatch.fnmatch(parts[0], p) or fnmatch.fnmatch(parts[-1], p) for p in ignore)

shutil.rmtree(out, ignore_errors=True)
n = 0
for d, dirs, files in os.walk(root):
    reld = os.path.relpath(d, root).replace(os.sep, "/")
    if reld != "." and skip(reld):
        dirs[:] = []
        continue
    for f in files:
        rel = f if reld == "." else f"{reld}/{f}"
        if skip(rel):
            continue
        os.makedirs(os.path.join(out, reld), exist_ok=True)
        shutil.copy2(os.path.join(d, f), os.path.join(out, rel))
        n += 1
print(f"dist/: {n} datoteka")
