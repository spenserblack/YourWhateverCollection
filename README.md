# YourWhateverCollection

## Description

This is a Django application that you can use to make one or more collections
about... whatever. The site structure is highly customizable, with dynamically
named collections and dynamically defined stats for collections' items.

### Features

- Dynamic stats. Each collection defines the type of stats that belong it its
  items.
  - Small text input. Single-line, never more than 255 characters.
  - Large text input. Can be multiple lines.
  - Number.
  - Star rating.
  - Date, time, and datetime input.
  - URL.
- No client-side JavaScript required. While this project does not completely
  remove client-side JavaScript, as a challenge to myself I want this site to be
  completely usable even if JavaScript is disabled.

## Example structure

For example, your collection structure can look like this:

- **Movies:**
  - _Item:_
    - Stats:
      - Name (small text input)
      - Description (large text input)
      - Release date (date input)
      - Rating (star rating)
    - Subcollections:
      - Actors:
      - ...
      - Sequels:
        - ...
- **Video games:**
  - _Item:_
    - Stats:
      - Name (small text input)
      - Description (large text input)
      - Difficulty (star rating)
      - Hours to beat (number)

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

[npm]: https://www.npmjs.com/
[pnpm]: https://pnpm.io/
[yarn]: https://yarnpkg.com/
