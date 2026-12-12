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
- When working with Scann3r, verify the original issue and PR separately in
  [Project 3](https://github.com/users/pOmelchenko/projects/3). Check by full
  URL before adding missing items. Verify Status, Priority and one Subproject
  by outcome (usually Hardware). Preserve manual choices. If access is limited,
  report missing fields. A repository link alone does not add cards.
- Use native sub-issues for independent parts and blocking links for required
  inputs. Check for cycles. Reference consumer work by full URL. Leave product
  integration, pinned revisions and scanner acceptance with the consumer.
  This package must work without a consumer checkout.
- Target `main`. Use `Refs #N` for intermediate PRs. Use `Closes #N` only when
  merge satisfies all criteria. Keep pending physical checks open in
  Verification. Separate offline tests from measurements on the named fixture.
  Link the exact revision and results before closing and check Done afterward.
  Do not publish private configurations, raw logs or device identifiers.
