# Fractal Bitcoin Node (MIT, Fork von Bitcoin Core 29), aus dem Quellcode gebaut, weil es nur x86_64-Binaries gibt.
# Quelle und fester Commit stehen in fb-node/versions.env (Pflicht-Build-Argumente FB_REPO und FB_COMMIT). Falscher Commit = Abbruch.
# Der Bau dauert lange (Stunden unter Emulation). Deshalb baut GitHub Actions jede Architektur auf einem NATIVEN Runner.
# Auf dem Raspberry Pi 5 NOCH NICHT geprueft.

FROM debian:bookworm-slim AS build
ARG FB_REPO
ARG FB_COMMIT
RUN set -eux; \
    test -n "${FB_REPO}" && test -n "${FB_COMMIT}"; \
    apt-get update; \
    apt-get install -y --no-install-recommends ca-certificates git build-essential cmake pkgconf python3 libevent-dev libboost-dev; \
    rm -rf /var/lib/apt/lists/*
RUN set -eux; \
    mkdir /src; cd /src; git init -q; git remote add origin "${FB_REPO}"; \
    git fetch -q --depth 1 origin "${FB_COMMIT}"; git checkout -q FETCH_HEAD; \
    test "$(git rev-parse HEAD)" = "${FB_COMMIT}"
# Ohne Wallet, GUI, Tests, IPC und ZMQ: nur die Daemon- und CLI-Programme. -g0 spart Speicher und Platz.
RUN set -eux; cd /src; \
    cmake -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE="-O2 -g0" \
      -DENABLE_WALLET=OFF -DBUILD_GUI=OFF -DBUILD_TESTS=OFF -DBUILD_TX=OFF -DBUILD_UTIL=OFF -DBUILD_BITCOIN_BIN=OFF \
      -DENABLE_IPC=OFF -DWITH_ZMQ=OFF -DINSTALL_MAN=OFF -DBUILD_BENCH=OFF; \
    cmake --build build -j"$(nproc)" --target bitcoind bitcoin-cli; \
    for b in bitcoind bitcoin-cli; do \
      p="$(find build -type f -name "$b" | head -n 1)"; test -n "$p"; strip "$p"; install -m 0755 "$p" "/usr/local/bin/$b"; \
    done; \
    /usr/local/bin/bitcoind --version | head -n 3

FROM debian:bookworm-slim
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends ca-certificates tini openssl libatomic1 \
      libevent-2.1-7 libevent-core-2.1-7 libevent-extra-2.1-7 libevent-pthreads-2.1-7; \
    rm -rf /var/lib/apt/lists/*
COPY --from=build /usr/local/bin/bitcoind /usr/local/bin/bitcoin-cli /usr/local/bin/
RUN (ldd /usr/local/bin/bitcoind | grep -i "not found" && exit 1 || true)

# Gleiche UID/GID in allen Containern, damit /secrets (0600) gemeinsam lesbar ist.
RUN groupadd -g 1500 fb && useradd -u 1500 -g 1500 -m fb \
    && mkdir -p /data /secrets && chown 1500:1500 /data /secrets

COPY --chmod=0755 entrypoint.sh /usr/local/bin/entrypoint.sh
COPY --chmod=0755 healthcheck.sh /usr/local/bin/healthcheck.sh

USER fb
VOLUME ["/data", "/secrets"]
# P2P 8333 (Mainnet). RPC 8332 wird NIE veroeffentlicht.
EXPOSE 8333
HEALTHCHECK --interval=60s --timeout=20s --start-period=600s --retries=5 CMD ["/usr/local/bin/healthcheck.sh"]
ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/entrypoint.sh"]
