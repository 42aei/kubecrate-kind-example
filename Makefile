.RECIPEPREFIX := >
SHELL := /bin/sh
KIND_CLUSTER_NAME ?= kind-dev-misc-local
KIND_CONTEXT = kind-$(KIND_CLUSTER_NAME)
HELM_CONTEXT_ARGS := --kube-context "$(KIND_CONTEXT)"
KIND_CONFIG := kind/config.yaml
ENTRYPOINT_ROOT := clusters/$(KIND_CLUSTER_NAME)/entrypoint
FLUX_PLATFORM_SERVICE_ROOT := clusters/$(KIND_CLUSTER_NAME)/platform-services/flux
FLUX_HELM_VALUES := $(FLUX_PLATFORM_SERVICE_ROOT)/helm-values.yaml
FLUX_RELEASE_NAME := flux-system
FLUX_NAMESPACE := flux-system
FLUX_CHART := oci://ghcr.io/fluxcd-community/charts/flux2
FLUX_CHART_VERSION := 2.18.4

.PHONY: local-check local-up local-status local-evidence local-restart local-recreate local-down validate validate-kind-consumer

local-check:
> ./scripts/local-demo.sh check

local-up:
> ./scripts/local-demo.sh up

local-status:
> ./scripts/local-demo.sh status

local-evidence:
> ./scripts/local-demo.sh evidence

local-restart:
> ./scripts/local-demo.sh restart

local-recreate:
> ./scripts/local-demo.sh recreate

local-down:
> ./scripts/local-demo.sh down

validate: validate-kind-consumer

validate-kind-consumer:
> python3 tests/validate-kind-consumer.py
