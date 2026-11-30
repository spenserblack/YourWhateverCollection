# Architecture

This document describes how the code and database is organized, so I stop losing
track of what I'm thinking.

## Overall concept

A collection is the definition of a group of items, and items are organized
within a collection. Additionally, an item can have its own subcollection. For
example, A movie would be an item under a collection of movies, and a movie has
a collection of actors. It would be very repetitive to define an "actors"
subcollection under each movie, so collections have related collections. An
item, then, belongs to a collection, and it has related collections through its
owning collection. A movie, for example, has many actors, and an actor is in
many movies.

Despite collections having a self-reference, they are _displayed_ as if they are
under an item. When you look at a movie, you will see the subcollection "actors"
underneath it. This can be achieved by looking at the parent collection, and
fetching its related collections. Then, when you look at an actor, "movies" is a
related collection, so we can list the movies that an actor has been in.

So an item is within a collection, and a collection has a many-to-many relation
to other collections. How do we say _which_ items belong to another item. How
would we say _which_ movies an actor has been in, and _which_ actors starred in
a movie? Items themselves have a many-to-many self-reference.

### Putting it all together

We'll continue to use the movie example.

A user looks at a collection of movies. They click on a movie. The "movies"
collection has the related collections "actors" and "directors", so we display a
list of actors and directors under the movie. We go from item -> collection ->
related collections. The items displayed _underneath_ the subcollections are
items within those subcollections, filtered to those that have a relation to the
currently viewed item.

```python
# This example avoids the actual implementation to make this easier to read.
item: Item = get_item()
subcollections: list[Collection] = item.collection.subcollections
all_sub_items: set[Item] = item.related_items
grouped_sub_items: dict[Collection, list[Item]] = {}
for subcollection in subcollections:
    grouped_sub_items[subcollection] = []
    for sub_item in subcollection.items:
        if sub_item in all_sub_items:
            grouped_sub_items[subcollection].append(sub_item)

data = {
    "item": item,
    "sub-collections": grouped_sub_items,  # This maps sub-collections to related items.
}
```

## Ownership / permissions

This application uses Django's built-in permission models, but this is really intended
for site administrators, not standard users. For standard users, permission is defined by
ownership. A user owns a collection that they create, and any items within that collection.

If a user loses ownership to a collection, they should also lose ownership to any item within that collection.
