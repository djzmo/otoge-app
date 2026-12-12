# Architecture

v3 has three independent projects. Python produces a static catalog. The web
and iOS apps each download it, cache it and perform searches on the device.
This is the target design; see the [README](../README.md) for current status.

## Boundaries

| Project | Owns | Can run without |
| --- | --- | --- |
| Web | React UI, browser cache, TypeScript search | Xcode and Python |
| iOS | SwiftUI and UIKit UI, local storage, Swift search | Node and Python |
| Pipeline | Collection, normalization, validation and export | Both app toolchains |

Use JSON Schema for the shared file formats. Maintain native models by hand.
Use common input and expected-result examples to check behavior across languages.
Keep shared examples independent of any project's runtime.

## Search parity with v1

- Match store names, addresses, areas, alternate spellings and country codes.
- Require **all** selected games at the same location. With no games selected,
  include all locations that match the query.
- For nearby search, filter by game and return the first nonempty radius:
  2 km, then 5 km, then 10 km. Return an empty result if none qualify.
- Exclude records without usable coordinates from nearby results. Keep them
  searchable by text. Text search also works without location permission.

For example, if a store 1 km away has only game A and a store 4 km away has
both A and B, a search for both games should return the second store at 5 km.

A local scan is a reasonable starting point for the original catalog (about
1.3 MB of JSON). Measure before introducing a spatial index. Test distance
boundaries and multilingual searches on both platforms.

## Offline behavior

Use the last valid catalog immediately while checking for updates. On first
launch without a catalog, explain that a connection is needed and offer retry.
A failed refresh must leave the previous catalog usable. Offline search covers
cached records; availability of map tiles is a separate concern.

See [deployment](deployment.md) for how clients discover a new catalog.
