#!/bin/sh
# Build Gopher2600 from source into .tools/gopher2600.
#
# The release download for Apple Silicon is signed ad hoc, and macOS
# Gatekeeper rejects it: started from a script it waits for approval
# and never runs. A copy built here is not quarantined. Needs Go and
# SDL2 (brew install go sdl2).
#
# The tag is pinned so that every picture in gate 6 comes from the same
# emulator. Change it on purpose, and approve the pictures again.
set -e
TAG=v0.57.2
HERE=$(cd "$(dirname "$0")/../.." && pwd)
WORK=$(mktemp -d)
git clone -q --depth 1 --branch "$TAG" https://github.com/JetSetIlly/Gopher2600.git "$WORK/src"
(cd "$WORK/src" && go build -o "$HERE/.tools/gopher2600" .)
rm -rf "$WORK"
echo "built $HERE/.tools/gopher2600 from Gopher2600 $TAG"
