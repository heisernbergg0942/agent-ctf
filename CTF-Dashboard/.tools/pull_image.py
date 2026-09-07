#!/usr/bin/env python3
"""Pull a Docker Hub image via the registry HTTP API (host network) and
emit a `docker load`-compatible tar on stdout. Workaround for a daemon
whose own DNS is broken but whose containers have working network."""
import io
import json
import sys
import tarfile
import urllib.request

REPO = "library/python"
TAG = "3.12-slim"
REG = "https://registry-1.docker.io"


def get(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {})
    return urllib.request.urlopen(req, timeout=60)


def main():
    tok = json.load(get(
        "https://auth.docker.io/token?service=registry.docker.io"
        f"&scope=repository:{REPO}:pull"))["token"]
    auth = {"Authorization": f"Bearer {tok}"}
    accept = "application/vnd.docker.distribution.manifest.v2+json"
    idx = json.load(get(f"{REG}/v2/{REPO}/manifests/{TAG}",
                        {**auth, "Accept": "application/vnd.docker.distribution.manifest.list.v2+json, " + accept}))
    if "manifests" in idx:  # multi-arch index → pick linux/amd64
        dig = next(m["digest"] for m in idx["manifests"]
                   if m["platform"]["architecture"] == "amd64"
                   and m["platform"]["os"] == "linux")
        man = json.load(get(f"{REG}/v2/{REPO}/manifests/{dig}",
                            {**auth, "Accept": accept}))
    else:
        man = idx
    cfg_digest = man["config"]["digest"]
    layers = [l["digest"] for l in man["layers"]]

    blobs = {}
    cfg_name = cfg_digest.replace(":", "_") + ".json"
    blobs[cfg_name] = get(f"{REG}/v2/{REPO}/blobs/{cfg_digest}", auth).read()
    layer_names = []
    for d in layers:
        name = d.replace(":", "_") + "/layer.tar"
        blobs[name] = get(f"{REG}/v2/{REPO}/blobs/{d}", auth).read()
        layer_names.append(name)
        print(f"layer {d[:20]}… {len(blobs[name])//1024//1024} MiB", file=sys.stderr)

    manifest = [{
        "Config": cfg_name,
        "RepoTags": [f"python:{TAG}"],
        "Layers": layer_names,
    }]
    out = tarfile.open(fileobj=sys.stdout.buffer, mode="w|")
    for name, data in blobs.items():
        info = tarfile.TarInfo(name)
        info.size = len(data)
        out.addfile(info, io.BytesIO(data))
    mdata = json.dumps(manifest).encode()
    minfo = tarfile.TarInfo("manifest.json")
    minfo.size = len(mdata)
    out.addfile(minfo, io.BytesIO(mdata))
    out.close()


if __name__ == "__main__":
    main()
