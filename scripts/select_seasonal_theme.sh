#!/bin/bash
#
# Select the seasonal theme of the website, based on today's date.
#
# Copies the stylesheet of the theme of the current season
# from the 'themes' folder to 'docs/stylesheets/seasonal_theme.css'.
# Run this before 'zensical build'.
#
# Usage:
#
#   ./scripts/select_seasonal_theme.sh
#
# To test a specific date, use the DATE environment variable:
#
#   DATE=2026-12-24 ./scripts/select_seasonal_theme.sh
#
# To force a specific theme, use the THEME environment variable:
#
#   THEME=summer ./scripts/select_seasonal_theme.sh
#
# Seasons:
#
# - May, June, July and August: summer theme
# - December: Christmas theme
# - Rest of the year: no theme

set -e

date="${DATE:-$(date +%Y-%m-%d)}"
month=$(date -d "${date}" +%-m)

theme_name="none"
if [[ "${month}" -ge 5 && "${month}" -le 8 ]]; then
  theme_name="summer"
fi
if [[ "${month}" -eq 12 ]]; then
  theme_name="christmas"
fi
if [[ -n "${THEME}" ]]; then
  theme_name="${THEME}"
fi

echo "Date: ${date}, seasonal theme: ${theme_name}"
cp "themes/${theme_name}.css" docs/stylesheets/seasonal_theme.css
