# Pink Lily

This repository contains both the original Python VPython scene and a static browser version for GitHub Pages. GitHub Pages cannot run the Python file directly; the website is served from `index.html` and renders the lily in Three.js.

## Publish on GitHub Pages

1. Open the repository's **Settings → Pages**.
2. Set the build and deployment source to **GitHub Actions**.
3. Open **Actions → Deploy GitHub Pages → Run workflow** and run it on `master` for the first deployment.
4. Later pushes to `master` deploy automatically through `.github/workflows/pages.yml`.

The site URL is `https://c22co.github.io/lily/` after the first successful Pages deployment. The page loads Three.js from jsDelivr, so visitors need an internet connection.

## Run the Python Scene

From this directory, install its dependencies and run:

```powershell
pip install -r requirements.txt
python pink_lily_3d.py
```