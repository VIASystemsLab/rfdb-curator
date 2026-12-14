# Platform conventions

A platform repository runs services, holds state, and can destroy hours of work
with one command. The rules below are about that, not about style.

## Never do these on your own initiative

- `docker compose down -v`. The `-v` drops named volumes, which is the database.
- Anything that writes into a data, storage or cache directory.
- A full re-index, re-encode, or bulk download. These cost hours and gigabytes.
- Deploying, publishing, or promoting a build to any live environment.

Describe the command and let the user run it.

Cheap and fine without asking: `docker compose ps`, `docker compose config`,
`docker compose logs`, a health-check `curl` against localhost. The permission
rules still prompt for that `curl`, because they cannot tell localhost from any
other host.

## The Docker daemon is the user's

**Never start or restart the Docker daemon or Docker Desktop yourself.** If the
engine is down, say so and ask. Running `docker compose` against a live daemon
is fine; launching the engine is the user's prerogative.

## Untrusted code stays in the container

**Never run Node, npm or npx on the host.** All JavaScript execution and
JavaScript dependency installation happen inside a container. Package install
scripts execute arbitrary code, and the host has the credentials. Any other
package install on the host needs a yes first; where the python-package rules
apply, they say how.

## Images

Pin every image tag. Never `latest`, never an open-ended range.
Pin exactly unless `repo-specific.md` gives another form, such as major.minor so that patch releases arrive on the next rebuild.
Secrets and `.env` follow `security.md`.

## Compose files

The compose files carry the deployment values: keep each equal to the code's
default for that setting (the general rule is in `code-style.md`, under
configuration). When they drift, the service works locally and fails in deployment, which is the
worst way to find out.

## Clusters

Where this repository deploys to a Kubernetes cluster: a cluster is remote and
reached with stored credentials, so `kubectl`, and any other cluster client
such as `oc`, acts as the user on a shared system.

- **Name the cluster on every command**, run or proposed: `--kubeconfig` and
  `--context` both, since a context name alone can match another file's
  cluster. Never set `KUBECONFIG`, and never change any kubeconfig's current
  context.
- **Which kubeconfig and context reach which cluster is a local fact**: look
  in the memory store, and ask if it is not there. Which clusters there are,
  and what runs where, belongs in `overview.md`.
- **A read** (`get`, `describe`, `logs`, `diff`) reaches the network with
  stored credentials: it needs a yes, every time.
- **A change** (`apply`, `create`, `delete`, `edit`, `patch`, `scale`,
  `rollout`) is the user's to run, unless this repository's own rules allow
  agents to change a cluster, under Relaxations, naming this section and the
  clusters. Even then, for each one:
  1. run `kubectl diff`, or the command with `--dry-run=server`, and show the
     result;
  2. give the exact command, naming the cluster, and wait for a yes to that
     command;
  3. afterwards, read back what changed and report it.

  A `delete` names each resource: never a selector, `--all` or a namespace.
- **`exec`** runs exactly the command shown, never an interactive shell. A
  command that does not only read counts as a change.
- **On a Secret, key names only**: never `-o yaml` or `-o json`, never its
  data or its annotations, which can hold the data too. Never `env` or
  `printenv` without arguments in a pod.
