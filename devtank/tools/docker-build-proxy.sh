#!/bin/sh
# Build a Docker image inside the cloud build environment, whose outbound HTTPS goes through
# a local proxy with its own CA. Copies the CA bundle into the build context, injects it after
# every FROM line of a temporary copy of the Dockerfile, and builds with host networking and the
# proxy passed in. On a normal machine (the owner's Mac) use plain `docker build` instead.
# Usage: docker-build-proxy.sh <context dir> <image tag> [Dockerfile name]
# Extra flags: EXTRA_BUILD_ARGS="--build-arg EXTRA_CA_CERTS=.ccr-ca.crt" (Buzz reads this one).
set -e
CTX="$1"; TAG="$2"; DF="${3:-Dockerfile}"
[ -n "$CTX" ] && [ -n "$TAG" ] || { echo "usage: $0 <context> <tag> [Dockerfile]"; exit 2; }
cp /root/.ccr/ca-bundle.crt "$CTX/.ccr-ca.crt"
awk '{print} /^FROM /{print "COPY .ccr-ca.crt /etc/ssl/certs/ccr-ca.crt"; print "RUN mkdir -p /etc/apt/apt.conf.d 2>/dev/null; echo \"Acquire::https::CAInfo \\\"/etc/ssl/certs/ccr-ca.crt\\\";\" > /etc/apt/apt.conf.d/99ccr 2>/dev/null; for f in /etc/apt/sources.list /etc/apt/sources.list.d/*; do [ -f \"$f\" ] && sed -i s#http://#https://#g \"$f\"; done; true"; print "ENV SSL_CERT_FILE=/etc/ssl/certs/ccr-ca.crt NODE_EXTRA_CA_CERTS=/etc/ssl/certs/ccr-ca.crt CURL_CA_BUNDLE=/etc/ssl/certs/ccr-ca.crt CARGO_HTTP_CAINFO=/etc/ssl/certs/ccr-ca.crt GIT_SSL_CAINFO=/etc/ssl/certs/ccr-ca.crt REQUESTS_CA_BUNDLE=/etc/ssl/certs/ccr-ca.crt PIP_CERT=/etc/ssl/certs/ccr-ca.crt"}' "$CTX/$DF" > "$CTX/.Dockerfile.ccr"
P="${HTTPS_PROXY:-$https_proxy}"
docker build $EXTRA_BUILD_ARGS --network host --build-arg HTTPS_PROXY="$P" --build-arg https_proxy="$P" --build-arg NO_PROXY=localhost,127.0.0.1 -f "$CTX/.Dockerfile.ccr" -t "$TAG" "$CTX"
