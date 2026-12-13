# Native MSFS 2024 passengers in Dakar

The scenery places a reference to an existing passenger group at a precise location. Flight Simulator supplies the characters, clothes, props and idle animation. We ship placement XML, with no copied character models or custom skeletons.

## How I identified them

The GOBD Debug LODs screenshots showed the male and female rig filenames. Those names identify the rendered models. To recover the actual placement IDs I compared repeated container references, positions, headings and elevations in the installed GOBD scenery with screenshots of the terminal. The tight repeating seat rows stood out from the individual standing positions and pairs outside Departures. The first Dakar build then let us check the standing poses in the simulator.

| Project label | Container GUID | Evidence and use |
|---|---|---|
| terminal | `{cfc4ba8c-f922-4c97-8c5d-18d7abd3b0ee}` | Standing passenger, often looks down at a phone in Dakar. Used on the stairs. |
| departures | `{5c58fe46-6b3b-4090-ba55-b649e51492a2}` | Two standing people talking. Leave space for both. The two people face each other. |
| seated[0] | `{6e1caab5-aebc-43b8-9a17-9511d950c319}` | Inferred from 54 placements in GOBD seat rows. Try on a bench. |
| seated[1] | `{7f27646d-6417-43df-81c7-dbe593e5dab3}` | Inferred from 42 placements in GOBD seat rows. Alternate for variety. |

These are local labels. The seated references and their exact offsets still need an in-sim check in Dakar. Test on a clean installation if distributing the scenery. The IDs alone do not establish which installed package supplies each asset.

## Reuse in another project

1. Open the scenery in DevMode and select **SimPropContainer** in the Scenery Editor's Objects window. Pick the passenger container if available and place a single test instance. Save and inspect the scenery source XML to identify its GUID. The [SimPropContainer editor guide](https://docs.flightsimulator.com/msfs2024/retail/devmode/editors/scenery-editor/objects/simpropcontainer-objects/) covers placing and editing containers.
2. Alternatively add the XML below inside the scenery source's `FSData` element with the editor closed. Replace the location, altitude, heading and display name. Give each placement its own new `instanceId`. In PowerShell, `[guid]::NewGuid().ToString('B')` generates one. Keep the nested `guid` for the preset you want.
3. Build and load a test in the sim. Inspect the feet, facing direction and props at walking height. Watch a full idle cycle before duplicating a pose. For a pair, rotate and check both people. For a row, check spacing with luggage visible.
4. To author your own container, choose a passenger profile as a **ProceduralInstance** inside it. See [ProceduralInstance properties](https://docs.flightsimulator.com/msfs2024/retail/devmode/editors/scenery-editor/objects/proceduralinstance-objects/). Profiles vary by installed content. Turn off editor-only visibility for characters intended to appear in flight.

### Actual stair placement from Dakar

```xml
<SceneryObject displayName="Dakar GradinsBasA 0"
    instanceId="{3acc491f-7f02-5cd8-881d-c6c25965b41f}"
    lat="14.723274417" lon="-17.495266979" alt="36.602"
    altitudeIsAgl="FALSE" snapToGround="FALSE" snapToNormal="FALSE"
    heading="349.67416" pitch="0" bank="0" imageComplexity="VERY_SPARSE">
  <SimPropContainer guid="{cfc4ba8c-f922-4c97-8c5d-18d7abd3b0ee}" scale="1" />
</SceneryObject>
```

## Editing Dakar

The placement source is [ouakam.xml](Dakar2024/PackageSources/scene/ouakam.xml). Search for the following prefixes in the display names.

| Prefix | Use |
| --- | --- |
| Dakar Gradins | Stair landings |
| Dakar Sommet groupe | Standing groups on the summit |
| Dakar Sommet banc | Summit benches |
| Dakar Baobabs banc | Benches by the relief wall |
| Dakar Supporters | Standing pairs at the match screen |

The scenery uses absolute altitudes. For the bench presets the origin is 0.46 m below the seat surface. The screen groups use the standing pair preset and their headings point the pair axis toward the screen. Each passenger’s idle animation can turn their head or body. A placement heading cannot force eye contact.

The [reference layout](people116.json) records the 118 container placements in XML order. Distances are in metres, with local coordinates `x` and `d`, absolute altitude `z` and heading in degrees. [The visitor check](check_visitors.py) compares the source against this layout and the surfaces in the SDK models. Update the reference and expected counts for intentional layout changes.

After building, check the benches, staircase and screen at walking height. Check again from farther away as the models switch detail levels. Confirm which presets render on a clean installation before relying on them in another scenery.
