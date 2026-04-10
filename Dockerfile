FROM frappe/erpnext:develop

LABEL org.opencontainers.image.title="revampERP workspace" \
      org.opencontainers.image.description="Contributor workspace image for the revampERP project" \
      org.opencontainers.image.source="https://github.com/SeedFlora/revampERP"

USER root

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    git \
    jq \
    less \
    ripgrep \
    vim-tiny \
    && rm -rf /var/lib/apt/lists/*

USER frappe

WORKDIR /workspace/revampERP

CMD ["bash"]
