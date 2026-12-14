# Releasing Mycel API

`MycelDB/mycel-api` owns the language-independent protobuf/gRPC source and its
version tags. The GitHub Release publishes notes and GitHub's source archives
for that tag; this procedure does not publish to the Buf Schema Registry or ship
bindings, binaries, images, or packages. The repository version (`vMAJOR.MINOR.PATCH`)
is separate from the protobuf package version (for example, `mycel.client.v1`).

Shared release policy belongs in `docs/operations/releasing-components.md` in
`MycelDB/mycel`, tracked in [Mycel #442](https://github.com/MycelDB/mycel/issues/442).
Use that tracking link until the runbook is available. Reconcile any proposed
policy changes there before using them for a release. This document does not
approve any release write or deployment.

## Ordinary version update

1. **Agree on scope and pins.** In the release review, record the proposed tag,
   reviewed source SHA, supported baseline tags and their peeled commit SHAs,
   consumer revisions and test scope, and release notes. Update `CHANGELOG.md`
   with the version, changes, and compatibility implications. In a disposable
   checkout with `origin` pointing to `MycelDB/mycel-api`, use `git ls-remote
   origin` to verify `refs/heads/main`, `refs/heads/develop`, and the baseline and
   proposed tag refs (including `^{}` for annotated tags). Check for an
   existing Release with `gh release view "$tag" --repo MycelDB/mycel-api`,
   using an account that can see drafts. An auth or transport error is not proof
   of absence. Compare against the preceding stable tag on the supported line
   and any other supported baselines the change could affect. Stop for an unknown
   baseline, unexpected source drift, or a proposed tag or Release that already
   exists.
2. **Check the exact candidate.** From the API checkout, run `make test` (Buf
   lint and format plus semantic contract checks; requires Buf and Python 3).
   For each approved baseline, set `baseline_tag` and `baseline_sha` to the
   reviewed values, then run:

   ```sh
   git fetch --no-tags origin tag "$baseline_tag"
   test "$(git rev-parse "refs/tags/${baseline_tag}^{commit}")" = "$baseline_sha"
   make breaking BREAKING_AGAINST=".git#tag=$baseline_tag"
   ```

   Stop on any failed check. Buf `FILE` compatibility can flag moving a
   declaration between files even if its wire name is unchanged. Review such
   changes for source and generated-code compatibility; do not change the
   baseline or relax the rules to bypass a failure. Also review changes to
   behavior, which Buf does not test. Record the Buf
   version, exact source and baseline SHAs, and results. Run the affected
   consumer checks below with the candidate API SHA. Changes to schemas,
   generator inputs, consumer pins, or promised runtime behavior require fresh
   checks for the affected surface; confirm new or changed behavior against a
   daemon that implements it. Editorial-only changes still need API checks and
   review, but do not require regeneration or a product rerun. Publication-only
   recovery can reuse existing product evidence only when reviewed inputs and
   outputs are unchanged; verify publication separately.
3. **Promote source to `main`.** The API maintainer approves the exact source
   promotion PR and merge. `.github/workflows/validate-pr-source.yml` accepts
   same-repository `develop` or `hotfix/*` heads for `main`;
   `.github/workflows/ci.yml` (`CI`, job `proto`) checks the PR and pushes to
   `main`. Wait for required checks and verify the final `main` commit and its
   tree. Record that full commit SHA as `source_sha`. If it has a different
   tree than what was reviewed and tested, stop and revalidate the changed
   inputs. A merge commit can have a different SHA with the same tested tree;
   the tag must still point to the exact approved `main` commit.
4. **Publish the tag, then the notes.** Each external write needs separate
   approval from the API release maintainer, bound to the exact target and
   inputs; the authorized operator applies it. Before tagging, reconfirm the
   approved `main` SHA, passing CI for that SHA, and absence of the proposed tag
   and Release. Set `tag` and `notes_file` to the approved values. Create an
   annotated tag (sign it if required) and push only that tag with a lease that
   requires the remote ref to be absent:

   ```sh
   git tag -a "$tag" "$source_sha" -m "mycel-api $tag"
   git push --force-with-lease="refs/tags/$tag:" origin "refs/tags/$tag:refs/tags/$tag"
   ```

   Read back the tag object and peeled commit with `git ls-remote --tags origin
   "refs/tags/$tag" "refs/tags/$tag^{}"`. They must match the local tag object
   (`git rev-parse "refs/tags/$tag"`) and `source_sha`, respectively. Check the
   `ci.yml` tag-push run, for example with `gh run list --repo MycelDB/mycel-api
   --workflow ci.yml --event push --branch "$tag" --commit "$source_sha"`.
   Wait for successful completion at that exact ref and commit. Then, with
   separate approval for the reviewed notes, publish the GitHub Release. Do
   not change GitHub's Latest designation unless explicitly approved:

   ```sh
   gh release create "$tag" --repo MycelDB/mycel-api --verify-tag \
     --title "mycel-api $tag" --notes-file "$notes_file" --latest=false
   ```
5. **Verify publication and stop on mismatches.** Read back the tag again and
   use `gh release view "$tag" --repo MycelDB/mycel-api --json
   tagName,name,body,isDraft,isPrerelease,assets,url` to verify the public stable
   Release, reviewed notes, and no custom assets. Record both tag and commit
   SHAs, CI links, and the Release URL. The Release metadata is not proof of the
   tag's target; use Git's peeled ref. After a timeout or partial success, read
   back the tag, CI, and Release before any further write. If the exact tag
   exists and only the Release is missing, resume from the missing step after
   its prerequisites and fresh approval; do not push the tag again. On a failed
   tag check or any mismatched tag, notes, or release state, stop for maintainer
   review. Never force-move the tag, delete it to reuse the version, or overwrite
   the stable Release. If published source needs correction, plan a new version.

## Consumer verification

Only update consumers that adopt the changed contract. An API tag does not make
an RPC available on a daemon that does not implement it. Daemon and SDK changes
that still support their existing API pins can release independently; an API
release is a prerequisite when their release consumes a new contract revision
that must be available under a release tag. Console consumes the Rust SDK, not
API bindings directly. Work in separate, reviewed consumer changes and keep
existing published versions intact.

| Consumer | Pin and verification in that repository |
| --- | --- |
| `mycel` | Use the exact API commit in `.release/mycel-api-ref` for publication. In a pinned test checkout run `MYCEL_API_ROOT=/path/to/api make generate-proto` and `MYCEL_API_ROOT=/path/to/api make test`, plus relevant server compatibility/integration tests. A CI run that used the `develop` fallback is not proof of the API pin. |
| `mycel-go-sdk` | Record the API tag and peeled SHA used for committed Go bindings. Run `MYCEL_API_ROOT=/path/to/api make test` (`make test` regenerates bindings); review generated diffs and check the exact inputs used by release CI. Update compatibility metadata if the supported line changes. |
| `mycel-rust-sdk` | Pin `third_party/mycel-api` to the approved API commit. Run `MYCEL_API_ROOT=/path/to/api make generate` followed by `make ci`. Review the generated diff, gitlink, and any compatibility metadata changes. |
| `mycel-console` | If adopting a changed Rust SDK contract, synchronize the SDK version/source pin, lockfile as needed, and compatibility manifest. Run `npm run validate:mycel-compatibility` and affected Console tests against that SDK SHA. Do not regenerate protobufs here. |

Use a verified API checkout at the exact candidate (then released) SHA in
place of `/path/to/api`. Never hand-edit generated bindings. Record generation
and test results in the consumer PR; when a change does not need regeneration
or a consumer pin update, document why. Consumer merges, releases, and
rollouts are out of scope for API publication.

## First release or first use of a channel

Before the ordinary sequence, have the maintainers review the source of truth,
version and compatibility policy, branch/tag protection, authorized operators,
GitHub Release settings, and workflow permissions and triggers. Agree on
immutable output identity, consumer pins, and readback checks; rehearse those
checks in a disposable repository first. If there is no previous release, use
an explicitly agreed immutable pre-release baseline or record why no baseline
exists and what initial contract and consumer checks replace the comparison.
A new channel (including registry publishing) needs its own reviewed procedure,
write approvals, and verification; do not infer permission from the GitHub
source-release setup.
