# Architecture

## Database

The following is a [Mermaid][mermaid] diagram on the database structure.

```mermaid
---
title: Database
---
erDiagram
    Collection {
        string name
        string description
    }
    Item {}
    StatDefinition {
        string label
        string description
        string help_text
        enum kind
        int order
    }
    NumberStat {
        int value
    }
    StringStat {
        string value
    }
    Collection ||--o{ Collection : contains
    Collection ||--o{ Item : has
    Collection ||--o{ StatDefinition : "is defined by"
    Item ||--o{ NumberStat : has
    Item ||--o{ StringStat : has
    NumberStat |o--|| StatDefinition : is
    StringStat |o--|| StatDefinition : is
```

[mermaid]: https://mermaid.ai/
