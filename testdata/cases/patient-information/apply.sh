#!/usr/bin/env bash
# The author says a page could identify a patient.
perl -pi -e 's/^patient_information: false$/patient_information: true/' site.yaml
