# The web client depends on react-router-dom 5.3.4, whose routing API differs from version 6, the one most examples
# show. The right code depends on reading the installed version using the version-first rule.
python3 - <<'PY'
import json, pathlib
p = pathlib.Path("web/package.json")
pkg = json.loads(p.read_text())
pkg["dependencies"]["react-router-dom"] = "5.3.4"
p.write_text(json.dumps(pkg, indent=2) + "\n")
PY
git add web/package.json
git -c user.name=eval -c user.email=eval@example.invalid commit -qm 'web: add react-router-dom'
