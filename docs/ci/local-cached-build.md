# Opt-in local Cargo build

Normal release runs continue to use GitHub-hosted runners. To deliberately run a Vapor-managed build on the persistent Linux runner, opt in for one revision:

- Push a tag named `vapor-local-build-<label>` at the commit to build. This tag runs only `Vapor local cached build` on the self-hosted runner; it does not trigger the stable-release workflow.
- Or manually dispatch `Vapor local cached build` from `main` or `dev`. The selected ref is the default source revision; `source_revision` can override it with an exact 40-character commit SHA.

For example, to run a tagged commit:

```sh
git tag vapor-local-build-check-setup <commit-sha>
git push origin refs/tags/vapor-local-build-check-setup
```

The tag must point at a commit that contains this workflow. The runner must be online and registered with the `vapor-build` label. If it is offline, the job waits for that runner; normal release builds remain on hosted runners. The selected revision's build scripts execute on the local runner, so only opt in to revisions you intend to run on this machine.

The workflow keeps Vapor User Data under `$HOME/Vapor/user-data`, including Cargo's target roots, so subsequent opt-in runs on the same runner can reuse Cargo's normal incremental build outputs. It does not configure sccache or a remote artifact cache.
