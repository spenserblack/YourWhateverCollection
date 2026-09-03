# Architecture

## Database

The following is a [Mermaid][mermaid] diagram on the database structure.

```mermaid
---
title: Database
---
erDiagram
    User {
        string username
        string display_name
        image identicon
        image picture
        date birthday
    }
    Collection {
        string name
        string item_name
        string item_name_plural
        datetime created_at
        datetime last_updated_by
        enum visibility
    }
    Item {
        string name
        datetime created_at
        datetime last_updated_by
        enum visibility
    }
    StatDefinition {
        string label
        string description
        string help_text
        enum kind
        int order
    }
    StatInteger {
        int value
    }
    StatSmallText {
        string value
    }
    StatLargeText {
        string value
    }
    StatFiveStarRating {
        decimal value
    }
    StatDate {
        date value
    }
    StatTime {
        time value
    }
    StatDateTime {
        datetime value
    }
    StatUrl {
        string value
    }
    Collection ||--o{ Item : has
    Item }o--|| Collection : "is a sub-collection of"
    Collection ||--o{ StatDefinition : "is defined by"
    Item ||--o{ Stat : has
    Stat ||--o| StatInteger : is
    Stat ||--o| StatSmallText : is
    Stat ||--o| StatLargeText : is
    Stat ||--o| StatFiveStarRating : is
    Stat ||--o| StatDate : is
    Stat ||--o| StatTime : is
    Stat ||--o| StatDateTime : is
    Stat ||--o| StatUrl : is
    Stat |o--|| StatDefinition : is
    Collection }o--|| User : "created by"
    Collection }o--|| User : "last updated by"
    Item }o--|| User : "created by"
    Item }o--|| User : "last updated by"
```

[mermaid]: https://mermaid.ai/
