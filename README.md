# Universal Blender 5.3 + Cycles OptiX Image (`$0` GHCR Hosting)

Pre-baking **Blender 5.3.0 + FFmpeg + GL/X11 headless libs + RunPod handler** eliminates the `apt-get` + `388 MB` Blender download (~100–180s per instance) on both **Vast.ai** and **RunPod**!

## Why GitHub Container Registry (`ghcr.io` Public)?
- **$0 storage & $0 egress bandwidth** for public container images (no credit card or monthly fee).
- **No strict 100–200 pulls/6h rate limits** like Docker Hub free tier.
- Since this image only holds open-source Blender 5.3 + FFmpeg + runtime glue (zero project secrets), marking the GHCR package **Public** is completely safe.

## Quick Build & Publish (Free via GitHub Actions)
1. Copy `docker/` (including `Dockerfile` and `skills/blender-runpod-render/scripts/rp_handler.py` as `docker/rp_handler.py`) into a GitHub repo, and place `docker/github-workflow-build-ghcr.yml` at `.github/workflows/build-blender-image.yml`.
2. Push to `main` (or trigger manually via **Actions -> Run workflow**).
3. Under your GitHub profile -> **Packages -> blender53-cycles -> Package settings**, set visibility to **Public**.
4. Set `"custom_docker_image": "ghcr.io/<your-github-username>/blender53-cycles:latest"` inside `C:\Users\polar\.gemini\config\plugins\blender-cycles-studio\config.json` (or pass `--image ...`).

## Or Build Locally with Docker
```bash
cp ../skills/blender-runpod-render/scripts/rp_handler.py ./rp_handler.py
docker build -t ghcr.io/<your-github-username>/blender53-cycles:latest .
echo $GITHUB_PAT | docker login ghcr.io -u <your-github-username> --password-stdin
docker push ghcr.io/<your-github-username>/blender53-cycles:latest
```
