<!--
SPDX-FileCopyrightText: 2026 GARDENA GmbH

SPDX-License-Identifier: LGPL-3.0-or-later
-->

# Contributing

## Commits

Try to keep commits reviewable, i.e. they should only contain one logical change and generally not be too big.

As we use rebase to integrate pull requests, clean commits matter. Use commands like `git commit --amend`,
`git commit --fixup ...` and `git rebase --interactive ...` to rework your commits. Should this be too advanced for you,
make sure the "Allow edits by maintainers" checkbox is ticked so we can clean up the PR before merging.

For the commit message(s), follow [these guidelines][commits]. If you are unsure how to formulate a commit message,
run `git log` (on the file you are changing) for inspiration.

Trailers go in a single block at the end of the message, one per line and without blank lines in between, e.g.:

```txt
Fix crash on an empty schedule

The gateway sends an empty list when no schedule is set.

Fixes: #123
Co-authored-by: Jane Doe <jane@example.com>
```

You may reference the GitHub issue a commit resolves with `Fixes: #123` for a bug or `Closes: #123` for anything else.
Issues in other repositories can be referenced in the `owner/repo#123` format. GitHub
[will close the issue][closing-keywords] once the commit is merged into `main`.

Credit co-authors with a `Co-authored-by:` trailer, spelled as in [GitHub's documentation][co-authors]. CI rejects
other spellings such as `Co-Authored-By:`, which some tools like Claude Code add by default. It also rejects
`Claude-Session:` trailers, as they link to sessions nobody else can open.

[commits]: https://cbea.ms/git-commit/
[closing-keywords]: https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue
[co-authors]: https://docs.github.com/en/pull-requests/how-tos/commit-changes/creating-a-commit-with-multiple-authors

## Code quality

Check your changes before submitting.

### Style

```txt
uv sync --all-groups
uv run ruff check
uv run ruff format --check
uv run ty check
```

### Tests

```txt
uv sync --group test
uv run python -m pytest
```

### Licensing compliance

```txt
uv run reuse lint
```

## Debugging

Various strategies exist to figure out why things are not working the way you want them to. This section lists some
common ones.

### Verbose logging on the gateway

websocketd:

```
mkdir -p /etc/systemd/system/websocketd.service.d
cat << EOF > /etc/systemd/system/websocketd.service.d/debug.conf
[Service]
Environment=RUST_LOG=debug
EOF
systemctl daemon-reload && systemctl restart websocketd.service
```

lemonbeatd:

```
mkdir -p /etc/systemd/system/lemonbeatd.service.d
cat << EOF > /etc/systemd/system/lemonbeatd.service.d/debug.conf
[Service]
Environment=RUST_LOG=debug
EOF
systemctl daemon-reload && systemctl restart lemonbeatd.service
```

lwm2mserver (add `--log-level=lwm2mserver.event=DEBUG` as a argument to lwm2mserver):

```
mkdir -p /etc/systemd/system/lwm2mserver.service.d
cat << EOF > /etc/systemd/system/lwm2mserver.service.d/debug.conf
[Service]
ExecStart=
ExecStart=/usr/bin/lwm2mserver ppp0 --bind-to-device \\
                                    --server-uri "coap://[fc00::6:100:0:0]" \\
                                    --port 20017 \\
                                    --lemonbeat-dongle-connection \\
                                    --state-storage /var/lib/lwm2mserver \\
                                    --lb-key-file /var/lib/lemonbeatd/Network_management/Network_key.json \\
                                    --ipso-directories "\${IPSO_REGISTRY_DIR}/base" "\${IPSO_REGISTRY_DIR}/fwrolloutd" "\${IPSO_REGISTRY_DIR}/dev" \\
                                    --log-level=lwm2mserver.event=DEBUG \\
EOF
systemctl daemon-reload && systemctl restart lwm2mserver.service
```

cloudadapter:

```
mkdir -p /etc/systemd/system/cloudadapter.service.d
cat << EOF > /etc/systemd/system/cloudadapter.service.d/debug.conf
[Service]
ExecStart=
ExecStart=/usr/bin/cloudadapter --verbosity --debug
EOF
systemctl daemon-reload && systemctl restart cloudadapter.service
```

> [!TIP]
> Cloudadapter is not needed for local usage and disabling the service saves resources. However, for reverse-engineering
> how the services react to actions in the app, keeping the cloudadapter running and increasing its verbosity is helpful.
