"""NetBox 4.7 core GraphQL type extensions using strawberry.lazy() and RestrictedPrefetch.

IMPORTANT (NetBox 4.7 constraint): This module is imported during plugin initialization
BEFORE core GraphQL types are assembled. It MUST NOT import dcim.graphql.types at module level.
"""

from typing import TYPE_CHECKING, Annotated, Any, ClassVar

import strawberry
import strawberry_django
from utilities.querysets import RestrictedPrefetch

from netbox_3dnetbox.models import RackPlacement, RoomLayout

if TYPE_CHECKING:
    from netbox_3dnetbox.graphql import RackPlacementType, RoomLayoutType


@strawberry.type
class Site3DExtension:
    models: ClassVar[list[str]] = ["dcim.site"]

    @strawberry_django.field(
        prefetch_related=lambda info: RestrictedPrefetch(
            "room_layouts_3d",
            info.context.request.user,
            "view",
            queryset=RoomLayout.objects.all(),
        ),
    )
    def room_layouts_3d(
        self: Any,
    ) -> list[Annotated["RoomLayoutType", strawberry.lazy("netbox_3dnetbox.graphql")]]:
        return list(self.room_layouts_3d.all())


@strawberry.type
class Location3DExtension:
    models: ClassVar[list[str]] = ["dcim.location"]

    @strawberry_django.field(
        prefetch_related=lambda info: RestrictedPrefetch(
            "room_layouts_3d",
            info.context.request.user,
            "view",
            queryset=RoomLayout.objects.all(),
        ),
    )
    def room_layouts_3d(
        self: Any,
    ) -> list[Annotated["RoomLayoutType", strawberry.lazy("netbox_3dnetbox.graphql")]]:
        return list(self.room_layouts_3d.all())


@strawberry.type
class Rack3DExtension:
    models: ClassVar[list[str]] = ["dcim.rack"]

    @strawberry_django.field(
        prefetch_related=lambda info: RestrictedPrefetch(
            "placement_3d",
            info.context.request.user,
            "view",
            queryset=RackPlacement.objects.all(),
        ),
    )
    def placement_3d(
        self: Any,
    ) -> Annotated["RackPlacementType", strawberry.lazy("netbox_3dnetbox.graphql")] | None:
        return getattr(self, "placement_3d", None)


type_extensions = [Site3DExtension, Location3DExtension, Rack3DExtension]
filter_extensions: list[type] = []
