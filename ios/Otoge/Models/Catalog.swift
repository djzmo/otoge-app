typealias Localized = [String: String]

struct CabinetModel: Codable, Identifiable {
    let id: String
    let name: String
}

struct Game: Codable, Identifiable {
    let id: String
    let name: String
    let publisher: String?
    let models: [CabinetModel]
}

struct Cabinet: Codable {
    let game: String
    let model: String?
    let version: String?
    let units: Int?
    let remarks: Localized?
}

struct Coordinates: Codable {
    let lat: Double
    let lng: Double
}

struct ArcadeLocation: Codable, Identifiable {
    let id: String
    let name: Localized
    let country: String
    let region: Localized?
    let city: Localized?
    let address: Localized?
    let coordinates: Coordinates?
    let access: Localized?
    let openingHours: Localized?
    let links: [String: String]?
    let cabinets: [Cabinet]
}

struct CatalogFile: Codable {
    let path: String
    let sha256: String
}

struct Manifest: Codable {
    struct Files: Codable {
        let locations: CatalogFile
        let games: CatalogFile
    }

    let schemaVersion: Int
    let updatedAt: String
    let files: Files
}
