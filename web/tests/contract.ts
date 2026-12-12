import type { ArcadeLocation, Game, Manifest } from "../src/models/catalog";
import games from "../../schemas/examples/games.json";
import locations from "../../schemas/examples/locations.json";
import manifest from "../../schemas/examples/manifest.json";

games satisfies Game[];
locations satisfies ArcadeLocation[];
// TypeScript widens imported JSON numbers. Narrow the version before use.
if (manifest.schemaVersion !== 1) throw new Error("Unsupported catalog");
({ ...manifest, schemaVersion: manifest.schemaVersion }) satisfies Manifest;
