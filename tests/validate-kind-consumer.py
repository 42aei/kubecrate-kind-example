#!/usr/bin/env python3
from pathlib import Path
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


def load(path: Path):
    with path.open(encoding="utf-8") as fh:
        value = yaml.safe_load(fh)
    assert isinstance(value, dict), path
    return value


def main() -> int:
    source = load(SOURCE)
    assert source["kind"] == "GitRepository"
    assert source["metadata"]["name"] == "kubecrate"
    assert source["spec"]["url"] == "https://github.com/42aei/kubecrate.git"
    ref = source["spec"]["ref"]
    assert set(ref) == {"tag"}
    assert ref["tag"].startswith("v") and ref["tag"] not in {"v1", "latest"}

    smoke_source = load(SMOKE_SOURCE)
    assert smoke_source["spec"]["url"] == "https://github.com/42aei/kubecrate-kind-smoke.git"
    assert set(smoke_source["spec"]["ref"]) <= {"branch", "tag", "commit", "semver"}

    vanilla = load(VANILLA)
    assert vanilla["spec"]["sourceRef"] == {"kind": "GitRepository", "name": "kubecrate"}
    assert vanilla["spec"]["path"] == "./compositions/vanilla/entrypoint"
    patches = vanilla["spec"].get("patches", [])
    assert any(
        p.get("target", {}).get("kind") == "Kustomization"
        and not p.get("target", {}).get("name")
        and "/spec/sourceRef/name" in p.get("patch", "")
        and "value: kubecrate" in p.get("patch", "")
        for p in patches
    )
    smoke = load(SMOKE)
    assert smoke["spec"]["sourceRef"] == {"kind": "GitRepository", "name": "kind-smoke"}
    assert smoke["spec"]["path"] == "./entrypoint"
    assert smoke["spec"]["dependsOn"] == [{"name": "kubecrate-vanilla"}]

    platform = load(PLATFORM)
    app = load(APP)
    assert platform["metadata"]["labels"]["kubecrate.io/workload-category"] == "platform-services"
    assert app["metadata"]["labels"]["kubecrate.io/workload-category"] == "application-services"
    assert app["spec"]["dependsOn"] == [{"name": "consumer-platform-namespace"}]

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
