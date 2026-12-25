__all__ = ("StatDefinition",)
from decimal import Decimal

from django import forms
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from .collection import Collection
from .shared import (
    FIVE_STAR_RATING_DECIMAL_PLACES,
    FIVE_STAR_RATING_DIGITS,
    FIVE_STAR_RATING_MAX_VALUE,
    FIVE_STAR_RATING_MIN_VALUE,
    SMALL_TEXT_SIZE,
)


class StatDefinition(models.Model):
    collection = models.ForeignKey(
        Collection,
        on_delete=models.CASCADE,
        verbose_name=_("collection"),
        related_name="stat_definitions",
        related_query_name="stat_definition",
    )

    label = models.CharField(_("label"), max_length=31)
    description = models.CharField(_("description"), max_length=100, blank=True)
    help_text = models.CharField(_("help text"), max_length=100, blank=True)

    class KindChoices(models.TextChoices):
        SMALL_TEXT = "small-text", _("small text")
        LARGE_TEXT = "large-text", _("large text")
        INTEGER = "integer", _("whole number")
        FIVE_STAR_RATING = "five-star", _("five star rating")
        DATE = "date", _("date")
        TIME = "time", _("time")
        DATETIME = "datetime", _("datetime")
        URL = "url", _("URL")

    kind = models.CharField(
        _("type"),
        max_length=max(len(value) for value in KindChoices.values),
        choices=KindChoices.choices,
        help_text=_("Select how the stat should be rendered."),
    )

    order_validators = [MinValueValidator(1)]
    order = models.PositiveIntegerField(
        _("order"),
        validators=order_validators,
        help_text=_(
            "Set the order that stats should appear in. Two stats cannot have the same order."
        ),
    )

    def as_form(self, *args, prefix: str | None = None, **kwargs):
        """
        Creates a form instance matching the definition.

        The instance has a single form field, and the form uses the definition's
        primary key as a prefix by default. All other arguments are passed to the form.
        """
        if prefix is None:
            prefix = str(self.pk)
        return self.as_form_class()(*args, prefix=prefix, **kwargs)

    def as_form_class(self):
        """
        Creates a form class with a single field.

        See ``as_form_field`` for more information.
        """
        stat_definition = self
        model_class, form_field = self._as_defined()

        class _Form(forms.ModelForm):
            value = form_field

            class Meta:
                model = model_class
                fields = ("value",)

            def save(self, *args, **kwargs):
                self.instance.definition = stat_definition
                return super().save(*args, **kwargs)

        return _Form

    def as_form_field(self):
        """
        Gets a form field that matches the definition.
        """
        _model, form_field = self._as_defined()
        return form_field

    def as_model(self):
        """
        Gets the model class that matches the definition.
        """
        model, _form_field = self._as_defined()
        return model

    def _as_defined(self):
        """
        Returns a model class and a form field for this definition.
        """
        from .stat_date import StatDate
        from .stat_datetime import StatDateTime
        from .stat_five_star_rating import StatFiveStarRating
        from .stat_integer import StatInteger
        from .stat_large_text import StatLargeText
        from .stat_small_text import StatSmallText
        from .stat_time import StatTime
        from .stat_url import StatUrl

        kwargs = {"required": False, "label": self.label, "help_text": self.help_text}
        if self.kind == self.KindChoices.SMALL_TEXT:
            kwargs.update({"max_length": SMALL_TEXT_SIZE})
            return StatSmallText, forms.CharField(**kwargs)
        if self.kind == self.KindChoices.LARGE_TEXT:
            kwargs.update({"widget": forms.Textarea})
            return StatLargeText, forms.CharField(**kwargs)
        if self.kind == self.KindChoices.INTEGER:
            # NOTE: See https://docs.djangoproject.com/en/6.1/ref/models/fields/#integerfield
            kwargs.update({"min_value": -2147483648, "max_value": 2147483647})
            return StatInteger, forms.IntegerField(**kwargs)
        if self.kind == self.KindChoices.FIVE_STAR_RATING:
            kwargs.update(
                {
                    "min_value": FIVE_STAR_RATING_MIN_VALUE,
                    "max_value": FIVE_STAR_RATING_MAX_VALUE,
                    "max_digits": FIVE_STAR_RATING_DIGITS,
                    "decimal_places": FIVE_STAR_RATING_DECIMAL_PLACES,
                    "step_size": Decimal("0.5"),
                }
            )
            return StatFiveStarRating, forms.DecimalField(**kwargs)
        if self.kind == self.KindChoices.DATE:
            return StatDate, forms.DateField(**kwargs)
        if self.kind == self.KindChoices.TIME:
            return StatTime, forms.TimeField(**kwargs)
        if self.kind == self.KindChoices.DATETIME:
            return StatDateTime, forms.DateTimeField(**kwargs)
        if self.kind == self.KindChoices.URL:
            return StatUrl, forms.URLField(**kwargs)
        raise NotImplementedError(f"Did not recognize kind {self.kind}")

    def __str__(self):
        return self.label

    class Meta:
        verbose_name = _("stat definition")
        verbose_name_plural = _("stat definitions")
        ordering = ["collection__name", "order"]
        constraints = [
            models.UniqueConstraint(
                fields=["collection", "label"], name="unique_%(class)s_label"
            ),
            models.UniqueConstraint(
                fields=["collection", "order"], name="unique_%(class)s_order"
            ),
        ]
