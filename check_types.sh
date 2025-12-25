# Type checking summary script
mypy --config-file=mypy.ini src/ main.py 2>&1 | grep "error:" | cut -d: -f3 | sort | uniq -c | sort -rn | head -20
