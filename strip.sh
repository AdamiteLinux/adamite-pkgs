#!/usr/bin/bash
# Used by build.sh in place of rpm's brp-strip, which would leave symbol tables in when no debug
# packages are made. Strips programs and shared libraries fully, as making debug packages did.
set -euo pipefail
find "${RPM_BUILD_ROOT:?}" -type f -exec file {} + |
    sed -nE 's/: +ELF .*(executable|shared object).*, not stripped.*//p' |
    xargs -r -d '\n' strip --strip-unneeded
