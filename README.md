# Copy Pivot From Active

A Blender extension that copies the **relative pivot/origin position** of the active mesh object to the other selected mesh objects.

Useful for objects that need matching pivot placement, such as doors, wheels, mechanical parts, modular assets, and duplicated objects.

## Usage

1. Enter **Object Mode**.
2. Select the mesh objects that should receive the pivot.
3. Select the source object last so it becomes the active object.
4. Open:

   **Object → Transform → Copy Pivot From Active**

The active object is used as the pivot source. All other selected mesh objects receive a matching relative pivot offset.

## Important Notes

* The active object and target objects must be meshes.
* The extension only works in Object Mode.
* The active source object is not modified.
* Object geometry is not moved.
* Only the origins of the target objects are changed.
* Press `Ctrl + Z` to undo the operation.

## Report Issues

To report a bug or request an improvement, open an issue here:

[GitHub Issues](https://github.com/sirps7/Copy-Pivot-From-Active/issues)

Please include your Blender version, extension version, steps to reproduce the problem, and any relevant error messages.

## License

This project is licensed under the **GNU General Public License v3.0 or later**.

See the [LICENSE](LICENSE) file for the full license text.

## Author

Created and maintained by **MOHAMMED**.
