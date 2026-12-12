# Local interview preparation

Prepare the environment the exercise actually requires. Take the language,
runtime version, package manager, services and allowed tools from the
interviewer's instructions, not from this file. If their checklist names an
editor or AI tool other than yours, confirm beforehand that yours is acceptable.

## Before the day

- Verify screen sharing in the real call tool, in the browser and desktop
  session you will use. Launching the browser alone does not establish that
  sharing works; start a test call and present a window.
- Decide where a supplied archive will be extracted, and have an archive
  listing tool available so its contents can be inspected first.
- Check that the editor, AI tool, version control and the exercise's language
  toolchain start and report the expected versions.
- If the exercise uses containers, verify daemon access and the compose plugin
  without altering user settings.
- Confirm the AI tool is authenticated. Do not print tokens or open credential
  files during a screen share. Close unrelated windows and notifications.

Use a project or Nix shell rather than installing tools globally where that is
the local convention. If the supplied repository declares its own environment,
inspect it before deciding which one to use.

Pre-pull container images only when the exercise names them, with network and
container authorization, never automatically during skill discovery. Use the
versions or digests the exercise supplies; a latest tag is cache warming, not a
reproducible pin. Do not replace a provided stack, expose admin services or add
services that are not needed.

These steps do not prove the exercise's tests or behavior work. CODE's
evaluation phase must demonstrate them on the actual repository.

## Example profile: Python service with container-based metrics

One concrete setup, shown as an example of filling in the checklist above. Use
it only when the exercise matches; substitute the equivalent commands otherwise.

```sh
nvim --version | head -1      # or your editor
claude --version              # or your agreed AI tool
python3 --version             # 3.12+ for this profile
uv --version
docker --version
docker compose version
git --version
make --version
```

Check the repository's documented uv and test commands work. Optional image
cache warming for this profile, requiring authorization:

```sh
docker pull prom/prometheus:latest
docker pull grafana/grafana:latest
docker pull python:3.12-slim
```
