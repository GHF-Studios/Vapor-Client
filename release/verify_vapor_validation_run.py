#!/usr/bin/env python3
"""Verify a completed trusted validation run and locate its signed artifact."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


HEX64 = re.compile(r"[0-9a-f]{64}\Z")
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
MAX_ARTIFACT_BYTES = 16 * 1024**3
REQUIRED_SUCCESSFUL_JOBS = (
    "Verify the exact local draft candidate",
    "Sign immutable candidate bundles for native install gates",
    "Native Linux signed-candidate install lifecycle",
    "Native Windows signed-candidate install lifecycle",
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def artifact_name(candidate_tag: str) -> str:
    prefix = "vapor-candidate-"
    require(candidate_tag.startswith(prefix), "candidate tag is malformed")
    candidate_id = candidate_tag[len(prefix):]
    require(bool(HEX64.fullmatch(candidate_id)), "candidate tag must contain the 64-character candidate digest")
    return f"vapor-validated-candidate-{candidate_id}"


def validate_run(run: dict, expected_run_id: int, workflow_path: str) -> None:
    require(type(expected_run_id) is int and expected_run_id > 0, "validation run ID must be a positive integer")
    require(run.get("id") == expected_run_id, "GitHub returned a different validation run ID")
    require(run.get("event") == "workflow_dispatch", "validation run was not explicitly dispatched")
    require(run.get("head_branch") == "main", "validation run did not use protected main")
    require(run.get("status") == "completed" and run.get("conclusion") == "success",
            "validation run must be completed successfully")
    require(run.get("path") == workflow_path, "validation run came from an unexpected workflow")


def validate_artifacts(artifacts: list[dict], expected_name: str) -> dict:
    matching = [item for item in artifacts if item.get("name") == expected_name]
    require(len(matching) == 1, "validation run must contain exactly one artifact for this candidate")
    artifact = matching[0]
    require(artifact.get("expired") is False, "validated candidate artifact has expired")
    require(type(artifact.get("id")) is int and artifact["id"] > 0,
            "validated candidate artifact has an invalid GitHub artifact ID")
    require(type(artifact.get("size_in_bytes")) is int
            and 0 < artifact["size_in_bytes"] <= MAX_ARTIFACT_BYTES,
            "validated candidate artifact is empty or exceeds the supported size limit")
    return artifact


def validate_jobs(jobs: list[dict]) -> None:
    require(isinstance(jobs, list), "GitHub returned a malformed job inventory")
    for expected_name in REQUIRED_SUCCESSFUL_JOBS:
        matching = [job for job in jobs if isinstance(job, dict) and job.get("name") == expected_name]
        require(len(matching) == 1,
                f"validation run must contain exactly one required job: {expected_name}")
        require(matching[0].get("conclusion") == "success",
                f"required validation job did not succeed: {expected_name}")


def github_get(repository: str, resource: str, token: str) -> dict:
    require(bool(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository)),
            "repository must be owner/name")
    require(resource.startswith("actions/") and ".." not in resource,
            "GitHub API resource is invalid")
    request = Request(
        f"https://api.github.com/repos/{repository}/{resource}",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "Vapor-candidate-publisher",
        },
    )
    try:
        with urlopen(request, timeout=30) as response:
            raw = response.read(MAX_RESPONSE_BYTES + 1)
    except (HTTPError, URLError, TimeoutError) as error:
        raise ValueError(f"GitHub API request failed: {error}") from error
    require(len(raw) <= MAX_RESPONSE_BYTES, "GitHub API response exceeds the size limit")
    try:
        result = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("GitHub API returned malformed JSON") from error
    require(isinstance(result, dict), "GitHub API response must be a JSON object")
    return result


def verify_validation_run(repository: str, run_id: int, candidate_tag: str, token: str,
                          workflow_path: str) -> tuple[str, dict]:
    name = artifact_name(candidate_tag)
    run = github_get(repository, f"actions/runs/{run_id}", token)
    validate_run(run, run_id, workflow_path)
    job_inventory = github_get(repository, f"actions/runs/{run_id}/jobs?per_page=100&filter=latest", token)
    validate_jobs(job_inventory.get("jobs"))
    inventory = github_get(repository, f"actions/runs/{run_id}/artifacts", token)
    artifacts = inventory.get("artifacts")
    require(isinstance(artifacts, list), "GitHub returned no validation artifact inventory")
    return name, validate_artifacts(artifacts, name)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--run-id", type=int, required=True)
    parser.add_argument("--candidate-tag", required=True)
    parser.add_argument("--workflow-path", required=True)
    parser.add_argument("--github-output", type=Path, required=True)
    args = parser.parse_args(argv)
    token = os.environ.get("GH_TOKEN", "")
    if not token:
        print("validation-run verification requires GH_TOKEN", file=sys.stderr)
        return 2
    try:
        name, artifact = verify_validation_run(
            args.repository, args.run_id, args.candidate_tag, token, args.workflow_path
        )
        with args.github_output.open("a", encoding="utf-8") as output:
            output.write(f"artifact_name={name}\n")
            output.write(f"artifact_id={artifact['id']}\n")
        print(f"Verified successful validation run {args.run_id} and artifact {name}.")
    except (OSError, ValueError) as error:
        print(f"validation-run verification error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
