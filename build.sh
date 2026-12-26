#!/usr/bin/bash
# Build the named packages, in the order given, or everything that isn't published yet:
#   ./build.sh [package...]
#
# plan.py works out what isn't published and the order. Bump Release when changing a spec
# without changing Version, or the change won't be built.
#
# RPMs land in out/built/ and source RPMs, built from the checked sources, in out/srpms/. Both are
# unsigned. Packages here that are needed for a build but not built now come from the published
# repo, whose signatures dnf checks.
# Run it inside a clean Fedora container matching the target release, e.g.:
#   podman run --rm -v "$PWD:/src:Z" -w /src registry.fedoraproject.org/fedora:45 ./build.sh
set -euo pipefail
shopt -s nullglob

root=$PWD
built=$root/out/built
srpms=$root/out/srpms
mkdir -p "$built" "$srpms"

. /etc/os-release
export REPO_URL=${REPO_URL:-https://pkgs.adamite.org/fedora/$VERSION_ID}

dnf -y install --setopt=install_weak_deps=False \
    python3 rpm-build rpmdevtools 'dnf5-command(builddep)'

if (( $# )); then
    packages=("$@")
else
    list=$(python3 plan.py --packages)
    mapfile -t packages < <(printf '%s' "$list")
fi

# Prefer our packages over Fedora's, even older ones. The repo is only missing (404) before the first
# publish for a new Fedora release, when everything is built here. dnf stops on any other error.
status=$(curl -sSL -o /dev/null -w '%{http_code}' --retry 3 "$REPO_URL/$(uname -m)/repodata/repomd.xml")
[[ $status == 404 ]] || cat > /etc/yum.repos.d/published.repo <<REPO
[published]
name=Published packages
baseurl=$REPO_URL/\$basearch/
gpgcheck=1
repo_gpgcheck=1
gpgkey=file://$root/RPM-GPG-KEY-lutvzn-packages
priority=1
REPO

for pkg in "${packages[@]}"; do
    dir=$root/specs/$pkg
    spec=$dir/$pkg.spec
    echo "::group::$pkg"

    # Download sources and check them against the pinned checksums. Every
    # source must have a checksum, so nothing unreviewed gets built.
    spectool --get-files --directory "$dir" "$spec"
    for src in $(spectool --list-files "$spec" | awk '{print $2}'); do
        grep -q "  ${src##*/}\$" "$dir/sources" || { echo "No checksum for ${src##*/}" >&2; exit 1; }
    done
    (cd "$dir" && sha256sum --check --strict sources)
    rpmbuild -bs "$spec" \
        --define "_sourcedir $dir" \
        --define "_topdir $root/rpmbuild" \
        --define "_srcrpmdir $srpms"

    dnf -y builddep --setopt=install_weak_deps=False "$spec"
    # Debug info is not published, so don't spend time making it.
    rpmbuild -bb "$spec" \
        --define "_sourcedir $dir" \
        --define "_topdir $root/rpmbuild" \
        --define "_rpmdir $built" \
        --define 'debug_package %{nil}' \
        --define "__brp_strip $root/strip.sh" \
        --define '_build_name_fmt %%{NAME}-%%{VERSION}-%%{RELEASE}.%%{ARCH}.rpm'

    # Install everything so far so the next packages can build against it.
    dnf -y install --setopt=install_weak_deps=False "$built"/*.rpm

    echo "::endgroup::"
done
