# Aegis Ledger

Edit **ISA.md**. Open **ledger.html** to see who owns the next step, what
was verified and why the plan changed. The page works offline. Deleting a
generated view loses no project state.

Open **aegis-web.html** to search and filter the same checkpoint in Blood
UI Web. A criterion link includes the source digest and warns if stale.
The portable page works even when scripts or WebAssembly are blocked.
Both pages contain private project information. Neither contacts a service.
To rebuild the bundled template from source, see scripts/aegis-web in the
source repository. No compiler is needed to use it.

## Review a revision

In **O que mudou**, choose a saved interactive HTML from the same project
(up to 8 MiB). The reader compares the fields projected by Aegis. It reads
the embedded data without executing the selected file. Check its revision
and digest against your own record. The file carries no signature.

Under **Decisões**, use **Comentar esta decisão** and copy the comment
before closing or reloading. The draft stays in this tab and includes the
decision, revision and ISA digest. Copying neither sends nor approves it.

## Create or continue

Ask your agent to define what done means, show the current project or
recover a stopped operation. Follow the [ISA guide and example](references/isa.md)
when creating or extending ISA.md. The renderer uses Python 3.10+ and its
standard library. It needs no server, account, Pulse or LifeOS installation.

The reader supports LifeOS-style scalar metadata, an L3 goal, checkbox criteria
and features, anti-criteria, nested leaves, Decisions, Verification or Log and
Remaining Work. Existing Aegis labels still work. It reads a subset, not the
full LifeOS validator. Keep complex YAML and table-only criteria in the source
and inspect them there. A checked box and a proof reference are distinct.
The page omits raw interview logs and never overwrites the LifeOS ISA.html.

## Run

From the skill directory, replace PROJECT with the folder containing ISA.md.

```sh
python3 -B scripts/ledger.py PROJECT
python3 -B scripts/ledger.py PROJECT --check
```

The first command creates or refreshes the page. The second exits nonzero
for missing, outdated or modified output. A file without the generator
marker is protected. Keep edits in the ISA because refresh replaces managed
HTML. With `--watch`, save the ISA and reload the page after the next
two-second poll. Stop with Ctrl+C. No process runs after the session ends.

`--json` prints the projection to stdout without writing a file. It includes
project details. Share only authorized fields. The revision link opens the
source details in the page. A verified Git object identifies immutable bytes
for `git show`. The adjacent ISA.md link always opens the current file.

Use `--audit` for conflicting counts, missing verification references and
unresolved operations. Use `--resume SHA256` for a read-only handoff check.
A nonzero exit means inspect the source or operation before continuing.
Neither command certifies the evidence or runs a job.

For an authorized local index, `--summary` emits only the schema, source digest,
counted progress, pending flag and conflict count. It omits paths, target,
titles, task text and evidence. The caller must enforce access. No data leaves
the machine. The full `--json` projection is private.

## Upgrade

Keep any existing handwritten
ledger until its contents have been reconciled with the ISA. Use this version
with the existing `aegis-html-ledger` identifier in every host.
