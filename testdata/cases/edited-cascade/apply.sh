#!/usr/bin/env bash
# Someone removes the protected section's settings from hugo.toml by hand.
perl -ni -e 'print unless /target = \{ path = "\{\/staff/' hugo.toml
