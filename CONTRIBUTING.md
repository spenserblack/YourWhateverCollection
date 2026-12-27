# Contributing

This document provides guidelines for interacting with this project.

If you use AI, please refer to the [AI Policy](./AI_POLICY.md) for additional
guidelines and instructions.

## Creating commits and pull requests

### Small and useful

Commits should ideally be as small as possible while still being useful. This
makes them easier to review, and additionally makes Git subcommands such as
`git bisect` and `git revert` easier to use.

### Authoring commit messages

Commit messages should be informative. The title should give a general idea of
*what* was changed, and an optional commit message body can provide more details.
The title should be written in the
[imperative present tense](https://en.wikipedia.org/wiki/Imperative_mood). Each
line should be 72 characters or less wide (some text editors will guide you to this
limit automatically).

Strict commit message formats like
[conventional commits](https://www.conventionalcommits.org/en/v1.0.0/) are allowed,
but not required. You're not required to describe *where* the changes occurred,
because that is typically evident from the commit diff.

#### Examples

```
Return an error when a username is too long

This fixes a 500 error that would be raised by the login form if the
username was too long. The login page could break if the username was
too long. This now returns an informative error message instead.
```

```
Add a password reset form
```
