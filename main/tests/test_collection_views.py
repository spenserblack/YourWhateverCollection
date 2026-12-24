from typing import override

from django.conf import settings
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse, reverse_lazy
from django.utils.html import format_html, format_html_join
from model_bakery import baker

from ..models import Collection, CollectionRelation, Item, StatDefinition, User


class TestCollectionListView(TestCase):
    url = reverse_lazy("main:collection-list")

    def test_unauthenticated_visibility(self):
        """
        It shows a list of public collections.
        """

        public_collection = baker.make(
            Collection,
            name="Test Public Collection",
            visibility=Collection.VisibilityChoices.PUBLIC,
        )
        private_collection = baker.make(
            Collection,
            name="Test Private Collection",
            visibility=Collection.VisibilityChoices.PRIVATE,
        )
        response = self.client.get(self.url)

        with self.subTest("Public collections are visible without authenticating"):
            self.assertContains(response, public_collection.name)

        with self.subTest("Private collections are hidden"):
            self.assertNotContains(response, private_collection.name)

    def test_authenticated_visibility(self):
        """
        It shows a list of public and owned collections.
        """

        user = User.objects.create_user("user")
        public_collection = baker.make(
            Collection,
            name="Test Public Collection",
            visibility=Collection.VisibilityChoices.PUBLIC,
        )
        owned_private_collection = baker.make(
            Collection,
            name="My Private Collection",
            visibility=Collection.VisibilityChoices.PRIVATE,
            owners=[user],
        )
        other_private_collection = baker.make(
            Collection,
            name="Their Private Collection",
            visibility=Collection.VisibilityChoices.PRIVATE,
        )
        self.client.force_login(user)
        response = self.client.get(self.url)

        with self.subTest("Public collections are always visible"):
            self.assertContains(response, public_collection.name)

        with self.subTest("Private collections are visible to their owners"):
            self.assertContains(response, owned_private_collection.name)

        with self.subTest(
            "Private collections are hidden from authenticated users who are not owners"
        ):
            self.assertNotContains(response, other_private_collection.name)

    def test_browse_form(self):
        collection_1 = baker.make(
            Collection,
            name="My Collection 1",
            slug="my-collection-1",
            visibility=Collection.VisibilityChoices.PUBLIC,
        )
        collection_2 = baker.make(
            Collection,
            name="My Collection 2",
            slug="my-collection-2",
            visibility=Collection.VisibilityChoices.PUBLIC,
        )

        tests = [
            (
                "Ordering by name ascending",
                {"browse-order_by": "name"},
                format_html_join(
                    "",
                    '<li><a href="{}">{}</a></li>',
                    [
                        (collection_1.get_absolute_url(), collection_1.name),
                        (collection_2.get_absolute_url(), collection_2.name),
                    ],
                ),
            ),
            (
                "Ordering by name descending",
                {"browse-order_by": "name", "browse-descending": True},
                format_html_join(
                    "",
                    '<li><a href="{}">{}</a></li>',
                    [
                        (collection_2.get_absolute_url(), collection_2.name),
                        (collection_1.get_absolute_url(), collection_1.name),
                    ],
                ),
            ),
        ]

        for message, data, expected in tests:
            with self.subTest(message, data=data):
                response = self.client.get(self.url, data)
                self.assertContains(response, expected, count=1, html=True)


class TestCollectionDetailView(TestCase):
    def setUp(self):
        super().setUp()
        self.collection = baker.make(
            Collection,
            visibility=Collection.VisibilityChoices.PUBLIC,
            name="Movies",
            slug="movies",
        )
        self.url = self.collection.get_absolute_url()

    def test_private_collections(self):
        collection = baker.make(
            Collection, visibility=Collection.VisibilityChoices.PRIVATE
        )
        url = collection.get_absolute_url()

        with self.subTest("Anonymous users cannot see private collections"):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 404)

        random_user = User.objects.create_user("random-user")
        owner = User.objects.create_user("owner")
        viewer = User.objects.create_user("viewer")
        collection.owners.add(owner)
        content_type = ContentType.objects.get_for_model(Collection)
        view_permission = Permission.objects.get(
            codename="view_collection", content_type=content_type
        )
        viewer.user_permissions.add(view_permission)

        tests = [
            ("Unrelated users cannot see private collections", random_user, 404),
            ("Owners can see private collections", owner, 200),
            (
                "Users with the main.view_collection permission can view collections",
                viewer,
                200,
            ),
        ]

        for message, user, status_code in tests:
            with self.subTest(message):
                self.client.force_login(user)
                response = self.client.get(url)
                self.assertEqual(response.status_code, status_code)

    def test_edit_collection_visibility(self):
        needle = format_html(
            '<a class="button primary" href="{url}">Edit</a>',
            url=reverse(
                "main:collection-update",
                kwargs={"pk": self.collection.pk, "slug": self.collection.slug},
            ),
        )

        with self.subTest("Hidden from unauthenticated users"):
            response = self.client.get(self.url)
            self.assertNotContains(response, needle, html=True)

        random_user = User.objects.create_user("random-user")
        owner = User.objects.create_user("owner")
        editor = User.objects.create_user("editor")
        self.collection.owners.add(owner)
        content_type = ContentType.objects.get_for_model(Collection)
        edit_permission = Permission.objects.get(
            codename="change_collection", content_type=content_type
        )
        editor.user_permissions.add(edit_permission)

        negative_tests = [
            ("Unrelated users cannot edit collections", random_user),
        ]

        positive_tests = [
            ("Owners can edit collections", owner),
            (
                "Users with the main.change_collection permission can edit collections",
                editor,
            ),
        ]

        for message, user in negative_tests:
            with self.subTest(message):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertNotContains(response, needle, html=True)

        for message, user in positive_tests:
            with self.subTest(message):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertContains(response, needle, html=True, count=1)

    def test_items(self):
        """
        Items are shown depending on the user's permissions.
        """
        self.collection.visibility = Collection.VisibilityChoices.PUBLIC
        self.collection.save()
        standard_user = User.objects.create_user("standard-user")
        owner = User.objects.create_user("owner")
        item_owner = User.objects.create_user("item-owner")
        self.collection.owners.add(owner)
        item_viewer = User.objects.create_user("item-viewer")
        item_content_type = ContentType.objects.get_for_model(Item)
        item_view_permission = Permission.objects.get(
            codename="view_item", content_type=item_content_type
        )
        item_viewer.user_permissions.add(item_view_permission)

        public_item = baker.make(
            Item,
            collection=self.collection,
            visibility=Item.VisibilityChoices.PUBLIC,
            name="Public",
            slug="public",
        )
        private_item = baker.make(
            Item,
            collection=self.collection,
            visibility=Item.VisibilityChoices.PRIVATE,
            name="Private",
            slug="private",
        )
        private_item.owners.add(item_owner)

        ITEM_LINK_FORMAT = '<li><a href="{url}">{label}</a></li>'
        PUBLIC_ITEM_NEEDLE = format_html(
            ITEM_LINK_FORMAT, url=public_item.get_absolute_url(), label=str(public_item)
        )
        PRIVATE_ITEM_NEEDLE = format_html(
            ITEM_LINK_FORMAT,
            url=private_item.get_absolute_url(),
            label=str(private_item),
        )

        positive_tests = [
            (standard_user, PUBLIC_ITEM_NEEDLE),
            (owner, PUBLIC_ITEM_NEEDLE),
            (item_owner, PRIVATE_ITEM_NEEDLE),
            (item_viewer, PUBLIC_ITEM_NEEDLE),
            (item_viewer, PRIVATE_ITEM_NEEDLE),
        ]

        negative_tests = [
            (standard_user, PRIVATE_ITEM_NEEDLE),
            (owner, PRIVATE_ITEM_NEEDLE),
        ]

        for user, needle in positive_tests:
            with self.subTest("User can view the item", user=user):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertContains(response, needle, html=True, count=1)

        for user, needle in negative_tests:
            with self.subTest("User cannot view the item", user=user):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertNotContains(response, needle, html=True)

    def test_add_item_visibility(self):
        needle = format_html(
            '<a class="button primary" href="{url}">Add a new item</a>',
            url=reverse(
                "main:item-create",
                kwargs={
                    "collection__pk": self.collection.pk,
                    "collection__slug": self.collection.slug,
                },
            ),
        )

        with self.subTest("Hidden from unauthenticated users"):
            response = self.client.get(self.url)
            self.assertNotContains(response, needle, html=True)

        random_user = User.objects.create_user("random-user")
        owner = User.objects.create_user("owner")
        creator = User.objects.create_user("creator")
        self.collection.owners.add(owner)
        content_type = ContentType.objects.get_for_model(Item)
        create_permission = Permission.objects.get(
            codename="add_item", content_type=content_type
        )
        creator.user_permissions.add(create_permission)

        negative_tests = [
            ("Unrelated users cannot add items", random_user),
        ]

        positive_tests = [
            ("Owners can add items", owner),
            (
                "Users with the main.add_item permission can add items",
                creator,
            ),
        ]

        for message, user in negative_tests:
            with self.subTest(message):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertNotContains(response, needle, html=True)

        for message, user in positive_tests:
            with self.subTest(message):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertContains(response, needle, html=True, count=1)

    def test_related_collections(self):
        """
        It lists related collections that the user is allowed to see.
        """
        user = User.objects.create_user("user")
        self.client.force_login(user)
        public_related = baker.make(
            Collection,
            name="Actors",
            slug="actors",
            visibility=Collection.VisibilityChoices.PUBLIC,
        )
        baker.make(
            CollectionRelation,
            collection=self.collection,
            related_collection=public_related,
        )
        private_owned = baker.make(
            Collection,
            name="Sequels",
            slug="sequels",
            visibility=Collection.VisibilityChoices.PRIVATE,
            owners=[user],
        )
        baker.make(
            CollectionRelation,
            collection=self.collection,
            related_collection=private_owned,
        )
        private_unowned = baker.make(
            Collection,
            name="Prequels",
            slug="prequels",
            visibility=Collection.VisibilityChoices.PRIVATE,
        )
        baker.make(
            CollectionRelation,
            collection=self.collection,
            related_collection=private_unowned,
        )
        needle_format_string = '<li><a href="{url}">{label}</a></li>'
        public_needle = format_html(
            needle_format_string,
            url=public_related.get_absolute_url(),
            label=str(public_related),
        )
        private_owned_needle = format_html(
            needle_format_string,
            url=private_owned.get_absolute_url(),
            label=str(private_owned),
        )
        private_unowned_needle = format_html(
            needle_format_string,
            url=private_unowned.get_absolute_url(),
            label=str(private_unowned),
        )

        response = self.client.get(self.url)

        with self.subTest("Users can see public related collections"):
            self.assertContains(response, public_needle, count=1, html=True)

        with self.subTest("Users can see private related collections that they own"):
            self.assertContains(response, private_owned_needle, count=1, html=True)

        with self.subTest(
            "Users cannot see private related collections they do not own"
        ):
            self.assertNotContains(response, private_unowned_needle, html=True)

    def test_add_related_collection_visibility(self):
        needle = format_html(
            '<a class="button primary" href="{url}">Add related collection</a>',
            url=reverse(
                "main:collectionrelation-create",
                kwargs={
                    "collection__pk": self.collection.pk,
                    "collection__slug": self.collection.slug,
                },
            ),
        )

        with self.subTest("Hidden from unauthenticated users"):
            response = self.client.get(self.url)
            self.assertNotContains(response, needle, html=True)

        random_user = User.objects.create_user("random-user")
        owner = User.objects.create_user("owner")
        creator = User.objects.create_user("creator")
        self.collection.owners.add(owner)
        content_type = ContentType.objects.get_for_model(CollectionRelation)
        create_permission = Permission.objects.get(
            codename="add_collectionrelation", content_type=content_type
        )
        creator.user_permissions.add(create_permission)

        negative_tests = [
            ("Unrelated users cannot add relations", random_user),
        ]

        positive_tests = [
            ("Owners can add relations", owner),
            (
                "Users with the main.add_collectionrelation permission can add relations",
                creator,
            ),
        ]

        for message, user in negative_tests:
            with self.subTest(message):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertNotContains(response, needle, html=True)

        for message, user in positive_tests:
            with self.subTest(message):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertContains(response, needle, html=True, count=1)

    def test_remove_relation_visibility(self):
        relation = baker.make(
            CollectionRelation,
            collection=self.collection,
            related_collection__visibility=Collection.VisibilityChoices.PUBLIC,
            related_collection__name="Actors",
            related_collection__slug="actors",
        )
        no_delete_needle = format_html(
            '<li><a href="{related_url}">{related}</a></li>',
            related_url=relation.related_collection.get_absolute_url(),
            related=str(relation.related_collection),
        )
        delete_needle = format_html(
            '<a class="button danger" href="{url}?next={next_url}">Remove relation</a>',
            url=reverse(
                "main:collectionrelation-delete",
                kwargs={
                    "collection__pk": self.collection.pk,
                    "collection__slug": self.collection.slug,
                    "related_collection__pk": relation.related_collection.pk,
                    "related_collection__slug": relation.related_collection.slug,
                },
            ),
            next_url=self.collection.get_absolute_url(),
        )

        standard_user = User.objects.create_user("standard-user")
        deleter = User.objects.create_user("deleter")
        content_type = ContentType.objects.get_for_model(CollectionRelation)
        delete_permission = Permission.objects.get(
            codename="delete_collectionrelation", content_type=content_type
        )
        deleter.user_permissions.add(delete_permission)

        tests = [
            (
                "Standard users just see the list of relations",
                standard_user,
                no_delete_needle,
                delete_needle,
            ),
            (
                "Deleters see a link to the delete form",
                deleter,
                delete_needle,
                no_delete_needle,
            ),
        ]

        for message, user, expected, unexpected in tests:
            self.client.force_login(user)
            response = self.client.get(self.url)
            with self.subTest(f"{message} (check expected)"):
                self.assertContains(response, expected, count=1, html=True)

            with self.subTest(f"{message} (check unexpected)"):
                self.assertNotContains(response, unexpected, html=True)

    def test_no_stat_definitions(self):
        """
        A warning is shown.
        """
        response = self.client.get(self.url)
        self.assertContains(
            response,
            "<p>There are currently no stat definitions for this collection.</p>",
            html=True,
        )

    def test_stat_definition_table(self):
        """
        It lists stat definitions in the correct order.
        """
        definition_1 = baker.make(
            StatDefinition,
            collection=self.collection,
            label="Synopsis",
            description="A brief summary.",
            help_text="Write a small be clear summary.",
            kind=StatDefinition.KindChoices.LARGE_TEXT,
            order=1,
        )
        definition_3 = baker.make(
            StatDefinition,
            collection=self.collection,
            label="Rating",
            description="Your overall feeling.",
            help_text="Don't just choose 1 or 5 unless it's really the worst or the best.",
            kind=StatDefinition.KindChoices.FIVE_STAR_RATING,
            order=3,
        )
        definition_2 = baker.make(
            StatDefinition,
            collection=self.collection,
            label="Rating date",
            description="When the movie was released.",
            help_text="",
            kind=StatDefinition.KindChoices.DATE,
            order=2,
        )

        needle = format_html_join(
            "",
            '<tr><th scope="row">{}</th><td>{}</td><td>{}</td><td>{}</td></tr>',
            [
                (
                    definition_1.label,
                    definition_1.description,
                    definition_1.help_text,
                    definition_1.get_kind_display(),
                ),
                (
                    definition_2.label,
                    definition_2.description,
                    definition_2.help_text,
                    definition_2.get_kind_display(),
                ),
                (
                    definition_3.label,
                    definition_3.description,
                    definition_3.help_text,
                    definition_3.get_kind_display(),
                ),
            ],
        )

        response = self.client.get(self.url)
        self.assertContains(response, needle, count=1, html=True)

    def test_add_stat_definition_visibility(self):
        collection = baker.make(
            Collection, visibility=Collection.VisibilityChoices.PUBLIC
        )
        url = collection.get_absolute_url()
        needle = format_html(
            '<a class="button primary" href="{url}">Add a new stat definition</a>',
            url=reverse(
                "main:statdefinition-create",
                kwargs={
                    "collection__pk": collection.pk,
                    "collection__slug": collection.slug,
                },
            ),
        )

        with self.subTest("Hidden from unauthenticated users"):
            response = self.client.get(url)
            self.assertNotContains(response, needle, html=True)

        random_user = User.objects.create_user("random-user")
        owner = User.objects.create_user("owner")
        creator = User.objects.create_user("creator")
        collection.owners.add(owner)
        content_type = ContentType.objects.get_for_model(StatDefinition)
        create_permission = Permission.objects.get(
            codename="add_statdefinition", content_type=content_type
        )
        creator.user_permissions.add(create_permission)

        negative_tests = [
            ("Unrelated users cannot add stat definitions", random_user),
        ]

        positive_tests = [
            ("Owners can add definitions", owner),
            (
                "Users with the main.add_statdefinition permission can add definitions",
                creator,
            ),
        ]

        for message, user in negative_tests:
            with self.subTest(message):
                self.client.force_login(user)
                response = self.client.get(url)
                self.assertNotContains(response, needle, html=True)

        for message, user in positive_tests:
            with self.subTest(message):
                self.client.force_login(user)
                response = self.client.get(url)
                self.assertContains(response, needle, html=True, count=1)


class TestCollectionCreateView(TestCase):
    url = reverse_lazy("main:collection-create")

    def test_unauthenticated(self):
        """
        It redirects to the login page.
        """
        response = self.client.get(self.url)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

    def test_post(self):
        user = User.objects.create_user("user")
        self.client.force_login(user)
        data = {
            "name": "My Favorite Movies",
            "item_name": "movie",
            "item_name_plural": "movies",
            "visibility": Collection.VisibilityChoices.PRIVATE,
        }
        response = self.client.post(self.url, data)
        collection = Collection.objects.latest("created_at")

        with self.subTest("It redirects to the collection's page"):
            self.assertRedirects(response, collection.get_absolute_url())

        for field, value in data.items():
            with self.subTest("It saves the field's value", field=field):
                self.assertEqual(getattr(collection, field), value)

        with self.subTest("It sets the created_by field"):
            self.assertEqual(collection.created_by, user)

        with self.subTest("It sets the last_updated_by field"):
            self.assertEqual(collection.last_updated_by, user)

        with self.subTest("It makes the user an owner"):
            self.assertIn(user, collection.owners.all())

        with self.subTest("It gives the collection a slug"):
            self.assertEqual(collection.slug, "my-favorite-movies")


class TestCollectionUpdateView(TestCase):
    @override
    def setUp(self):
        self.collection = baker.make(
            Collection,
            created_by__username="creator",
            last_updated_by__username="previous-editor",
        )
        self.url = reverse(
            "main:collection-update", kwargs=self.collection.get_absolute_url_kwargs()
        )

    def test_unauthenticated(self):
        """
        It redirects to the login page.
        """
        response = self.client.get(self.url)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

    def test_owner_permissions(self):
        owner = User.objects.create_user("owner")
        self.collection.owners.add(owner)
        self.client.force_login(owner)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_editor(self):
        editor = User.objects.create_user("editor")
        content_type = ContentType.objects.get_for_model(Collection)
        change_permission = Permission.objects.get(
            codename="change_collection", content_type=content_type
        )
        editor.user_permissions.add(change_permission)
        self.client.force_login(editor)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_post(self):
        editor = User.objects.create_user("editor")
        content_type = ContentType.objects.get_for_model(Collection)
        view_permission = Permission.objects.get(
            codename="view_collection", content_type=content_type
        )
        change_permission = Permission.objects.get(
            codename="change_collection", content_type=content_type
        )
        editor.user_permissions.add(view_permission, change_permission)
        self.client.force_login(editor)
        data = {
            "name": "My Favorite Movies",
            "item_name": "movie",
            "item_name_plural": "movies",
            "visibility": Collection.VisibilityChoices.PRIVATE,
        }
        response = self.client.post(self.url, data)
        self.collection.refresh_from_db()

        with self.subTest("It redirects to the collection's page"):
            self.assertRedirects(response, self.collection.get_absolute_url())

        for field, value in data.items():
            with self.subTest("It saves the field's value", field=field):
                self.assertEqual(getattr(self.collection, field), value)

        with self.subTest("It does not set the created_by field"):
            self.assertNotEqual(self.collection.created_by, editor)

        with self.subTest("It sets the last_updated_by field"):
            self.assertEqual(self.collection.last_updated_by, editor)


class TestCollectionDeleteView(TestCase):
    @override
    def setUp(self):
        self.collection = baker.make(Collection)
        self.url = reverse(
            "main:collection-delete", kwargs=self.collection.get_absolute_url_kwargs()
        )

    def test_unauthenticated(self):
        """
        It redirects to the login page.
        """
        response = self.client.get(self.url)
        self.assertRedirects(response, f"{settings.LOGIN_URL}?next={self.url}")

    def test_permissions(self):
        content_type = ContentType.objects.get_for_model(Collection)
        owner = User.objects.create_user("owner")
        self.collection.owners.add(owner)
        deleter = User.objects.create_user("deleter")
        delete_permission = Permission.objects.get(
            codename="delete_collection", content_type=content_type
        )
        deleter.user_permissions.add(delete_permission)
        viewer = User.objects.create_user("viewer")
        view_permission = Permission.objects.get(
            codename="view_collection", content_type=content_type
        )
        viewer.user_permissions.add(view_permission)

        tests = [
            ("Owners can delete collections", owner, 200),
            ("Users with the delete permission can delete collections", deleter, 200),
            ("Other users cannot delete collections", viewer, 404),
        ]

        for message, user, status_code in tests:
            with self.subTest(message, user=user):
                self.client.force_login(user)
                response = self.client.get(self.url)
                self.assertEqual(response.status_code, status_code)

    def test_post(self):
        deleter = User.objects.create_user("deleter")
        content_type = ContentType.objects.get_for_model(Collection)
        delete_permission = Permission.objects.get(
            codename="delete_collection", content_type=content_type
        )
        deleter.user_permissions.add(delete_permission)
        self.client.force_login(deleter)
        response = self.client.post(self.url)

        with self.subTest("It deletes the record"):
            self.assertFalse(Collection.objects.filter(pk=self.collection.pk).exists())

        with self.subTest("It redirects to the collection list page"):
            self.assertRedirects(response, reverse("main:collection-list"))
