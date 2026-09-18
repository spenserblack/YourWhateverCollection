# Maintaining

This document provides guidelines for development and maintenance.

## Be deliberate with dependencies

When a dependency becomes unmaintained, it can be difficult to handle. This is
especially true if the dependency adds constraints to other dependencies. For
example, many Django utility packages are limited to specific Django versions,
and it can be difficult to upgrade to a newer version of Django if a Django
utility package hasn't been updated to support that newer version.

Before adding a new dependency, consider these things:

- Can the functionality be implemented in this codebase without much effort?
- Is the dependency currently well-maintained, and is it reasonable to assume
  that it will continue to be well-maintained?

  - Is it maintained and owned by a single person, or by a team?
  - Is it popular enough to have continued community interest?
