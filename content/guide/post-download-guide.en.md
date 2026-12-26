# Using the Bianjing Aoshan Assets

[中文](下载后使用指南.md) · English

Building a game quest, developing a graduation project, checking a historical source, or planning a field trip? Choose the section that fits your work. This project brings together historical texts, 3D scenes, and individual props based on the Lantern Festival in Bianjing, the Northern Song capital.

## Getting started

- **Get your bearings in the night scene.** Use the Imperial Avenue render to see how the lantern mountain, the spectators, and the performance area relate. Open the interactive scene to look around from other viewpoints. [Avenue render](../../media/plates/song-avenue.webp) · [Interactive scene](https://letyureman-dollna.github.io/bianjing-aoshan/)
- **Read the sources or pick up individual assets.** On GitHub, choose **Code → Download ZIP** and keep the folder structure when extracting the archive. The illustrated chronicle and source notes are in `delivery/附录/`, the untextured 3D models are in `delivery/模型/`, and the smaller asset packs are in `packs/`. [Illustrated chronicle (Chinese)](../../delivery/附录/汴京上元纪事.html) · [Modular untextured model](../../delivery/模型/Aoshan-White.glb) · [Full asset catalog](../../README.md)
- **Explore offline or create new shots.** On the Releases page, look for `offline-viewer` for the standalone scene or `blender-master` for the editable project. Open the standalone HTML file in a browser and the project file in Blender. [Releases](https://github.com/letyureman-dollna/bianjing-aoshan/releases)

## Game development

**Give players a reason to explore the night market.** The *Dongjing Meng Hua Lu* describes small shadow-show booths at some lane entrances. They drew visitors and children together and helped them avoid getting separated. Use that detail as the starting point for a rendezvous quest. Block out a main street, a side lane, and a booth with simple geometry. Turn off quest markers during the first playtest so players read where crowds stop, where light falls, and what is visible from the junction. Watch which way they turn and ask what led them there. Design the booth, the companion, and the events to fit your game. [Booths in the chronicle (Chinese)](../../delivery/附录/汴京上元纪事.html#lanes) · [Street reference](../../media/plates/song-avenue.webp)

**Start with one lantern in your engine.** Hang it at a turn or entrance and scale it to fit your characters. Check whether players can see it from their usual camera angle. For a quest that uses a moving mechanism, import the lightweight hoist model and trigger its included 16-second animation when the relevant event occurs. Add collision, navigation, and water effects as your game needs them. [Hanging lantern GLB](../../packs/game-godot/aoshan/Lantern_A.glb) · [Lightweight hoist and integration notes (Chinese)](../../packs/game-godot/README.md)

## Graduation and capstone projects

**Pick a question you can test within a semester.** The booths suggest a wayfinding question. What makes a meeting point easy to find in a crowd? Use the same street layout to compare a static illuminated sign with a moving silhouette. Keep viewing distance, brightness, and crowd density constant. Record how long it takes participants to notice the marker and how many wrong turns they make. In your final presentation, put the passage, both designs, and the results on one slide and explain what led you to revise the design. [Booths in the chronicle (Chinese)](../../delivery/附录/汴京上元纪事.html#lanes) · [Night scene reference](../../media/plates/song-side-view.webp)

For an architectural or digital reconstruction, use the same base drawing to sketch two versions side by side. One shows a pair of dragons made from straw bundles and the other shows golden dragons coiled around pillars. In the decision log, record which details the texts support, which you added, and what new evidence would lead you to revise the drawing. [Dragon reconstruction exercise (Chinese)](../../packs/study-research/studio-assignment-zh.md) · [Blank decision log (Chinese)](../../packs/study-research/decision-log-template.csv) · [Gatehouse study model](../../packs/study-research/Gates-Study.glb)

## Cultural and historical research

Take the lane-side booths as a case study in how crowds gathered during the festival. Use the chronicle's source table to find the entry for the sixteenth day of the first lunar month in volume 6 of the *Dongjing Meng Hua Lu*. Transcribe the wording from the edition you consult. Compare it with the account of lanterns raised in military compounds in the same entry and the record of old city gates staying open at night in the *History of Song*. Record who could gather where, when each account is set, and what each passage supports. Child supervision is a question for further research. The booth passage describes a specific way to draw people together and prevent separation. [Chronicle source table (Chinese)](../research/上元纪事引文.tsv) · [City gates (Chinese)](../../delivery/附录/汴京鳌山考据.html#gates) · [Military compound lanterns (Chinese)](../../delivery/附录/汴京上元纪事.html#camps)

When writing a caption or exhibit label, follow the four categories in the research notes. They mark what the source records (载述), what differs across sources or versions (对读), what was inferred for the reconstruction (推演), and what remains unresolved (待考). Label renders of spaces or mechanisms as “3D reconstruction.” [Sources and commentary (Chinese)](../../delivery/附录/汴京鳌山考据.html) · [Sample exhibit labels (Chinese)](../../packs/study-research/exhibit-captions-zh.md)

## Field trips and learning activities

**Ask children to make a route card for a walk along a historic street.** Before the visit, look at the avenue render and read the story of the booths. At the entrance, find a landmark that is recognizable from far away. At a junction, look for the place where someone might take the wrong turn. Draw the start, the turning landmark, and the meeting point on one card. Have another group describe the route using the card, then revise the most confusing detail. Choose stops after visiting the site and follow the venue's rules for meeting points and group supervision. [Avenue render](../../media/plates/song-avenue.webp) · [Booth story (Chinese)](../../delivery/附录/汴京上元纪事.html#lanes)

**For an indoor activity, make a paper performer that moves in the wind.** Read the passage describing the figures as “moving in the wind like flying immortals” (「風動宛若飛仙」). Take two paper figures of the same size. Hang one from the top of the head and the other from a shoulder, then compare how they move. Children can take home a figure and a card with separate notes for what the book describes and what they observed. [Paper performers render](../../media/plates/song-paper-acrobats.webp) · [Passage and commentary (Chinese)](../../delivery/附录/汴京鳌山考据.html#paper)

## Cultural tourism and exhibition design

Overlay the untextured model or CAD plan on the venue's site plan. Compare two locations at the same scale. At each entrance and likely stopping point, check the view of the centerpiece and how much clear circulation space remains when people pause. Prepare a one-page comparison with site photos and sources for the dimensions. The supplied dimensions come from the 3D reconstruction. Use site measurements and engineering checks to develop the design. [CAD drawings and notes](../../packs/cad-drawings/README.md) · [Model and scale guide (Chinese)](../../delivery/模型/模型使用.html)

## Film and animation

Use the avenue panorama to establish the viewers' eye level and distance, then cut to the windlass behind the lantern mountain. Use transparent cutouts of the mountain, dragons, and paper performers to test compositions against your own backgrounds. Open the Blender master file when you need to change the camera, lighting, or movement. Keep an annotated storyboard that art, direction, and research teams can use to discuss the same shot. [Scene renders](../../media/plates/) · [Transparent cutouts](../../packs/cutouts-preview/) · [Blender master download](https://github.com/letyureman-dollna/bianjing-aoshan/releases)

## Credit and citation

The project's original models, imagery, and modern text are licensed under **CC BY 4.0**. Include the creator, project link, and license and describe any changes you made. Original code is under **MIT**. Third-party material retains its own terms. For classical quotations, cite the work, volume, and edition consulted. [Rights and provenance](../../RIGHTS.md)

> Bianjing Aoshan by letyureman-dollna, licensed under CC BY 4.0. This image uses the v0.1.0 model with changes to lighting and framing. Geometry and dimensions reflect a 3D reconstruction. [Project](https://github.com/letyureman-dollna/bianjing-aoshan) · [License](https://creativecommons.org/licenses/by/4.0/)
