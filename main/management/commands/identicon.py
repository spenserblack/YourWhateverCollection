from typing import override

from django.core.management.base import BaseCommand

from ...models import User
from ...utils.identicon import identicon


class Command(BaseCommand):
    help = "Generate an identicon. Useful for simple testing or previewing."

    @override
    def add_arguments(self, parser):
        super().add_arguments(parser)
        parser.add_argument(
            "seed", type=str, help="The seed value to use for the identicon"
        )
        parser.add_argument(
            "--output",
            "-o",
            type=str,
            default="identicon.png",
            metavar="PATH",
            help="Where the image should be generated",
        )

    @override
    def handle(self, *args, **options):
        self.seed: str = options["seed"]
        self.output: str = options["output"]
        with identicon(
            User.PICTURE_WIDTH,
            User.PICTURE_HEIGHT,
            User.IDENTICON_PIXEL_SIZE,
            self.seed,
        ) as image:
            image.save(self.output)
        self.stdout.write(self.style.SUCCESS(f"Wrote to '{self.output}'"))
