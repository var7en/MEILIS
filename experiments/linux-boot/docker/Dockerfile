FROM debian:13-slim@sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        bash \
        bc \
        binutils \
        build-essential \
        bzip2 \
        ca-certificates \
        cpio \
        diffutils \
        file \
        findutils \
        flex \
        git \
        gnupg \
        gzip \
        libelf-dev \
        libncurses-dev \
        libssl-dev \
        make \
        patch \
        perl \
        python3 \
        rsync \
        tar \
        unzip \
        wget \
        which \
        xz-utils \
        zstd \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /work
