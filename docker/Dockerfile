# Universal Blender 5.3.0 + Cycles OptiX + FFmpeg + RunPod Serverless Image
# Host for $0 on GitHub Container Registry (ghcr.io/bonau/blender53-cycles:latest)
FROM nvidia/cuda:12.8.1-runtime-ubuntu22.04

LABEL org.opencontainers.image.source="https://github.com/bonau/blender53-cycles" \
      org.opencontainers.image.description="Universal Blender 5.3.0 + Cycles OptiX + FFmpeg image for Vast.ai & RunPod" \
      org.opencontainers.image.licenses="GPL-3.0-or-later"

ENV DEBIAN_FRONTEND=noninteractive \
    BLENDER_VERSION=5.3.0 \
    BLENDER_DIR=/opt/blender53 \
    NVIDIA_VISIBLE_DEVICES=all \
    NVIDIA_DRIVER_CAPABILITIES=compute,utility,graphics

RUN apt-get update -qq && \
    apt-get install -y -qq --no-install-recommends \
        curl xz-utils ca-certificates ffmpeg openssh-server procps python3 python3-pip \
        libgl1 libglvnd0 libglx0 libglu1-mesa libegl1 \
        libxi6 libxrender1 libxxf86vm1 libxfixes3 \
        libxcursor1 libxrandr2 libxinerama1 libfontconfig1 libgomp1 \
        libsm6 libice6 libx11-6 libxkbcommon0 && \
    rm -rf /var/lib/apt/lists/* && \
    mkdir -p /var/run/sshd && \
    ssh-keygen -A && \
    sed -i 's/#PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config

RUN mkdir -p "${BLENDER_DIR}" && \
    curl -fSL -A "Mozilla/5.0" --retry 3 \
      "https://download.blender.org/release/Blender5.3/blender-${BLENDER_VERSION}-linux-x64.tar.xz" \
    | tar -xJ -C "${BLENDER_DIR}" --strip-components=1 && \
    ln -sf "${BLENDER_DIR}/blender" /usr/local/bin/blender && \
    "${BLENDER_DIR}/blender" --version

RUN pip3 install --no-cache-dir runpod==1.7.9

COPY rp_handler.py /opt/blender53/rp_handler.py
COPY entrypoint.sh /opt/blender53/entrypoint.sh
RUN chmod +x /opt/blender53/entrypoint.sh

WORKDIR /workspace
CMD ["/opt/blender53/entrypoint.sh"]
