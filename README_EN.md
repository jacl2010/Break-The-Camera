# Break The Camera

**English** · [简体中文](README.md)

An interactive 3D museum for compact cameras. Rotate a camera to inspect its exterior, open the body, then separate its mechanical and optical assemblies in an exploded view.

## TC-1 demo

[Open the interactive demo](https://jacl2010.github.io/Break-The-Camera/#tc1)

| Default view | DISASSEMBLE |
| --- | --- |
| <img src="Resources/screenshots/tc1-default.png" alt="Minolta TC-1 · Default view" width="100%"> | <img src="Resources/screenshots/tc1-disassemble.png" alt="Minolta TC-1 · DISASSEMBLE" width="100%"> |
| **BREAK** | **Optics** |
| <img src="Resources/screenshots/tc1-break.png" alt="Minolta TC-1 · BREAK" width="100%"> | <img src="Resources/screenshots/tc1-optics.png" alt="Minolta TC-1 · Optics" width="100%"> |

## Collection

| Camera | Year | Format |
| --- | --- | --- |
| Minolta TC-1 | 1996 | 35 mm film |
| Contax T3 | 2001 | 35 mm film |
| Sony RX1 | 2012 | Full-frame digital |

## Explore a camera

1. Select a camera from the collection. Drag to rotate the model.
2. Click **DISASSEMBLE** to open the body, then **BREAK** to expand the parts into an exploded view.
3. Use the view controls to focus on the optics, the mechanism, or the body with its shell removed.
4. Click **ASSEMBLE** to put the camera back together.

The exhibit is a visual exploration of camera construction. Refer to the manufacturer's service documentation for maintenance or repair.

## Run locally

Download or clone the repository and open [`index.html`](index.html) in a browser with WebGL 2 support. The page bundles the viewer and all three models, so it can run offline.

To rebuild after editing the exhibit, run these commands from the repository root:

```sh
npm ci
npm run build
```

[`page.html`](src/web/page.html) contains the layout, [`camera.js`](src/web/camera.js) handles Three.js rendering and interaction, and [`build.mjs`](build.mjs) embeds the viewer and GLB models in `index.html`.

## Modeling workflow

The Blender project files and GLB exports are in [`Resources/models/`](Resources/models/). The related [Device 3D Replica Skill](https://github.com/jacl2010/device-3d-replica-skill) documents a workflow for modeling physical devices from reference photos and specifications.

## License

Released under the [MIT License](LICENSE).
