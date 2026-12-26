"""Work out which packages in specs/ need building, and in which independent groups.

Prints groups= and reuse= lines for GitHub Actions. A package is reused when every RPM its spec
makes is already in the published repo, whose signed index is read once. Needs rpm-build and dnf.
"""

import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from graphlib import TopologicalSorter
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent


def run(*command):
    return subprocess.run(command, check=True, stdout=subprocess.PIPE, text=True).stdout.split("\n")[:-1]


def fetch(url):
    """The text at url, or None if the server says it doesn't exist. Any other error stops the plan."""
    try:
        with urlopen(Request(url, headers={"User-Agent": "adamite-pkgs-plan"}), timeout=30) as response:
            return response.read().decode()
    except HTTPError as error:
        if error.code == 404:
            return None
        raise


def read_spec(path):
    """The RPM files a spec makes, as paths in the repo, and the names of what it needs."""
    nvr = "%{name}-%{version}-%{release}"
    files = [f"{platform.machine()}/{name}" for name in run("rpmspec", "-q", "--builtrpms", "--qf", nvr + ".%{arch}.rpm\n", path)]
    files += [f"source/{name}" for name in run("rpmspec", "-q", "--srpm", "--qf", nvr + ".src.rpm\n", path)]
    needs = run("rpmspec", "-q", "--buildrequires", path) + run("rpmspec", "-q", "--builtrpms", "--requires", path)
    return files, {re.sub(r"^pkgconfig\((.+)\)$", r"\1", need.split(" ")[0]) for need in needs}


def digest(path):
    """Identifies what a package is built from: `sources` pins every other file."""
    return hashlib.sha256(path.read_bytes() + path.with_name("sources").read_bytes()).hexdigest()


def dependencies(needs):
    """For each package, the other packages here that it needs. hyprwire-scanner is part of hyprwire."""
    def owner(need):
        return max((name for name in needs if need == name or need.startswith(name + "-")), key=len, default=None)

    return {name: {owner(need) for need in wanted} - {None, name} for name, wanted in needs.items()}


def build_groups(depends, build):
    """Split the packages to build into groups that don't need each other, each in build order."""
    order = [name for name in TopologicalSorter({n: sorted(depends[n]) for n in sorted(depends)}).static_order()]
    # Everything a package needs, also through packages that aren't being built.
    reach = {}
    for name in order:
        reach[name] = depends[name].union(*(reach[need] for need in depends[name]))
    groups = []
    for name in (n for n in order if n in build):
        linked = [group for group in groups if reach[name] & set(group)]
        groups = [group for group in groups if group not in linked] + [sum(linked, []) + [name]]
    return groups


def published_files(url, key):
    """The RPM files in the published repo, from its signed index. Empty for a new Fedora release."""
    files = set()
    for folder in (platform.machine(), "source"):
        if fetch(f"{url}/{folder}/repodata/repomd.xml") is None:
            continue
        files.update(f"{folder}/{name}" for name in run(
            "dnf", "-q", "-y", f"--repofrompath=plan,{url}/{folder}/", "--repo=plan",
            "--setopt=plan.repo_gpgcheck=1", f"--setopt=plan.gpgkey=file://{key}",
            "repoquery", "--qf", "%{name}-%{version}-%{release}.%{arch}.rpm\n"))
    return files


def unbumped(digests, published, reused):
    """Reused packages whose spec changed since it was published, so the change would be ignored."""
    old = dict(reversed(line.split("  ")) for line in published.splitlines())
    return [name for name in sorted(reused) if name in old and old[name] != digests[name]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--packages", action="store_true", help="only print the packages to build, in order")
    choice.add_argument("--digests", action="store_true", help="only print what each package is built from")
    args = parser.parse_args()

    paths = {path.stem: path for path in sorted((ROOT / "specs").glob("*/*.spec"))}
    digests = {name: digest(path) for name, path in paths.items()}
    if args.digests:
        for name, value in digests.items():
            print(f"{value}  {name}")
        return

    url = os.environ["REPO_URL"]
    with ThreadPoolExecutor() as pool:
        specs = dict(zip(paths, pool.map(read_spec, paths.values())))
    published = published_files(url, ROOT / "RPM-GPG-KEY-lutvzn-packages")
    reused = {name for name, (files, _) in specs.items() if published.issuperset(files)}

    if changed := unbumped(digests, fetch(f"{url}/specs.sha256") or "", reused):
        sys.exit(f"Changed without a new Version or Release, so nothing would be built: {', '.join(changed)}")

    groups = build_groups(dependencies({name: needs for name, (_, needs) in specs.items()}), specs.keys() - reused)
    if args.packages:
        print(*sum(groups, []), sep="\n")
        return
    # A group is named after its last package, which needs the most of the others.
    print("groups=" + json.dumps([{"name": group[-1], "packages": " ".join(group)} for group in groups]))
    print("reuse=" + json.dumps([file for name in sorted(reused) for file in specs[name][0]]))


if __name__ == "__main__":
    main()
