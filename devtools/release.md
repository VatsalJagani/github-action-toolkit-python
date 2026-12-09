# Release Process

A release is one PR, opened by a workflow. Once it merges into `main`, you run the
[Release workflow](../.github/workflows/release.yml), which publishes it to GitHub and
PyPI. It runs only when you start it, never on its own after a merge.

| Step | Who |
| --- | --- |
| Add a line under `## Unreleased` in `CHANGELOG.md` in each PR | The PR's author (the CHANGELOG Check enforces it, except for Dependabot) |
| Choose the version and start the release | You: run the Prepare release workflow |
| Check the notes and add the Dependabot updates in the release PR | You, or whoever you ask, then you merge it |
| Start the release | You: run the Release workflow on `main` |
| Run the tests, tag `vX.Y.Z`, build the package | Release workflow |
| Publish the GitHub release with its notes, and the package to PyPI | Release workflow |


## In every PR

Add a line about the change under `## Unreleased` in `CHANGELOG.md`, under a
`### Added`, `### Changed`, `### Fixed`, `### Removed` or `### Security` heading.
These lines become the release notes.


## Releasing a version

1. Pick the version, following [Semantic Versioning](https://semver.org/). While the
   version is `0.x`, a minor release (`0.11.0`) may change the API and a patch
   (`0.10.1`) is for fixes. A pre-release like `1.0.0rc1` is published as a GitHub
   pre-release and a PyPI pre-release.

2. In the Actions tab, open Prepare release, click Run workflow on `main`, and enter the
   version without the `v` (e.g. `0.11.0`). It opens the PR "Release v0.11.0", which sets
   the version in `github_action_toolkit/version.py` and turns the lines under
   `## Unreleased` into the `v0.11.0` section of `CHANGELOG.md`. Its description lists
   the Dependabot PRs merged since the last release.

3. In that PR, check the notes, and add a line for each Dependabot update worth
   mentioning (Dependabot PRs skip the CHANGELOG Check).

4. Merge it.

5. In the Actions tab, open Release and click Run workflow on `main`. On `main`'s
   newest commit, it:
    * runs the tests,
    * creates the tag `v0.11.0` and builds the package from it (the package takes its
      version from the tag),
    * publishes the GitHub release `v0.11.0`, marked Latest, with that version's notes
      and the list of commits since the previous release,
    * publishes the package to PyPI.

You can also prepare a release by hand on a branch with
`make prepare-release VERSION=0.11.0` and open the PR yourself.


### Things to know

* The Prepare release workflow needs the repository setting "Allow GitHub Actions to
  create and approve pull requests" (Settings, Actions, General, Workflow permissions).
* GitHub doesn't run the PR checks on a PR opened by a workflow, so the Prepare release
  workflow starts the test workflow on the release branch itself. Its results show on
  the PR. The Release workflow runs the tests again before tagging.
* Run Release soon after merging the release PR. It releases `main`'s newest commit,
  so anything merged in between goes into the release without being in its notes.
* If something merges into `main` while the release PR is open, run Prepare release
  again with the same version. It rebuilds the release PR from the new `main`, so add
  any changes you made in the PR again.


### Fixing a failed release

Nothing is pushed until the tests pass, the package builds and the notes are written,
so a failure there leaves nothing to clean up: fix it in a PR, merge it, and run
Release again. Each later step (pushing the tag, the GitHub release, the PyPI upload)
runs only if it isn't done yet, so if one of them fails, run Release again on `main` to
finish the rest. The package is then built from the tag, not from the newest `main`.
Run on a version that is already fully released, it changes nothing and says so.

The workflow also stops with an error if `github_action_toolkit/version.py` names a
version older than the newest release.


### Pypi Authentication (**Authorize** your repository to publish to PyPI)

* Go to [the publishing settings page](https://pypi.org/manage/account/publishing/).

* Find "Trusted Publisher Management" and register your GitHub repo as a new
     "pending" trusted publisher

* Enter the project name, repo owner, repo name, and `release.yml` as the workflow
     name. (You can leave the "environment name" field blank.)


## readthedocs Doc Publish Setup (First Time Only)

(Optional) If you want to deploy your API docs to [readthedocs.org](https://readthedocs.org), go to the [readthedocs dashboard](https://readthedocs.org/dashboard/import/?) and import your new project.

    Then click on the "Admin" button, navigate to "Automation Rules" in the sidebar, click "Add Rule", and then enter the following fields:

    - **Description:** Publish new versions from tags
    - **Match:** Custom Match
    - **Custom match:** v[vV]
    - **Version:** Tag
    - **Action:** Activate version

    Then hit "Save".

    *After your first release, the docs will automatically be published to [your-project-name.readthedocs.io](https://your-project-name.readthedocs.io/).*
