# Native runtime probes

Use when a Hermes component needs a Python probe and the machine has multiple
interpreters, legacy virtual environments or a PM-managed installation.

## Procedure

1. Establish the exact installed checkout, owning profile and selected runtime
   using current native documentation and installed launcher source. Prefer the
   actual published launcher; do not infer a virtual-environment path from an
   old traceback or treat a PATH match as proof of runtime selection. Check that
   the outer interpreter can parse the resolver's source before importing it;
   the shell's default Python can differ from the installation's required version.
2. Read the installed launcher resolver before relying on its signature. Where
   `hermes_cli._launchers.runtime_command` provides `code` and `home`, use it to
   build the subprocess command. It applies the installation's bootstrap and
   committed environment instead of launching a guessed venv directly. Separate
   this dependency selection from the probe's state home: changing HOME or
   HERMES_HOME before bootstrap can make an existing committed environment appear
   absent. Do not repair or provision the live installation to fix that probe error.
   Do not assume `scripts/run-in-hermes-env python -c ...` selects the committed
   application's Python dependencies merely because tool preparation succeeded;
   its `python` may resolve to the managed base interpreter. Importing
   `hermes_bootstrap` alone is not proof of activation either. Use the inspected
   `runtime_command(root, code=...)` resolver for application-module probes rather
   than repeating missing-import attempts or installing packages into another
   interpreter.
3. Put the probe and its scratch home in an approved workspace. Inspect bootstrap
   side effects before choosing an isolation boundary. When dependency selection
   requires the installation home, let the native bootstrap select that existing
   environment, then set the isolated HOME/HERMES_HOME and profile context override
   at the start of the code payload, before importing providers or stateful
   components. Where a fully isolated native environment is already selected,
   isolation can precede bootstrap instead. Scrub inherited credentials, block
   network access for offline probes, and use controlled configuration and a local
   recording sink where external persistence is not under test. Do not copy
   production credentials or initialize a real provider session merely to test
   callback wiring.
4. Exercise the actual consumer initialization function, not a reimplementation
   of its constructor call. Test a configured value and an omitted-value control;
   capture the value on the real manager it constructs. Compare an unpatched
   baseline when claiming the wiring fixed a defect.
5. Record source revision, selected-runtime provenance, inputs, assertions and
   exit status. Supersede attempts that failed before reaching the target; count
   only valid runs at their stated scope.
6. For live activation, obtain the exact required restart/reinitialization
   approval separately and verify the effective process plus actual provider
   interaction. A successful isolated initialization proves wiring only.

## Source-backed invocation recipe

This two-stage shape was exercised for an offline provider-lifecycle probe: native
bootstrap selected the installation's committed dependencies, then the payload
isolated state before component imports. Confirm `runtime_command` and the home
override setter in the installed source, and inspect bootstrap for configuration
or network access before reuse. Supply `repo_root`, `install_home`, `probe_path`
and `probe_home` from discovery; no machine-specific path belongs in the recipe.
The probe script must block network access before importing the tested components.

```python
import os
import subprocess
import sys
from pathlib import Path

root = Path(repo_root).resolve()
script = Path(probe_path).resolve()
home = Path(probe_home).resolve()
home.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(root))
from hermes_cli._launchers import runtime_command

# Retain OS essentials and the installation's HOME for dependency selection only.
# Extend credential filtering for the selected provider; never print these values.
env = {
    key: value for key, value in os.environ.items()
    if not key.startswith(("HONCHO_", "HERMES_"))
    and not key.endswith(("_API_KEY", "_TOKEN", "_SECRET", "_PASSWORD"))
}
env.update(HERMES_HOME=str(install_home), HERMES_DISABLE_LAZY_INSTALLS="1")
code = (
    "import os, runpy, sys; "
    f"os.environ['HERMES_HOME'] = {str(home)!r}; "
    f"os.environ['HOME'] = {str(home)!r}; "
    "from hermes_constants import set_hermes_home_override; "
    f"set_hermes_home_override({str(home)!r}); "
    f"sys.argv = [{str(script)!r}]; "
    f"runpy.run_path({str(script)!r}, run_name='__main__')"
)
subprocess.run(runtime_command(root, code=code), env=env, check=True)
```

Use the two-stage override only inside a fresh diagnostic child, never in the
running gateway. Preserve the managed scratch location through the child
environment. The outer interpreter resolves the source-backed launcher command;
the child runs the actual component probe through native bootstrap. Do not replace
that boundary with `sys.executable probe.py` or manual site-packages injection.
If the installed resolver differs, follow its current documented contract;
this recipe is not authority to invent a missing CLI flag.
