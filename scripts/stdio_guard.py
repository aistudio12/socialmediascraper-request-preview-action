"""Run the unchanged, hash-pinned adapter with networking and execution disabled."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import socket
import sys
from importlib.resources import files


def deny_network(event, args):
    if event in {"socket.connect", "socket.sendto", "socket.getaddrinfo"}:
        raise PermissionError("Outbound networking is disabled in this preview action")


def main():
    os.environ.clear()
    os.environ.update({"SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS": "false",
                       "SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD": "0",
                       "OTEL_SDK_DISABLED": "true", "PYTHONNOUSERSITE": "1"})
    sys.addaudithook(deny_network)
    if sys.argv[1:] == ["--probe-network-block"]:
        try:
            socket.socket().connect(("127.0.0.1", 9))
        except PermissionError:
            print("Outbound socket blocked before connect")
            return
        raise RuntimeError("Network guard did not reject the probe")
    if sys.argv[1:]:
        raise RuntimeError("Unexpected launcher arguments")
    provenance = json.loads((Path(__file__).parent.parent / "source-provenance.json").read_text())
    package = files("socialmediascraper_mcp")
    for record in provenance["files"]:
        if record["file"].startswith("src/socialmediascraper_mcp/"):
            name = record["file"].rsplit("/", 1)[1]
            if hashlib.sha256(package.joinpath(name).read_bytes()).hexdigest() != record["sha256"]:
                raise RuntimeError("Installed adapter does not match the immutable source")
    runpy.run_module("socialmediascraper_mcp.server", run_name="__main__")


if __name__ == "__main__":
    main()
