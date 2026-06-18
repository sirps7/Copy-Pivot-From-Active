"""
Copy Pivot From Active — Blender 4.2+ Extension

Copies the pivot (object origin) offset from the active mesh object
to all other selected mesh objects.
"""

import bpy
from mathutils import Vector


# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------


def _bbox_center_world(obj: bpy.types.Object) -> Vector:
    corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    return sum(corners, Vector()) / 8.0


def _mean_vertex_world(obj: bpy.types.Object) -> Vector:
    vertices = obj.data.vertices
    if not vertices:
        return obj.matrix_world.translation.copy()

    local_sum = Vector((0.0, 0.0, 0.0))
    for vertex in vertices:
        local_sum += vertex.co

    return obj.matrix_world @ (local_sum / len(vertices))


def _pure_rotation(obj: bpy.types.Object):
    _location, rotation, _scale = obj.matrix_world.decompose()
    return rotation.to_matrix()


# ---------------------------------------------------------------------------
# Core: dual-method average pivot
# ---------------------------------------------------------------------------


def _compute_pivot(source: bpy.types.Object, target: bpy.types.Object) -> Vector:
    source_pivot = source.matrix_world.translation.copy()
    source_rotation = _pure_rotation(source)
    target_rotation = _pure_rotation(target)

    # Method A — bounding-box center
    source_center_a = _bbox_center_world(source)
    target_center_a = _bbox_center_world(target)
    local_offset_a = source_rotation.transposed() @ (
        source_pivot - source_center_a
    )
    target_pivot_a = target_center_a + (target_rotation @ local_offset_a)

    # Method B — mean vertex center
    source_center_b = _mean_vertex_world(source)
    target_center_b = _mean_vertex_world(target)
    local_offset_b = source_rotation.transposed() @ (
        source_pivot - source_center_b
    )
    target_pivot_b = target_center_b + (target_rotation @ local_offset_b)

    return (target_pivot_a + target_pivot_b) / 2.0


# ---------------------------------------------------------------------------
# Operator
# ---------------------------------------------------------------------------


class OBJECT_OT_copy_pivot_from_active(bpy.types.Operator):
    """Copy pivot offset from the active mesh to other selected meshes"""

    bl_idname = "object.copy_pivot_from_active"
    bl_label = "Copy Pivot From Active"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context: bpy.types.Context) -> bool:
        if context.mode != "OBJECT":
            return False

        source = context.active_object
        if source is None or source.type != "MESH":
            return False

        return any(
            obj.type == "MESH" and obj is not source
            for obj in context.selected_objects
        )

    def execute(self, context: bpy.types.Context) -> set[str]:
        source = context.active_object
        targets = [
            obj
            for obj in context.selected_objects
            if obj.type == "MESH" and obj is not source
        ]

        if not targets:
            self.report({"WARNING"}, "No other mesh objects selected")
            return {"CANCELLED"}

        cursor_location = context.scene.cursor.location.copy()
        previous_selection = list(context.selected_objects)
        previous_active = context.view_layer.objects.active

        try:
            for target in targets:
                context.scene.cursor.location = _compute_pivot(source, target)

                bpy.ops.object.select_all(action="DESELECT")
                target.select_set(True)
                context.view_layer.objects.active = target
                bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
        finally:
            context.scene.cursor.location = cursor_location
            bpy.ops.object.select_all(action="DESELECT")

            for obj in previous_selection:
                if obj.name in context.view_layer.objects:
                    obj.select_set(True)

            if (
                previous_active is not None
                and previous_active.name in context.view_layer.objects
            ):
                context.view_layer.objects.active = previous_active

        self.report({"INFO"}, f"Pivot copied to {len(targets)} object(s)")
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Object > Transform menu
# ---------------------------------------------------------------------------


def draw_object_transform_menu(self, context: bpy.types.Context) -> None:
    self.layout.separator()
    self.layout.operator(
        OBJECT_OT_copy_pivot_from_active.bl_idname,
        text="Copy Pivot From Active",
        icon="PIVOT_ACTIVE",
    )


_CLASSES = (OBJECT_OT_copy_pivot_from_active,)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)

    bpy.types.VIEW3D_MT_transform_object.append(draw_object_transform_menu)


def unregister() -> None:
    bpy.types.VIEW3D_MT_transform_object.remove(draw_object_transform_menu)

    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
