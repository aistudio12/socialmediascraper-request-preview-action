"""Call only the real adapter's three offline tools through the official MCP SDK."""
import asyncio
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from mcp import Client
from mcp.client.stdio import StdioServerParameters

CATALOG_SHA256 = "e58d0cbcded712fe170c92605f6f15e8758f7ba9efbd29e4ce11a0aaeaae0810"
SOURCE_COMMIT = "724ae6103d7f12b5212e3e60ad5399f2b64fd36e"
SECRET_NAMES = {"apikey", "authorization", "accesstoken", "token", "password", "secret", "clientsecret"}


class PreviewError(ValueError):
    pass


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise PreviewError("Duplicate JSON keys are not accepted")
        result[key] = value
    return result


def check_no_credentials(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if re.sub(r"[^a-z0-9]", "", key.lower()) in SECRET_NAMES:
                raise PreviewError("Credential fields are not accepted")
            check_no_credentials(item)
    elif isinstance(value, list):
        for item in value:
            check_no_credentials(item)


def inputs_from_env():
    operation = os.environ.get("SMP_OPERATION_ID", "youtube_profile")
    raw = os.environ.get("SMP_PARAMETERS_JSON", '{"channel_id":"UC_SYNTHETIC_EXAMPLE"}')
    key = os.environ.get("SMP_IDEMPOTENCY_KEY", "github-offline-preview-001")
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,99}", operation):
        raise PreviewError("Invalid operation identifier format")
    if len(raw.encode()) > 16384:
        raise PreviewError("Parameters JSON exceeds 16 KiB")
    try:
        parameters = json.loads(raw, object_pairs_hook=unique_object,
                                parse_constant=lambda value: (_ for _ in ()).throw(PreviewError("Nonfinite JSON number")))
    except (json.JSONDecodeError, UnicodeError):
        raise PreviewError("Invalid parameters JSON") from None
    if not isinstance(parameters, dict):
        raise PreviewError("Parameters JSON must be an object")
    check_no_credentials(parameters)
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{8,128}", key):
        raise PreviewError("Invalid idempotency key format")
    return operation, parameters, key


async def preview(operation, parameters, key):
    connection = StdioServerParameters(command=sys.executable,
        args=["-I", str(Path(__file__).with_name("stdio_guard.py"))],
        env={"SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS": "false",
             "SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD": "0", "OTEL_SDK_DISABLED": "true"})
    calls = []
    async with asyncio.timeout(30):
        async with Client(connection) as client:
            inventory = await client.list_tools()
            names = {tool.name for tool in inventory.tools}
            expected = {"list_operations", "describe_operation", "preview_request"}
            if not expected <= names:
                raise PreviewError("Pinned server tools are missing")
            results = {}
            for name, arguments in [
                ("list_operations", {"search": "", "offset": 0, "limit": 1}),
                ("describe_operation", {"operation_id": operation}),
                ("preview_request", {"operation_id": operation, "parameters": parameters, "idempotency_key": key}),
            ]:
                calls.append(name)
                result = await client.call_tool(name, arguments)
                if result.is_error:
                    raise PreviewError("Pinned server rejected " + name)
                results[name] = result.structured_content
    if results["list_operations"]["total"] != 197:
        raise PreviewError("Unexpected pinned catalog size")
    plan = results["preview_request"]
    if not plan["url"].startswith("https://socialmediascraper.org/v1/"):
        raise PreviewError("Unexpected preview origin")
    return {"source_commit": SOURCE_COMMIT, "catalog_sha256": CATALOG_SHA256,
            "catalog_operation_count": 197, "called_tools": calls,
            "execution_enabled": False, "process_budget_usd": "0", "data_requests_sent": 0,
            "description": results["describe_operation"], "plan": plan,
            "warning": "Pinned snapshot only; not a current price quote, data response, or full live-contract compatibility test."}


def write_report(report):
    directory = os.environ.get("RUNNER_TEMP", tempfile.gettempdir())
    fd, name = tempfile.mkstemp(prefix="socialmediascraper-preview-", suffix=".json", dir=directory)
    with os.fdopen(fd, "w") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    if "\n" in name or "\r" in name:
        raise PreviewError("Invalid runner temporary directory")
    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a") as stream:
            stream.write("report-path=" + name + "\n")
            stream.write("estimated-usd=" + report["plan"]["estimated_usd"] + "\n")
            stream.write("catalog-sha256=" + CATALOG_SHA256 + "\n")
    print("Preview complete: 197-operation pinned catalog; 3 offline tools; 0 data requests.")
    print("Report saved to runner temporary storage. Input values are not printed or automatically uploaded.")
    return name


def main():
    try:
        arguments = inputs_from_env()
        result = asyncio.run(preview(*arguments))
        write_report(result)
        return 0
    except PreviewError as error:
        print("Preview failed: " + str(error), file=sys.stderr)
        return 2
    except Exception:
        print("Preview failed: SDK, timeout, or pinned runtime error. No input values are logged.", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
