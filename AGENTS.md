# BTT Pi TFT50 display package

Keep the board-specific driver and profiles in the [target package](target/sbc/radxa_dragon_q6a/README.md).
Check [the Q6A procedure](docs/guides/sbc/radxa_dragon_q6a.md) against the
exact kernel and profile. Distinguish tree equivalence, physical display,
touch and greeter startup after reboot. Record rollback and prior profiles.

## Tracking component work

- Check the current default branch, open and closed issues, PRs and hardware
  evidence before planning work. Reuse an existing outcome. For authorized
  changes, track each independent result in this repository with context,
  acceptance, prerequisites, a verification method and a source link. Link
  the issue from the relevant record. Keep questions and local work read-only.
- Use native sub-issues for independent parts and blocking links for required
  inputs. Check for cycles. Keep implementation and test evidence here.
  Applications that use this package manage their own integration and releases.
- Target `main`. Use `Refs #N` for intermediate PRs. Use `Closes #N` only when
  merging satisfies every criterion. After merge, check the linked issue.
  If physical tests remain, keep it open and record the next procedure.
  Distinguish offline checks from measurements on the named fixture. Link
  the exact revision and results before closing. Keep private configurations,
  raw logs and device identifiers out of public records.
