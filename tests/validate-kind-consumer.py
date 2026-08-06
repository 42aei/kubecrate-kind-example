#!/usr/bin/env python3
from pathlib import Path
import re
import subprocess
import sys
import yaml

ROOT = Path(__file__).resolve().parent.parent
ENTRYPOINT = ROOT / "clusters/kind-dev-misc-local/entrypoint"
SOURCE = ENTRYPOINT / "kubecrate-source.yaml"
VANILLA = ENTRYPOINT / "kubecrate-vanilla-kustomization.yaml"
PLATFORM = ENTRYPOINT / "consumer-platform-kustomization.yaml"
APP = ENTRYPOINT / "consumer-application-kustomization.yaml"
SMOKE_SOURCE = ENTRYPOINT / "kind-smoke-source.yaml"
SMOKE = ENTRYPOINT / "kind-smoke-kustomization.yaml"
SYNC_HELM_RELEASE = ROOT / "platform-services/flux/base/helm-release-sync.yaml"
KUBECRATE_SOURCE_NAME = "flux-system-sync"
CONSUMER_SOURCE_NAME = "kind-example-sync"
TAG = re.compile(r"^v(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:[-+][0-9A-Za-z.-]+)?$")


def load(path: Path):
    with path.open(encoding="utf-8") as fh:
        value = yaml.safe_load(fh)
    assert isinstance(value, dict), path
    return value


def main() -> int:
    source = load(SOURCE)
    assert source["kind"] == "GitRepository"
    assert source["metadata"]["name"] == KUBECRATE_SOURCE_NAME
    assert source["spec"]["url"] == "https://github.com/42aei/kubecrate.git"
    ref = source["spec"]["ref"]
    assert set(ref) == {"tag"}
    assert TAG.fullmatch(ref["tag"])

    smoke_source = load(SMOKE_SOURCE)
    assert smoke_source["spec"]["url"] == "https://github.com/42aei/kubecrate-kind-smoke.git"
    assert set(smoke_source["spec"]["ref"]) <= {"branch", "tag", "commit", "semver"}

    vanilla = load(VANILLA)
    assert vanilla["spec"]["sourceRef"] == {"kind": "GitRepository", "name": KUBECRATE_SOURCE_NAME}
    assert vanilla["spec"]["path"] == "./compositions/vanilla/entrypoint"
    assert "patches" not in vanilla["spec"]
    smoke = load(SMOKE)
    assert smoke["spec"]["sourceRef"] == {"kind": "GitRepository", "name": "kind-smoke"}
    assert smoke["spec"]["path"] == "./entrypoint"
    assert smoke["spec"]["dependsOn"] == [{"name": "kubecrate-vanilla"}]

    platform = load(PLATFORM)
    app = load(APP)
    assert platform["metadata"]["labels"]["kubecrate.io/workload-category"] == "platform-services"
    assert app["metadata"]["labels"]["kubecrate.io/workload-category"] == "application-services"
    assert platform["spec"]["sourceRef"] == {"kind": "GitRepository", "name": CONSUMER_SOURCE_NAME}
    assert app["spec"]["sourceRef"] == {"kind": "GitRepository", "name": CONSUMER_SOURCE_NAME}
    assert app["spec"]["dependsOn"] == [{"name": "consumer-platform-namespace"}]

    sync = load(SYNC_HELM_RELEASE)
    assert sync["metadata"]["name"] == CONSUMER_SOURCE_NAME
    assert sync["spec"]["releaseName"] == CONSUMER_SOURCE_NAME

    for root in [
        ENTRYPOINT,
        ROOT / "clusters/kind-dev-misc-local/platform-services/flux",
        ROOT / "clusters/kind-dev-misc-local/platform-services/consumer-namespace",
        ROOT / "clusters/kind-dev-misc-local/application-services/consumer-hello",
    ]:
        result = subprocess.run(["kustomize", "build", str(root)], cwd=ROOT, text=True, capture_output=True)
        assert result.returncode == 0, f"kustomize build {root.relative_to(ROOT)} failed: {result.stderr}"
    print("kind consumer example validation passed")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
