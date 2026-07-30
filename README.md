# Kubecrate kind consumer example

This repository is the public kind-first local path consumer for Kubecrate. It is a Flux root that consumes `42aei/kubecrate` as an upstream distribution instead of keeping the kind cluster root inside the upstream repository.

## Model

- Kubecrate supplies the upstream `compositions/vanilla/entrypoint` composition of platform services and application services.
- This repository owns the concrete kind cluster root under `clusters/kind-dev-misc-local/`.
- The example pins Kubecrate with an exact SemVer-style tag in `clusters/kind-dev-misc-local/entrypoint/kubecrate-source.yaml`.
- The example extends the base with a consumer-owned platform-services unit at `clusters/kind-dev-misc-local/platform-services/consumer-namespace/`.
- The example extends the base with a consumer-owned application-services unit at `clusters/kind-dev-misc-local/application-services/consumer-hello/`.
- The example patches the upstream Vanilla child Kustomizations to read from `GitRepository/kubecrate`, while consumer-owned resources continue to read from this repository's `flux-system-sync` source.

## Validate

```sh
make validate
```

## Run the retained kind demo

Prerequisites: Linux or macOS, Docker, `git`, `kind`, `kubectl`, `kustomize`, `helm`, `flux`, `curl`, `python3`, `base64`, `timeout`, and `make`. Ports `10080` and `10443` must be free.

From a clean branch whose `HEAD` is available from its remote:

```sh
make local-check
make local-up
```

See `docs/retained-local-demo.md` for inspect, recovery, and teardown commands.
