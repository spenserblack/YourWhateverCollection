# YourWhateverCollection

## Description

This is a Django application that you can use to make one or more collections
about... whatever. The site structure is highly customizable, with dynamically
named collections and dynamically defined stats for collections' items.

### Features

- Dynamic stats. An item's details and form are defined by its collection.
- No client-side JavaScript _required._ While this project may include
  client-side JavaScript, the site should be fully usable even if its disabled.

## Development

1. Activate your virtual environment
2. Set up your dependencies:
   ```shell
   python -m pip install -U pip
   pip install -r requirements.txt -r requirements-dev.txt
   pre-commit install
   ```
3. Copy [`.env.example`](./.env.example) to `.env` (or make a symbolic link)
4. Make sure you are set up with a Node.js package manager. While [npm][npm]'s,
   [yarn][yarn]'s, and [pnpm][pnpm]'s lock files [are ignored](./.gitignore) to
   avoid _requiring_ one specific package manager, most development occurs using
   [pnpm][pnpm].

   Call the install command (e.g. `pnpm i`) for your preferred Node package
   manager.

## AI Usage

At the time of the first public release, _no AI,_ including but not limited to:

- AI agents
- LLM-powered autocompletions
- code copied and pasted from a chatbot's output

has been used in this application's development. It cannot be guaranteed that an
external contributor may use AI tools. If a _maintainer_ ever submits
AI-generated code, or uses an AI agent to submit code on their behalf, this
section should be updated.

The intent of this section isn't to condemn AI users, but to ensure readers that
this project is written and maintained by a real human.

[npm]: https://www.npmjs.com/
[pnpm]: https://pnpm.io/
[yarn]: https://yarnpkg.com/
