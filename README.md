# YourWhateverCollection

## Description

This is a Django application that you can use to make one or more collections about... whatever.
The site structure is highly customizable, with dynamically named collections and dynamically
defined stats for collections' items.

### Dynamic stats

Each stat has a label, type, optional description, and optional help text. These include:

- Small text input. Single-line, never more than 255 characters.
- Large text input. Can be multiple lines.
- Number.
- Star rating. Maximum number of stars is dynamically defined.
- Date, time, and datetime input.
- URL.

## Example structure

For example, your collection structure can look like this:

- **Movies:**
  - *Item:*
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
  - *Item:*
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
