export type Localized = Partial<Record<string, string>>;

export interface CabinetModel {
  id: string;
  name: string;
}

export interface Game {
  id: string;
  name: string;
  publisher?: string;
  models: CabinetModel[];
}

export interface Cabinet {
  game: string;
  model?: string;
  version?: string;
  units?: number;
  remarks?: Localized;
}

export interface Coordinates {
  lat: number;
  lng: number;
}

export interface ArcadeLocation {
  id: string;
  name: Localized;
  country: string;
  region?: Localized;
  city?: Localized;
  address?: Localized;
  coordinates?: Coordinates;
  access?: Localized;
  openingHours?: Localized;
  links?: Partial<Record<string, string>>;
  cabinets: Cabinet[];
}

export interface CatalogFile {
  path: string;
  sha256: string;
}

export interface Manifest {
  schemaVersion: 1;
  updatedAt: string;
  files: { locations: CatalogFile; games: CatalogFile };
}
