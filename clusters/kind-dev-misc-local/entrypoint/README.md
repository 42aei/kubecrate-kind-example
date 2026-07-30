# kind-dev-misc-local entrypoint

This directory is the first GitOps reconciliation root for the kind-first local path.

- It is cluster-owned validation material for `kind-dev-misc-local`.
- `kubecrate-source.yaml` pins the upstream Kubecrate distribution by exact tag.
- `kubecrate-vanilla-kustomization.yaml` reconciles Kubecrate's Vanilla composition from that upstream source.
- Consumer-owned platform services and application services are reconciled from this repository.
- Bootstrap installation applies this same path before Flux hands off to GitOps-managed operation.
