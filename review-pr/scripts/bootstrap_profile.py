#!/usr/bin/env python3
"""Draft a repo-specific review profile using read-only repository metadata."""
import argparse
import glob
import json
import os
import sys

# -I omits the script directory from sys.path; load the sibling helper explicitly.
if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common


FILES = ("AGENTS.md", "CLAUDE.md", "README.md", "CONTRIBUTING.md")
CONFIGS = (
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "bun.lock",
    "Cargo.lock", "go.sum", "poetry.lock", "uv.lock", "Pipfile.lock",
    "pyproject.toml", "Makefile", "justfile", "Dockerfile",
)


def bootstrap(repo_dir=None, repo=None):
    root = common.detect_git_root(repo_dir or os.getcwd())
    slug = common.repo_slug(repo) if repo else ""
    if not slug:
        result = common.run(["git", "-C", root, "remote", "get-url", "origin"], check=False)
        remote = common.parse_github_remote(result.stdout) if result.returncode == 0 else ""
        slug = common.repo_slug(remote) if remote else ""
    if not slug:
        raise ValueError("cannot detect GitHub repo slug; provide --repo OWNER/REPO")

    found, commands, workflows = [], [], []
    for name in FILES:
        if os.path.isfile(os.path.join(root, name)):
            found.append(name)
    package = os.path.join(root, "package.json")
    if os.path.isfile(package):
        found.append("package.json")
        try:
            with open(package, encoding="utf-8") as stream:
                scripts = json.load(stream).get("scripts", {})
            commands.extend("npm run " + key for key in sorted(scripts) if isinstance(scripts, dict))
        except (ValueError, OSError, AttributeError):
            pass
    found.extend(name for name in CONFIGS if os.path.isfile(os.path.join(root, name)))
    for path in sorted(glob.glob(os.path.join(root, ".github", "workflows", "*.yml")) +
                       glob.glob(os.path.join(root, ".github", "workflows", "*.yaml"))):
        workflows.append(os.path.basename(path))
    if workflows:
        found.append(".github/workflows/")

    lines = ["# Repo Review Profile Draft", "", "Detected from read-only repository files; review and edit before keeping.",
             "", "## Detected Commands", ""]
    lines.extend("- `" + command + "`" for command in commands) if commands else lines.append("- Not detected.")
    lines += ["", "## Detected Workflows", ""]
    lines.extend("- `.github/workflows/" + name + "`" for name in workflows) if workflows else lines.append("- Not detected.")
    lines += ["", "## Detected Conventions", "", "- Repository guidance files: " + (", ".join(found) if found else "Not detected."),
              "", "## Not Detected", "", "- Additional review rules, learned checks, and exclusions: not detected; add only after confirmation.", ""]
    return slug, "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-dir", help="checkout directory (default: current git root)")
    parser.add_argument("--repo", help="repository as OWNER/REPO when no GitHub origin is available")
    parser.add_argument("--write", action="store_true", help="write only if the profile does not already exist")
    args = parser.parse_args()
    try:
        slug, draft = bootstrap(args.repo_dir, args.repo)
        if args.write:
            path = os.path.join(common.state_dir(create=True), "repos", slug + ".md")
            if os.path.exists(path):
                print("Profile already exists; refusing to overwrite: " + path, file=sys.stderr)
                return 1
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "x", encoding="utf-8") as stream:
                stream.write(draft)
            print("Wrote draft profile: " + path)
        else:
            print(draft, end="")
            print("\nDraft only; edit and explicitly keep it with --write.", file=sys.stderr)
        return 0
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
