#!/bin/bash
# Replaced by ./publish, which handles the journal and the portfolio together.
exec "$(dirname "$(readlink -f "$0")")/publish"
