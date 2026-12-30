# Break The Camera

**English** · [简体中文](README.md)

An interactive 3D museum for compact cameras. Rotate a camera to inspect its exterior, open the body, then separate its mechanical and optical assemblies in an exploded view.

## Hasselblad XPan (first generation)

[Explore the XPan](https://jacl2010.github.io/Break-The-Camera/#xpan) · [Blender project](Resources/models/XPan.blend) · [GLB](Resources/models/XPan.glb) · [Modeling script](src/modeling/xpan.py)

- **Change lenses.** Choose a spare beside the body to switch between 30, 45 and 90 mm. The mounted lens rotates to unlock and slides out along the optical axis. The replacement aligns, seats and turns to lock.
- **Explore a lens on its own.** Click the mounted lens or **卸下镜头** (detach). From here, click the detached lens to see inside or use **装回机身** (remount) on the left to reattach it.
- **Take the body and lens apart together.** With the lens detached, select **DISASSEMBLE**, then **BREAK**. **ASSEMBLE** returns to the detached state.
- **See the format change.** Turn the selector beside the eyepiece with the back closed. Open the back after each change to compare the 24 × 36 mm and 24 × 65 mm film gates.

| 45 mm mounted and two spare lenses | Lens detached |
| --- | --- |
| ![XPan · 45 mm mounted and two spare lenses](Resources/screenshots/xpan-default.jpg) | ![XPan · Lens detached](Resources/screenshots/xpan-detached.jpg) |
| **Disassembly in progress** | **Fully exploded view** |
| ![XPan · Disassembly in progress](Resources/screenshots/xpan-disassemble.jpg) | ![XPan · Fully exploded view](Resources/screenshots/xpan-break.jpg) |

### Model checks

The modeled body measures about 166 × 82 × 51 mm. Of its 77 selectable assemblies, 74 move during disassembly. The chassis and two batteries stay in place. The 30, 45 and 90 mm lenses have 23, 21 and 22 separable assemblies respectively. These counts describe interactive components in the exhibit.

An oblique view helped trace the viewfinder trim around the corner. The front and metal sides move as one shell during disassembly. The two controls on the same axis were checked independently. The lower lever selects OFF, S, C or the self-timer. The upper dial adjusts exposure compensation.

References include the [original XPan manual](https://cdn.hasselblad.com/manuals/XPan_User_Manual/1.0.0.0/XPan---Manual.pdf) and [Fujifilm’s TX-1 technical report, printed pages 23–27](https://asset.fujifilm.com/www/jp/files/2019-09/16b430409335e643908d4f8467d1c475/rd_report_ff_rd045_all.pdf#page=27). Some gear dimensions, hidden circuit traces and optical surface profiles are estimates.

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
| Hasselblad XPan | 1998 | 35 mm film, standard / panoramic |
| Contax T3 | 2001 | 35 mm film |
| Sony RX1 | 2012 | Full-frame digital |

## Explore a camera

1. Select a camera from the collection. Drag to rotate the model.
2. Click **DISASSEMBLE** to open the body, then **BREAK** to expand the parts into an exploded view.
3. Use the view controls to focus on the optics, the mechanism, or the body with its shell removed.
4. Click **ASSEMBLE** to put the camera back together.

The exhibit is a visual exploration of camera construction. Refer to the manufacturer's service documentation for maintenance or repair.

## Run locally

Download or clone the repository and open [`index.html`](index.html) in a browser with WebGL 2 support. The page bundles the viewer and all four models, so it can run offline.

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
