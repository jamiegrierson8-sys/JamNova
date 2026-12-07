# Web research: Roblox limits, simulator style, high-to-low-poly workflow, pack authors (2026-12-07)

Made by a helper agent for the investigation, from public pages only (no project details were sent
anywhere). The text below is its report as returned. Its own labels: [V] read on a primary source,
[C] community or secondary source, [U] unverified.

# Stylised hero assets for Roblox: research report (as of 2026-12-07)

Labels: **[V]** read directly on a primary source (Roblox docs, Roblox staff post, author's own page, official API). **[C]** community or secondary source read directly; not official. **[U]** unverified: search-engine snippet only, my inference, or sources conflict.

## A. Roblox limits and capabilities

**A1. Triangles, import paths, glTF**
- [V] Per mesh: "Individual meshes can not exceed 20,000 triangles" (docs, undated, footer 2026). https://create.roblox.com/docs/art/modeling/specifications
- [V] Over-limit meshes are decimated, not rejected: the importer has a "mesh simplification algorithm to automatically reduce your models when they pass the 20k triangle limit" (17 Nov 2022). https://devforum.roblox.com/t/3d-importer-full-release/2057539
- [V] Staff call it "a hard rendering limitation" from 16-bit indices and add "It's actually 21K I think". Hard edges split vertices: "each face has a different normal and thus cannot share any vertices" (5 May 2023). https://devforum.roblox.com/t/3d-importer-support-for-gltf-files-beta/2320761/15
- [C] Unchanged in 2026: requests to raise "20k" dated 10 Dec 2025 (bumped 12 Oct 2026) and 23 May 2026 have no staff reply. https://devforum.roblox.com/t/increase-triangle-limit/4141468 , https://devforum.roblox.com/t/increase-the-max-triangle-limit/4650221
- [U] Bulk import: a community guide crediting Roblox rendering staff says 21k via 3D Importer but 10k via Asset Manager (27 Jul 2025); the docs give no separate figure. https://devforum.roblox.com/t/optimization-for-roblox-environments/3844846
- [V] No per-model triangle cap is documented. https://create.roblox.com/docs/art/modeling/3d-importer
- [V] Open Cloud: Model uploads accept .fbx/.gltf/.glb, "file size up to 20 MB", no triangle figure; images "Must be smaller than 8000x8000 pixels". https://create.roblox.com/docs/cloud/guides/usage-assets
- [C] Open Cloud reportedly decimates meshes over 20k (20 Apr 2026, no staff confirmation). https://devforum.roblox.com/t/new-open-cloud-meshes-decimated-compared-to-ones-uploaded-with-legacy-api/4588202
- [V] glTF full release 7 Sep 2023: "3D meshes, textures, rigged models, skinning, and animations". https://devforum.roblox.com/t/3d-importer-gltf-file-support-full-release/2584034
- [V] Docs: .fbx and .gltf carry basic and PBR textures and vertex colours; .obj is listed without a feature list. https://create.roblox.com/docs/art/modeling/3d-importer
- [V] glTF tangents were wrong (importer overwrote file tangents) until a fix on 10 Mar 2025; staff advice is to export tangents. https://devforum.roblox.com/t/gltf-importer-unusable-due-to-normal-issue/3309327
- [V] One UV set ("Studio doesn't allow for multiple UV sets"), one material per mesh, UVs in 0–1, overlaps allowed. https://create.roblox.com/docs/art/modeling/texture-specifications
- [C] "Roblox ignores UV2 data on import" (1 Mar 2026). https://devforum.roblox.com/t/feature-request-uv2-secondary-uv-channel-support-in-roblox-studio/4459998
- [V] Embedded textures: Roblox's Blender FBX guidance is Path Mode "Copy" plus "Embed Textures". https://create.roblox.com/docs/art/modeling/export-requirements

**A2. Textures**
- [V] Maximum is now 4096. Beta 12 Dec 2025; live 30 Jan 2026 for "MeshPart (Skinned and Unskinned meshes), SurfaceAppearance, Texture, Decal and MaterialVariant". Uploads up to 8k are kept and "transcoded down to 4k". https://devforum.roblox.com/t/4k-texture-rendering/4316229
- [V] The docs are internally inconsistent: the texture page says 4096 but still carries 1024 statements. https://create.roblox.com/docs/art/modeling/texture-specifications
- [U] 2048 is not mentioned anywhere; with mip streaming it is simply one served level (inference).
- [V] Downscaling is Texture Streaming (12 Dec 2025): a per-frame texture budget, mips chosen by object importance; under pressure it "will first trim mip levels above the ideal resolution on less important objects". Low-end Android (<3.5 GB) has 4K disabled. No creator switch. https://devforum.roblox.com/t/introducing-texture-streaming/4144855
- [C] Risk: 256 px SurfaceAppearance textures reported staying blurry on phones (22 Mar 2026); staff "taking a look"; no documented minimum mip. https://devforum.roblox.com/t/surface-appearance-loads-inconsistently-on-mobile-and-often-displays-at-very-low-quality-even-if-the-phone-allows-it/4530853
- [V] Sizing guidance: an image "usually needs at most 512x512 pixels". https://create.roblox.com/docs/performance-optimization/improve

**A3. SurfaceAppearance**
- [V] Five maps: colour, normal, roughness, metalness, emissive mask. "Roblox only supports OpenGL format - Tangent Space normal maps"; flat is [127,127,255]. https://create.roblox.com/docs/art/modeling/surface-appearance
- [V] "Roblox also expects imported meshes to include tangents"; object and world space are unsupported. https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SurfaceAppearance.yaml
- [V] AlphaMode: Overlay (default), Transparency, TintMask, Opaque (beta). https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/AlphaMode.yaml
- [V] Tint: "Texel Color x SurfaceAppearance.Color", scriptable, "no performance cost", full release 14 Nov 2024. https://devforum.roblox.com/t/full-release-surfaceappearance-tinting/3129960
- [V] Runtime: maps are plugin-security and cannot be swapped by scripts. Color, EmissiveStrength and EmissiveTint are scriptable. AssetService:CreateSurfaceAppearanceAsync creates a new one at runtime with maps fixed after creation. https://create.roblox.com/docs/reference/engine/classes/AssetService
- [V] Emissive (beta 30 Oct 2025, live 12 Feb 2026) works on SurfaceAppearance, MaterialVariant and TerrainDetail. It "functions exactly like the Neon material", takes colour from the ColorMap (black cannot glow), reads the red channel only and does not light surroundings. https://devforum.roblox.com/t/emissive-masks-are-now-live-for-published-experiences/4357705
- [V] MaterialVariant is "for customizing the appearance of reusable tileable material, whereas SurfaceAppearance is for ... a specific mesh with UV mapping". https://create.roblox.com/docs/parts/materials
- [V] Batching: same mesh draws in one call when "SurfaceAppearances are identical". https://create.roblox.com/docs/performance-optimization/improve

**A4. Vertex colours**
- [V] Staff tutorial (2 Jul 2024): FBX vertex colours are "multiplied against the BrickColor or Color property of the meshPart"; set the part to white. https://devforum.roblox.com/t/3050119
- [C] They do not tint a SurfaceAppearance ColorMap: "fixing it isn't currently on the roadmap" (Feb 2021); still requested Oct 2025 to Apr 2026. https://devforum.roblox.com/t/surfaceappearence-colormap-does-not-respect-baked-vertex-colors/985602 , https://devforum.roblox.com/t/vertex-coloring-support-for-surfaceappearance/3981469
- [U] Behaviour with a plain TextureID is not documented.

**A5. LOD, collision, performance**
- [V] RenderFidelity Automatic: highest under 250 studs, medium 250–500, lowest beyond. CollisionFidelity: Box, Hull, Default, PreciseConvexDecomposition. https://create.roblox.com/docs/parts/meshes
- [V] The official performance page gives no triangle budget; draw calls matter more. "Make sure to only upload each mesh in a map once and then duplicate them". Use Box collision for small props. https://create.roblox.com/docs/performance-optimization/improve
- [C] Rendering-team-informed guide: about 500 draw calls for low-end devices; "In 95% of cases everything should be set to performance"; split hero assets over the cap into several meshes. https://devforum.roblox.com/t/optimization-for-roblox-environments/3844846
- [V] SLIM (client beta 30 Oct 2025, all platforms 9 Dec 2025): cloud-built LODs for static, streamed-out models; "will eventually be replacing the existing ModelLoD system". https://devforum.roblox.com/t/client-beta-introducing-scalable-lightweight-interactive-models-slim/4034709

**A6. Normals on import**
- [U] No official sentence says custom split normals are preserved. Indirect evidence says they are:
  - [V] Engine meshes store normals per face corner; a sharp edge is "a separate normal ID for each face"; normals are auto-computed only "if the normal value isn't specified". https://create.roblox.com/docs/reference/engine/classes/EditableMesh
  - [V] Staff on a custom-normal bug (7 Jan 2025): "Out-of-whack normals exaggerate the effect". Authored normals are rendered; strongly bent normals cause Fresnel glow. https://devforum.roblox.com/t/custom-mesh-normals-cause-glowingshining-artifacts-from-certain-angles/2196582
- [C] "Roblox ignores custom normals" and "clear custom split normals" come from 2018–2022 threads and remain unsettled there. https://devforum.roblox.com/t/blender-tip-auto-smooth-instead-of-edge-split-modifier/72237
- [C] Studio's MeshPartDetailLevel setting can corrupt smooth meshes in Studio only (13 Mar 2025). https://devforum.roblox.com/t/smoothed-mesh-looks-corrupted-in-studio-when-renderfidelity-is-not-precise/3548475

## B. Visual language of top simulators

No BIG Games artist breakdown, interview or art job post was found. This section rests on BIG Games' posts and public API plus community tutorials.

**B1. Modelling**
- [C] 2020 tutorial: cube, loop cuts, proportional editing; bevel side edges 0.2 with 6 segments (author normally uses 3); shade smooth; feet, ears and tail as separate simple parts. https://devforum.roblox.com/t/creating-simulator-styled-pets-in-blender/517174
- [C] 2024 walkthrough of PS99-type pets: "modern low-poly stylized pets", curved to look "stylized and a bit 'chubby'". It suggests exporting real PS99 pets from the Creator Store to study. https://devforum.roblox.com/t/how-are-modern-simulator-pets-made/2882620
- [C] Press calls the look a "blocky pet system" and "cube pets" (8 Sep 2023). https://www.dexerto.com/roblox/pet-simulator-x-creator-under-fire-for-hypocritical-dmca-on-roblox-games-2284798/
- [C] Bevel rule: "Smaller width and 4 segments for realism, larger width for stylized. 1 single segment for lower tri count" (19 Nov 2025). https://devforum.roblox.com/t/realism-101-building-in-roblox-using-blender/4081400
- [V] Roblox: "only include enough geometry that users can tell what a prop is from its silhouette". https://create.roblox.com/docs/tutorials/curriculums/environmental-art/develop-polished-assets
- [U] Nothing found on how eggs, chests, machines or upgrade stations are built.

**B2. Texturing**
- [C] The PS99 pet texture "uses a bit of gradient-based lighting", painted in Photoshop, Illustrator or Figma. https://devforum.roblox.com/t/how-are-modern-simulator-pets-made/2882620
- [C] Pets are single MeshParts with a TextureID, so part colour is hidden. https://devforum.roblox.com/t/how-to-i-make-this-pets-rainbow/3039176
- [V] BIG Games' API shows texture flipbooks (`flipbookAnimation`, `flipbookAnimationGold`) and motion flags (`swirl`, `balloon`, `spinZ`). https://ps99.biggamesapi.io/api/collection/Pets
- [C] Roblox has no unlit or toon material: "Right now all materials are lit"; workarounds are Neon, opaque Glass and edited normals (2022). https://devforum.roblox.com/t/please-give-us-more-stylized-and-non-photo-realistic-materials/1766654
- [C] Former BIG Games 2D designer: "playful, high-readability style" with standardised silhouettes, gradients, lighting and material treatments. https://sulle.ca/project/big-games

**B3. Rarity and tier**
- [V] Official colours: Basic #9491A7, Rare #71FF3E, Epic #29E2FF, Legendary #FF8522, Mythical #FF2B64, Exotic #FF1DFB, Divine #FFEC58, Superior #C3FFFF, Celestial #BBC4FF, Exclusive #D24AFF, Secret #AD4FFF. Server announcement from Exotic up. https://ps99.biggamesapi.io/api/collection/Rarity
- [V] Each pet has `thumbnail` and `goldenThumbnail`. Size tiers are separate entries flagged `huge`, `gargantuan`, `titanic`. https://ps99.biggamesapi.io/api/collection/Pets
- [U] No rainbow or shiny asset fields appear, which suggests procedural effects (inference).
- [V] Shiny pets "shine in-game and in your inventory, making them standout!" (10 Dec 2022). https://www.biggames.io/post/pet-simulator-x-shiny-update
- [V] Titanic pets are "MASSIVE", "the first rideable pets", with a crown symbol and zoomed-in icon (24 Dec 2022). https://biggames.io/post/pet-simulator-x-christmas-2022-update-part-2
- [C] Community guesses for the Dark Matter effect: Highlight, ParticleEmitter, Neon. https://devforum.roblox.com/t/dark-matter-effect/2306391
- Pattern: the same mesh gains value through re-skin (gold), animated colour, sparkle, scale and rideability, plus UI signals.

**B4. Jobs and interviews**
- [V] Adopt Me (27 Nov 2019): Blender, Maya or C4D plus Photoshop; Substance or Quixel; "in-depth knowledge of PBR"; ZBrush a bonus. https://devforum.roblox.com/t/50k-usd-85k-usd-yr-adopt-me-is-hiring-3d-artists/396196
- [V] Creatures of Sonaria models in Blender and uses built-in Color and Material rather than textures (1 Jul 2026). https://about.roblox.com/newsroom/2026/07/roblox-studio-fidelity-creator-interviews-twin-atlas-fluorlite-maximillian-ecos

**B5. Terms and workflows**
- [U] Terms seen in hiring-post snippets: "simulator style", "smooth low-poly", "blocky-style pets", "Low-Poly, Cartoony, & Colorful". https://devforum.roblox.com/t/hiring-experienced-3d-modelers-to-create-blocky-style-pets-15k-25k-per-set/762736
- [C] Gradient atlas: UV islands snapped to strips on a small palette texture. https://80.lv/articles/elevating-gradient-texturing-to-a-standard-workflow-in-blender
- [U] No Roblox-specific source was found for the weighted-normal modifier.

## C. High-poly to low-poly for Roblox

**C1. Baking**
- [V] Target: tangent space, OpenGL, mesh exported with tangents, 8-bit-per-channel normal, greyscale roughness and metalness. https://create.roblox.com/docs/art/modeling/texture-specifications
- [C] Blender is natively Y+, so no green flip is needed. https://lists.blender.org/pipermail/bf-committers/2017-April/048312.html
- [V] Roblox staff Substance guide (21 Mar 2024): "Roblox Studio requires OpenGL to render Normal Maps correctly"; export from Blender with smooth shading and 30-degree auto smooth. https://devforum.roblox.com/t/substance-painter-overview-setup-and-general-pbr-creation/2884177
- [U] Blender manual (search summary only): use Extrusion, Max Ray Distance or a same-topology cage; hard splits "should be avoided". https://docs.blender.org/manual/en/4.5/render/cycles/baking.html
- [C] Pitfall: a popular DevForum tutorial bakes in Object space, which Roblox does not support. Its reply is sound: low-poly bevel 1 segment, high-poly 6–8 at the same width. https://devforum.roblox.com/t/baking-high-poly-features-into-normal-map-blender/2026322
- [C] There is no AO slot. The "Baked Lighting" alternative is a single TextureId texture with shading baked in. https://devforum.roblox.com/t/3d-art-a-visual-representation-of-the-3d-pipeline/2659618
- [U] 8-bit banding: no Roblox-specific source found.
- [C] A 2020 user test saw PBR effects only from Graphics Quality 3 up; there is no current official statement. https://devforum.roblox.com/t/surfaceappearance-studio-beta-released/663449

**C2. Do stylised games ship normal maps?**
- [U] No measurement of shipped PS99 assets was found. The evidence in B2 and B4 leans towards colour-only textures or plain materials.
- [V] Counter-evidence: the Adopt Me job asked for PBR, and Roblox's own curriculum puts albedo, normal, roughness and metalness trim sheets in SurfaceAppearance. https://create.roblox.com/docs/tutorials/curriculums/environmental-art/develop-polished-assets
- [C] Cost: "We really want to avoid having excessive amounts of surface appearance objects". https://devforum.roblox.com/t/optimization-for-roblox-environments/3844846

**C3. Organic forms**
- [C] Empyror (Roblox spotlight, 28 Feb 2025) sculpts in ZBrush because it is "much easier for me to create difficult, organic shapes", then bakes curvature and lighting in 3DCoat and hand-paints. Retopology is not described. https://devforum.roblox.com/t/creator-spotlight-empyror-on-sculpting-stylized-daggers-masks-and-more/3515509
- [C] Francisque Facon (23 Aug 2023): simple sculpt, "I preferred to keep the small details (such as the scales) for texturing", manual retopology in Blender, 12k triangles. https://80.lv/articles/designing-a-stylized-creature-in-zbrush-blender-marmoset-toolbag
- [C] Rodrigo Gonçalves (22 May 2019): "I decided to model some details directly on the low-poly meshes"; "my low-poly models had to have some bevels/chamfers on the edges". https://80.lv/articles/001agt-002mrs-crafting-a-low-poly-model-kit
- [C] Retopology-free route: build the low poly first, Multires 4–6 levels, sculpt, bake back. https://devforum.roblox.com/t/3d-art-a-visual-representation-of-the-3d-pipeline/2659618
- [U] The ZRemesher warning and decimation for static props came from search snippets only.

## D. Pack authors

**D1. KayKit (Kay Lousberg)**
- [V] "Textured using a single gradient atlas texture (1024x1024) that can be downsampled to 128x128"; "Low poly optimized models ... including mobile"; CC0; FBX, GLTF, OBJ. https://kaylousberg.itch.io/kaykit-platformer
- [V] Mixed Bag 1 was "modeled live on stream, based on requests by viewers". https://kaylousberg.itch.io/mixed-bag-1
- [U] Triangle counts are not on official pages. A third-party mirror of the Adventurers listing gives characters 4,337–6,456 (average 4,971) and props 52–1,696 (average 333). https://unityassetcollection.com/?p=53841
- [U] No interview or workflow statement was found.

**D2. Quaternius**
- [V] Fantasy Props MegaKit (June 2025): "all 200 models use just 4 texture sets", "meshes with low poly counts"; paid tiers add worn texture variants and collisions; CC0. https://quaternius.com/packs/fantasypropsmegakit.html
- [U] Trim sheets, normal and ORM are not stated by the author. A third-party issue names shipped files "T_Trim_Metal_Normal/BaseColor/ORM.png". https://github.com/Aureliolo/gdharness/issues/700
- [U] A third-party PR calls them "textured trim-sheet props" with "4 trim texture sets". https://github.com/its-everdred/open-game-maker/pull/1550
- [U] Poly counts are not published.
- [V] Old versus new: Ultimate Nature Pack (June 2019) is marked not textured. https://quaternius.com/packs/ultimatenature.html
- [V] Downtown City MegaKit (May 2026): "All models share optimized texture sets"; Source adds "vertex color controlled wear" and "fake normal bevels". https://quaternius.com/packs/downtowncitymegakit.html
- [U] In Roblox, ORM would need splitting, AO has no slot, and shader features cannot be reproduced (inference from A3 and A4).

## Commonly repeated but outdated or unverified
- "Textures cap at 1024": outdated since 30 Jan 2026.
- "10k triangle limit": outdated for the 3D Importer; possibly still true for bulk import.
- "Roblox discards custom normals": contradicted by staff evidence.
- "PS99 uses no PBR": plausible, unmeasured.

## Pages that could not be fetched
biggames.io/careers (404); Pet Simulator and Roblox Fandom wikis (402); docs.biggamesapi.io (526); opengameart.org, Quaternius Patreon, polycount.com, docs.blender.org, ArtStation, studio.blender.org, Fiverr (403); wiki.polycount.com (connection refused); web.archive.org (blocked); x.com (402).