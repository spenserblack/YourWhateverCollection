# YourWhateverCollection

[![CI](https://github.com/spenserblack/YourWhateverCollection/actions/workflows/ci.yml/badge.svg)](https://github.com/spenserblack/YourWhateverCollection/actions/workflows/ci.yml)

## Description

This is a Django application that you can use to make one or more collections
for whatever you want. A personal database of movie reviews, a list of the
programming languages you want to learn, or whatever. The site structure is
customizable, with dynamically named collections and dynamically defined stats
for collections' items. Items can be related to other items from the same or
other collections, so you can, for example, link movies to their sequels, or
music to its composer.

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
3. Copy [`.env.example`](./.env.example) to `.env`
4. Call `npm install`

For more information, read [the contributing documentation](./CONTRIBUTING.md).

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

Refer to the [AI Policy](./AI_POLICY.md) for more information on this project's
stance on AI.

## Infrequently asked questions

Nobody asked, but I'll answer anyway, to explain some of the decisions made.

### Why no JavaScript?

This was a personal challenge to see if I could rely solely on existing HTML
features and some CSS.

### Why does this website look like it's from the '90s?

I felt like rebelling against the current standards of sans-serif fonts and
rounded corners.

### Why is the first release version 1?

So this project doesn't stay permanently at v0.
