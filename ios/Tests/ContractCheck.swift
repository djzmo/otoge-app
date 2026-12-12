import Foundation

@main
enum ContractCheck {
    static func main() throws {
        let root = URL(fileURLWithPath: "../schemas/examples", isDirectory: true)
        func check<T: Codable>(_ type: T.Type, _ filename: String) throws {
            let data = try Data(contentsOf: root.appendingPathComponent(filename))
            let value = try JSONDecoder().decode(type, from: data)
            let encoded = try JSONEncoder().encode(value)
            let actual = try JSONSerialization.jsonObject(with: encoded) as! NSObject
            let expected = try JSONSerialization.jsonObject(with: data)
            precondition(actual.isEqual(expected), "Lost fields in \(filename)")
        }

        try check(Manifest.self, "manifest.json")
        try check([Game].self, "games.json")
        try check([ArcadeLocation].self, "locations.json")
    }
}
