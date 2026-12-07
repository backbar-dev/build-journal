#!/usr/bin/env bash
# A layout loads a script from another site.
mkdir -p layouts/_partials/custom
printf '<script src="https://cdn.example.com/widget.js"></script>\n' > layouts/_partials/custom/head-end.html
