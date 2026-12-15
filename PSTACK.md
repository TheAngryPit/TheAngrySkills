# Pstack for Codex

Start with Lauren Tan’s [Pstack](https://github.com/cursor/plugins/tree/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack). This Codex edition includes all 60 skills plus the three Team Kit dependencies. Extras adds 37 workflows including Dyl, Thermos and plugin review.

Run `codex plugin marketplace add TheAngryPit/TheAngrySkills`, then `codex plugin add pstack@theangryskills`. Open a new session and choose `pstack:pstack-poteto-help`. Try “Which playbook fits a flaky test? Explain your choice without changing files.”

For the additional workflows run `codex plugin add pstack-extras@theangryskills`. The two packages share the base. Install it first.

The 24 principles keep their full text. The adapter adjusts names and local links. Model choices follow the available Codex router and user settings. The two TOML profiles are reference instructions. Installing the plugin does not change global agent registrations. Statechart expects installed tools. It does not provision Java, TLC or Lean.

## Moving from the old catalog

Install the base before Extras. In a fresh Codex session, look for `pstack:pstack-poteto-mode` and, with Extras installed, `pstack-extras:pstack-dyl-mode`. Update project references to the new names. Keep locally modified skills until you have compared them. Removing a skill from this repository does not uninstall it from a device.

The old 108 Cursor entries are no longer distributed. The adapter still reads reviewed source files from [sources/cursor-plugins](sources/cursor-plugins/) and renders temporary inputs outside the catalog. Only the selected workflows ship. Claude and Grok can keep using their native packages. T3 compatibility files stay out of these plugins.

## Maintenance

Run `python3 scripts/check_pstack.py` to fetch the pinned upstream and use this checkout’s mirror, rebuild in isolation, compare the complete output and report newer heads. The upstream pin lives in scripts/build_pstack.py. Review upstream changes and the [Codex mirror](https://github.com/TheAngryPit/TheAngrySkills) together. Generate a candidate in a fresh directory with `python3 scripts/build_pstack.py PATH_TO_CURSOR_PLUGINS . NEW_DIRECTORY`. Review the diff before replacing either package. Run scripts/validate-marketplace.py and repeat discovery in a clean Codex profile.

## Statechart regression test

Set TLA2TOOLS to a verified TLC 1.7.4 jar and JAVA to the Java executable. Run `python3 scripts/test_statechart.py PATH_TO_CURSOR_PLUGINS` with Node 26. The test checks a malformed view and compares a real counterexample diagram to the upstream MediaPlayer fixture. To run the Lean fixtures, provide LEAN_SYSROOT for Lean 4.34.1 and copy the upstream test directory into a scratch copy of the packaged scripts. Run `node --test --test-name-pattern='live Lean v4.34.1 corpus parity' test/lean-live.test.ts` there.
