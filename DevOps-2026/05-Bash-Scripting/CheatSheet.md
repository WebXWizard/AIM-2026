# 📋 Bash Scripting Revision Notes & Cheat Sheet

A concise quick-reference resource containing syntax guides, environment controls, conditionals, and loops.

---

## 1. Quick Revision Notes

* **Shebang**: Starts with `#!/bin/bash` to define the runtime parser.
* **Exit Codes**: `0` indicates successful execution; any non-zero code (`1-255`) indicates a failure.
* **Streams**: Stdin (0), Stdout (1), Stderr (2). `2>&1` redirects stderr to stdout.
* **Strict Mode**: Use `set -euo pipefail` to ensure scripts crash immediately on errors or unbound variables.
* **Quotes**: Double quotes (`"`) evaluate variables; single quotes (`'`) treat strings literally.

---

## 2. Syntax Reference Cheatsheet

### Conditionals (If/Else)
```bash
if [ "$VAR" == "production" ]; then
    echo "Running in production environment"
elif [ -z "$VAR" ]; then
    echo "Variable is empty"
else
    echo "Running in development environment"
fi
```

### Logical Tests
* `[ -f "$FILE" ]` - True if file exists and is a regular file.
* `[ -d "$DIR" ]` - True if directory exists.
* `[ -z "$STR" ]` - True if string length is zero.
* `[ "$INT1" -eq "$INT2" ]` - True if integers are equal (`-ne`, `-gt`, `-lt`, `-ge`, `-le`).

### Loops
```bash
# For Loop
for ITEM in $@; do
    echo "Argument: $ITEM"
done

# While Loop
while read -r LINE; do
    echo "Processing line: $LINE"
done < input.txt
```

### Essential Utilities
* `sed -i 's/foo/bar/g' file` - Global search and replace inline.
* `awk -F':' '{print $1}' /etc/passwd` - Print first field using colon separator.
* `cut -d',' -f2 file.csv` - Extract second column from comma-separated list.
* `xargs -I {} rm {}` - Process stdin list and execute arguments.

---

## 3. Summary

Bash scripting enables DevOps engineers to automate administrative tasks, parse logs, bootstrap servers, and tie together separate tools in CI/CD pipelines, making it a critical automation skill.
